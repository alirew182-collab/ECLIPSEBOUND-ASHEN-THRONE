"""Post-processing: the Rust library and the pygame fallback both change the frame the same way."""

import os

import pygame
import pytest

from engine import postfx

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")


@pytest.fixture(scope="module", autouse=True)
def display():
    pygame.init()
    pygame.display.set_mode((1, 1))
    yield


def _scene(w=320, h=180):
    surf = pygame.Surface((w, h)).convert()
    surf.fill((70, 90, 110))
    pygame.draw.circle(surf, (255, 250, 230), (w // 2, h // 2), 12)  # a light source
    return surf


def _px(surf, x, y):
    return tuple(surf.get_at((x, y)))[:3]


def test_native_library_matches_the_python_struct():
    fx = postfx.PostFX()
    if not fx.native:
        pytest.skip("eclipse_fx is not built (python native/build.py)")
    assert fx.lib.efx_version() == postfx.API_VERSION
    assert fx.lib.efx_grade_size() == postfx.ctypes.sizeof(postfx._Grade)


@pytest.mark.parametrize("native", [True, False])
def test_grade_darkens_corners_and_makes_light_glow(native):
    fx = postfx.PostFX(native=native)
    if native and not fx.native:
        pytest.skip("eclipse_fx is not built")
    fx.configure("full")
    before = _scene()
    after = before.copy()
    fx.apply(after, "black_castle")
    assert sum(_px(after, 0, 0)) < sum(_px(before, 0, 0)), "vignette darkens the corner"
    dark = before.copy()
    dark.fill((70, 90, 110))
    fx.apply(dark, "black_castle")
    near_light = (160 + 20, 90)
    assert sum(_px(after, *near_light)) > sum(_px(dark, *near_light)) + 6, "bloom spills light past the lamp"


def test_identity_grade_keeps_every_pixel():
    fx = postfx.PostFX()
    if not fx.native:
        pytest.skip("eclipse_fx is not built")
    grade = postfx._Grade()
    for name in ("curve_r", "curve_g", "curve_b"):
        table = getattr(grade, name)
        for i in range(256):
            table[i] = i
    grade.saturation = 1.0
    surf = _scene()
    before = pygame.image.tobytes(surf, "RGB")
    surf.lock()
    try:
        code = fx.lib.efx_post(surf._pixels_address, surf.get_width(), surf.get_height(), surf.get_pitch(),
                               *fx._layout(surf), postfx.ctypes.byref(grade))
    finally:
        surf.unlock()
    assert code == 0
    assert pygame.image.tobytes(surf, "RGB") == before


def test_off_mode_and_unknown_mood_are_safe():
    fx = postfx.PostFX()
    surf = _scene()
    before = pygame.image.tobytes(surf, "RGB")
    fx.configure("off")
    fx.apply(surf, "black_castle")
    assert pygame.image.tobytes(surf, "RGB") == before
    fx.configure("grade")
    fx.apply(surf, "no_such_region")  # falls back to the menu grade
    assert pygame.image.tobytes(surf, "RGB") != before


@pytest.mark.parametrize("native", [True, False])
def test_blurred_backdrop_has_the_same_size_and_softer_edges(native):
    fx = postfx.PostFX(native=native)
    surf = pygame.Surface((320, 180)).convert()
    surf.fill((0, 0, 0))
    surf.fill((255, 255, 255), (0, 0, 160, 180))
    out = fx.blurred(surf, scale=4, radius=3)
    assert out.get_size() == surf.get_size()
    edge = _px(out, 160, 90)[0]
    assert 20 < edge < 235, "the hard edge became a gradient"


def test_disabling_the_native_module_by_environment(monkeypatch):
    monkeypatch.setenv("ECLIPSEBOUND_NATIVE", "0")
    assert postfx.load_native() is None
