//! Screen post-processing for Eclipsebound.
//!
//! Python hands over the address of a locked 32-bit pygame surface, its size, its pitch and the
//! byte offsets of the red, green and blue channels inside a pixel. Every function works in place.
//! The library has no dependencies and no global state, so the same source builds for Windows,
//! Linux and Android. `engine/postfx.py` loads it with ctypes and falls back to plain pygame when it
//! is missing.

use std::slice;
use std::thread;

/// Interface version; bump it when a signature or `Grade` changes.
pub const VERSION: u32 = 1;

/// One colour grade. Field order and types must match `engine/postfx.py::_Grade`.
#[repr(C)]
pub struct Grade {
    /// Tone curve per channel: output value for every input value.
    pub curve_r: [u8; 256],
    pub curve_g: [u8; 256],
    pub curve_b: [u8; 256],
    /// 1.0 leaves colours as they are, 0.0 is greyscale.
    pub saturation: f32,
    /// Added to dark pixels and to bright pixels, in 0..255 units.
    pub shadow_tint: [f32; 3],
    pub highlight_tint: [f32; 3],
    /// 0 = no vignette, 1 = corners go black.
    pub vignette: f32,
    /// Film grain amplitude in 0..255 units.
    pub grain: f32,
    /// Luma (0..255) above which light starts to glow.
    pub bloom_threshold: f32,
    /// 0 = no bloom.
    pub bloom_strength: f32,
    /// Changes the grain pattern; pass a new value every frame.
    pub seed: u32,
}

#[no_mangle]
pub extern "C" fn efx_version() -> u32 {
    VERSION
}

/// Size of `Grade` in bytes, so Python can check that both sides agree on the layout.
#[no_mangle]
pub extern "C" fn efx_grade_size() -> u32 {
    std::mem::size_of::<Grade>() as u32
}

const BLOOM_SCALE: usize = 4;

#[inline]
fn luma(r: f32, g: f32, b: f32) -> f32 {
    0.2126 * r + 0.7152 * g + 0.0722 * b
}

#[inline]
fn hash(mut h: u32) -> u32 {
    h ^= h >> 16;
    h = h.wrapping_mul(0x7feb_352d);
    h ^= h >> 15;
    h = h.wrapping_mul(0x846c_a68b);
    h ^ (h >> 16)
}

#[inline]
fn smoothstep(e0: f32, e1: f32, x: f32) -> f32 {
    let t = ((x - e0) / (e1 - e0)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Box blur of an RGB float image along rows (`horizontal`) or columns, edges clamped.
fn box_pass(src: &[[f32; 3]], dst: &mut [[f32; 3]], w: usize, h: usize, r: usize, horizontal: bool) {
    let (lines, len) = if horizontal { (h, w) } else { (w, h) };
    let at = |line: usize, i: usize| if horizontal { line * w + i } else { i * w + line };
    let norm = 1.0 / (2 * r + 1) as f32;
    for line in 0..lines {
        let mut acc = [0.0f32; 3];
        for k in 0..=(2 * r) {
            let i = (k as isize - r as isize).clamp(0, len as isize - 1) as usize;
            let p = src[at(line, i)];
            acc[0] += p[0];
            acc[1] += p[1];
            acc[2] += p[2];
        }
        for i in 0..len {
            dst[at(line, i)] = [acc[0] * norm, acc[1] * norm, acc[2] * norm];
            let out = (i as isize - r as isize).clamp(0, len as isize - 1) as usize;
            let inn = (i as isize + r as isize + 1).clamp(0, len as isize - 1) as usize;
            let (a, b) = (src[at(line, out)], src[at(line, inn)]);
            acc[0] += b[0] - a[0];
            acc[1] += b[1] - a[1];
            acc[2] += b[2] - a[2];
        }
    }
}

/// Bright parts of the image at 1/4 size, blurred: the glow that `efx_post` adds back.
fn bloom_buffer(px: &[u8], w: usize, h: usize, pitch: usize, off: [usize; 3], threshold: f32) -> (Vec<[f32; 3]>, usize, usize) {
    let (bw, bh) = ((w / BLOOM_SCALE).max(1), (h / BLOOM_SCALE).max(1));
    let mut small = vec![[0.0f32; 3]; bw * bh];
    // Four samples per 4x4 block are plenty for light that gets blurred anyway.
    const TAPS: [usize; 2] = [0, BLOOM_SCALE / 2];
    let knee = (255.0 - threshold).max(1.0);
    for by in 0..bh {
        for bx in 0..bw {
            let mut acc = [0u32; 3];
            for dy in TAPS {
                let row = (by * BLOOM_SCALE + dy).min(h - 1) * pitch;
                for dx in TAPS {
                    let p = row + (bx * BLOOM_SCALE + dx).min(w - 1) * 4;
                    acc[0] += px[p + off[0]] as u32;
                    acc[1] += px[p + off[1]] as u32;
                    acc[2] += px[p + off[2]] as u32;
                }
            }
            let c = [acc[0] as f32 * 0.25, acc[1] as f32 * 0.25, acc[2] as f32 * 0.25];
            let k = ((luma(c[0], c[1], c[2]) - threshold) / knee).clamp(0.0, 1.0);
            small[by * bw + bx] = [c[0] * k, c[1] * k, c[2] * k];
        }
    }
    let mut tmp = vec![[0.0f32; 3]; bw * bh];
    for _ in 0..3 {
        box_pass(&small, &mut tmp, bw, bh, 3, true);
        box_pass(&tmp, &mut small, bw, bh, 3, false);
    }
    (small, bw, bh)
}

/// Tables shared by every row: everything per-pixel work can look up instead of compute.
struct Tables {
    curve: [[u8; 256]; 3],
    /// Split-toning offset for each luma value and channel.
    tint: [[i32; 3]; 256],
    /// Saturation in 8.8 fixed point.
    sat: i32,
    /// Vignette factor (0..256) by squared distance from the centre, 1/512 steps.
    vig: Vec<i32>,
    vig_col: Vec<u32>,
    vig_row: Vec<u32>,
    grain: i32,
    seed: u32,
}

const VIG_STEPS: usize = 1024;

impl Tables {
    fn new(g: &Grade, w: usize, h: usize) -> Tables {
        let mut tint = [[0i32; 3]; 256];
        for (l, t) in tint.iter_mut().enumerate() {
            let x = l as f32 / 255.0;
            let (ws, wh) = ((1.0 - x) * (1.0 - x), x * x);
            for i in 0..3 {
                t[i] = (g.shadow_tint[i] * ws + g.highlight_tint[i] * wh).round() as i32;
            }
        }
        let vig = (0..VIG_STEPS)
            .map(|i| ((1.0 - g.vignette * smoothstep(0.3, 1.6, i as f32 / 512.0)) * 256.0).round() as i32)
            .collect();
        let vig_col = (0..w).map(|x| { let n = (x as f32 + 0.5) / w as f32 * 2.0 - 1.0; (n * n * 512.0) as u32 }).collect();
        let vig_row = (0..h).map(|y| { let n = (y as f32 + 0.5) / h as f32 * 2.0 - 1.0; (n * n * 0.8 * 512.0) as u32 }).collect();
        Tables { curve: [g.curve_r, g.curve_g, g.curve_b], tint, sat: (g.saturation * 256.0).round() as i32, vig,
                 vig_col, vig_row, grain: (g.grain * 2.0).round() as i32, seed: g.seed }
    }
}

/// The blurred bright pass, scaled by the bloom strength and stretched to full width (u16 per
/// channel); rows still have the 1/4 height and are blended vertically per pixel row.
fn bloom_rows(px: &[u8], w: usize, h: usize, pitch: usize, off: [usize; 3], g: &Grade) -> (Vec<u16>, usize) {
    let (small, bw, bh) = bloom_buffer(px, w, h, pitch, off, g.bloom_threshold);
    let mut rows = vec![0u16; bh * w * 3];
    for by in 0..bh {
        for x in 0..w {
            let sx = ((x as f32 + 0.5) / BLOOM_SCALE as f32 - 0.5).max(0.0);
            let x0 = (sx as usize).min(bw - 1);
            let x1 = (x0 + 1).min(bw - 1);
            let f = sx - x0 as f32;
            let (a, b) = (small[by * bw + x0], small[by * bw + x1]);
            for i in 0..3 {
                rows[(by * w + x) * 3 + i] = ((a[i] + (b[i] - a[i]) * f) * g.bloom_strength).clamp(0.0, 1023.0) as u16;
            }
        }
    }
    (rows, bh)
}

/// Colour grade, bloom, vignette and grain in one pass over the surface.
///
/// # Safety
/// `px` must point to `pitch * h` writable bytes of 32-bit pixels, `grade` to a valid `Grade`.
#[no_mangle]
pub unsafe extern "C" fn efx_post(px: *mut u8, w: i32, h: i32, pitch: i32, roff: i32, goff: i32, boff: i32,
                                  grade: *const Grade) -> i32 {
    if px.is_null() || grade.is_null() || w <= 0 || h <= 0 || pitch < w * 4 {
        return -1;
    }
    let off = [roff, goff, boff];
    if off.iter().any(|&o| !(0..4).contains(&o)) {
        return -1;
    }
    let off = off.map(|o| o as usize);
    let (w, h, pitch) = (w as usize, h as usize, pitch as usize);
    let g = &*grade;
    let pixels = slice::from_raw_parts_mut(px, pitch * h);
    let bloom = if g.bloom_strength > 0.0 { Some(bloom_rows(pixels, w, h, pitch, off, g)) } else { None };
    let tables = Tables::new(g, w, h);

    let threads = thread::available_parallelism().map(|n| n.get()).unwrap_or(1).clamp(1, 8);
    let rows_per = (h + threads - 1) / threads;
    let work = |chunk_index: usize, chunk: &mut [u8]| {
        let y0 = chunk_index * rows_per;
        for (ry, line) in chunk.chunks_mut(pitch).enumerate() {
            let y = y0 + ry;
            if y >= h {
                break;
            }
            grade_row(line, w, y, off, &tables, &bloom);
        }
    };
    if threads == 1 {
        work(0, pixels);
    } else {
        thread::scope(|scope| {
            for (i, chunk) in pixels.chunks_mut(pitch * rows_per).enumerate() {
                let work = &work;
                scope.spawn(move || work(i, chunk));
            }
        });
    }
    0
}

#[inline]
fn grade_row(line: &mut [u8], w: usize, y: usize, off: [usize; 3], t: &Tables, bloom: &Option<(Vec<u16>, usize)>) {
    let line = &mut line[..w * 4];
    let (r0, r1, fy) = match bloom {
        Some((rows, bh)) => {
            let sy = ((y as f32 + 0.5) / BLOOM_SCALE as f32 - 0.5).max(0.0);
            let y0 = (sy as usize).min(bh - 1);
            let y1 = (y0 + 1).min(bh - 1);
            (&rows[y0 * w * 3..(y0 + 1) * w * 3], &rows[y1 * w * 3..(y1 + 1) * w * 3], ((sy - y0 as f32) * 256.0) as u32)
        }
        None => (&[][..], &[][..], 0),
    };
    let has_bloom = !r0.is_empty();
    let vrow = t.vig_row[y];
    for (x, p) in line.chunks_exact_mut(4).enumerate() {
        let mut c = [p[off[0]] as i32, p[off[1]] as i32, p[off[2]] as i32];
        if has_bloom {
            let i = x * 3;
            for k in 0..3 {
                let b = (r0[i + k] as u32 * (256 - fy) + r1[i + k] as u32 * fy) >> 8;
                c[k] = (c[k] + b as i32).min(255);
            }
        }
        for k in 0..3 {
            c[k] = t.curve[k][c[k] as usize] as i32;
        }
        let l = (54 * c[0] + 183 * c[1] + 19 * c[2]) >> 8;
        let tint = &t.tint[l as usize];
        let v = t.vig[((t.vig_col[x] + vrow) as usize).min(VIG_STEPS - 1)];
        let n = if t.grain > 0 {
            let r = hash((x as u32).wrapping_mul(0x9E37_79B9) ^ (y as u32).wrapping_mul(0x85EB_CA6B) ^ t.seed);
            ((r & 0xFF) as i32 - 128) * t.grain / 128
        } else {
            0
        };
        for k in 0..3 {
            let s = l + (((c[k] - l) * t.sat) >> 8) + tint[k];
            p[off[k]] = (((s * v) >> 8) + n).clamp(0, 255) as u8;
        }
    }
}

/// Box blur of the whole surface, `passes` times (3 passes look like a gaussian blur).
///
/// # Safety
/// `px` must point to `pitch * h` writable bytes of 32-bit pixels.
#[no_mangle]
pub unsafe extern "C" fn efx_blur(px: *mut u8, w: i32, h: i32, pitch: i32, roff: i32, goff: i32, boff: i32,
                                  radius: i32, passes: i32) -> i32 {
    if px.is_null() || w <= 0 || h <= 0 || pitch < w * 4 || radius < 1 || passes < 1 {
        return -1;
    }
    let off = [roff, goff, boff];
    if off.iter().any(|&o| !(0..4).contains(&o)) {
        return -1;
    }
    let off = off.map(|o| o as usize);
    let (w, h, pitch) = (w as usize, h as usize, pitch as usize);
    let pixels = slice::from_raw_parts_mut(px, pitch * h);
    let mut img: Vec<[f32; 3]> = Vec::with_capacity(w * h);
    for y in 0..h {
        for x in 0..w {
            let p = y * pitch + x * 4;
            img.push([pixels[p + off[0]] as f32, pixels[p + off[1]] as f32, pixels[p + off[2]] as f32]);
        }
    }
    let mut tmp = vec![[0.0f32; 3]; w * h];
    for _ in 0..passes {
        box_pass(&img, &mut tmp, w, h, radius as usize, true);
        box_pass(&tmp, &mut img, w, h, radius as usize, false);
    }
    for y in 0..h {
        for x in 0..w {
            let p = y * pitch + x * 4;
            let c = img[y * w + x];
            for i in 0..3 {
                pixels[p + off[i]] = (c[i] + 0.5).clamp(0.0, 255.0) as u8;
            }
        }
    }
    0
}

#[cfg(test)]
mod tests {
    use super::*;

    fn identity() -> Grade {
        let mut curve = [0u8; 256];
        for (i, v) in curve.iter_mut().enumerate() {
            *v = i as u8;
        }
        Grade { curve_r: curve, curve_g: curve, curve_b: curve, saturation: 1.0, shadow_tint: [0.0; 3],
                highlight_tint: [0.0; 3], vignette: 0.0, grain: 0.0, bloom_threshold: 255.0, bloom_strength: 0.0, seed: 0 }
    }

    #[test]
    fn identity_grade_keeps_every_pixel() {
        let (w, h) = (37, 23);
        let mut px: Vec<u8> = (0..w * h * 4).map(|i| (i * 7 % 256) as u8).collect();
        let before = px.clone();
        let g = identity();
        assert_eq!(unsafe { efx_post(px.as_mut_ptr(), w as i32, h as i32, (w * 4) as i32, 2, 1, 0, &g) }, 0);
        assert_eq!(px, before);
    }

    #[test]
    fn vignette_darkens_corners_not_centre() {
        let (w, h) = (64, 36);
        let mut px = vec![200u8; w * h * 4];
        let mut g = identity();
        g.vignette = 0.8;
        unsafe { efx_post(px.as_mut_ptr(), w as i32, h as i32, (w * 4) as i32, 2, 1, 0, &g) };
        let at = |x: usize, y: usize| px[(y * w + x) * 4 + 2];
        assert!(at(0, 0) < 120);
        assert!(at(w / 2, h / 2) >= 199);
    }

    #[test]
    fn bloom_spreads_light_into_dark_neighbours() {
        let (w, h) = (64, 64);
        let mut px = vec![0u8; w * h * 4];
        for y in 28..36 {
            for x in 28..36 {
                for c in 0..3 {
                    px[(y * w + x) * 4 + c] = 255;
                }
            }
        }
        let mut g = identity();
        g.bloom_threshold = 120.0;
        g.bloom_strength = 1.0;
        unsafe { efx_post(px.as_mut_ptr(), w as i32, h as i32, (w * 4) as i32, 2, 1, 0, &g) };
        assert!(px[(32 * w + 40) * 4] > 0, "glow next to the light");
        assert_eq!(px[0], 0, "far corner stays dark");
    }

    #[test]
    fn bad_arguments_are_rejected() {
        let g = identity();
        assert_eq!(unsafe { efx_post(std::ptr::null_mut(), 4, 4, 16, 2, 1, 0, &g) }, -1);
        let mut px = vec![0u8; 64];
        assert_eq!(unsafe { efx_post(px.as_mut_ptr(), 4, 4, 8, 2, 1, 0, &g) }, -1);
        assert_eq!(unsafe { efx_blur(px.as_mut_ptr(), 4, 4, 16, 2, 1, 7, 1, 1) }, -1);
    }

    #[test]
    fn blur_of_a_flat_image_is_flat() {
        let (w, h) = (20, 10);
        let mut px = vec![90u8; w * h * 4];
        assert_eq!(unsafe { efx_blur(px.as_mut_ptr(), w as i32, h as i32, (w * 4) as i32, 2, 1, 0, 3, 3) }, 0);
        assert!(px.iter().all(|&v| v == 90));
    }
}
