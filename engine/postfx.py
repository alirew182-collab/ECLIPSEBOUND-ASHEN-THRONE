"""Screen post-processing: colour grade, bloom, vignette and film grain.

Every region has its own grade (``MOODS``): tone curves, split toning, saturation and how much
bright light glows. The per-pixel work runs in the Rust library ``eclipse_fx``
(``native/eclipse_fx``, built by ``python native/build.py``). Without it the game uses a lighter
pygame-only version: a vignette, a tint and a blurred bright pass for bloom, but no tone curves.

Modes come from the graphics quality setting: ``off`` (low), ``grade`` (medium: grade and vignette)
and ``full`` (high and ultra: plus bloom; ultra adds film grain). Set ``ECLIPSEBOUND_NATIVE=0`` to
force the pygame version.
"""

import ctypes
import logging
import os
import sys

import pygame

from engine.paths import is_android, resource_path

logger = logging.getLogger(__name__)

API_VERSION = 1


class _Grade(ctypes.Structure):
    # Must match `Grade` in native/eclipse_fx/src/lib.rs field for field.
    _fields_ = [
        ("curve_r", ctypes.c_uint8 * 256),
        ("curve_g", ctypes.c_uint8 * 256),
        ("curve_b", ctypes.c_uint8 * 256),
        ("saturation", ctypes.c_float),
        ("shadow_tint", ctypes.c_float * 3),
        ("highlight_tint", ctypes.c_float * 3),
        ("vignette", ctypes.c_float),
        ("grain", ctypes.c_float),
        ("bloom_threshold", ctypes.c_float),
        ("bloom_strength", ctypes.c_float),
        ("seed", ctypes.c_uint32),
    ]


# contrast: S-curve amount; lift: black level; gain: per-channel multiplier at the top of the curve;
# shadow / highlight: colour pushed into dark / bright pixels (0..255 units).
MOODS = {
    "ashen_capital": dict(contrast=0.32, lift=0.04, gain=(1.03, 0.99, 0.94), saturation=0.92,
                          shadow=(-4, 2, 12), highlight=(16, 8, -6), vignette=0.42, bloom=(223, 0.44)),
    "ashen_forest": dict(contrast=0.30, lift=0.05, gain=(0.98, 1.02, 0.97), saturation=0.88,
                         shadow=(-6, 8, 10), highlight=(14, 12, -4), vignette=0.46, bloom=(215, 0.48)),
    "sunken_ruins": dict(contrast=0.26, lift=0.06, gain=(0.93, 1.0, 1.04), saturation=0.8,
                         shadow=(-6, 6, 14), highlight=(-2, 8, 12), vignette=0.48, bloom=(210, 0.52)),
    "scar_desert": dict(contrast=0.38, lift=0.03, gain=(1.06, 0.99, 0.9), saturation=1.02,
                        shadow=(6, -2, 8), highlight=(20, 10, -10), vignette=0.38, bloom=(235, 0.4)),
    "iron_peak_mountains": dict(contrast=0.28, lift=0.06, gain=(0.95, 0.99, 1.05), saturation=0.82,
                                shadow=(-6, 0, 14), highlight=(6, 10, 16), vignette=0.4, bloom=(230, 0.44)),
    "black_castle": dict(contrast=0.4, lift=0.03, gain=(1.04, 0.94, 1.0), saturation=0.9,
                         shadow=(8, -4, 16), highlight=(18, 2, 6), vignette=0.5, bloom=(205, 0.56)),
    "tower": dict(contrast=0.36, lift=0.03, gain=(0.99, 0.95, 1.05), saturation=0.9,
                  shadow=(6, -2, 18), highlight=(10, 6, 16), vignette=0.5, bloom=(210, 0.56)),
    "dialogue": dict(contrast=0.18, lift=0.03, gain=(1.02, 1.0, 0.98), saturation=0.96,
                     shadow=(0, 0, 8), highlight=(8, 4, -2), vignette=0.32, bloom=(235, 0.28)),
    "menu": dict(contrast=0.15, lift=0.02, gain=(1.0, 1.0, 1.0), saturation=0.95,
                 shadow=(2, 0, 8), highlight=(6, 4, 0), vignette=0.36, bloom=(0, 0.0)),
}
DEFAULT_MOOD = "menu"


def _curve(x, contrast, lift, gain):
    s = x * x * (3.0 - 2.0 * x)
    x = x + (s - x) * contrast
    x = lift + (1.0 - lift) * x
    return max(0, min(255, int(round(x * gain * 255.0))))


def _lib_candidates():
    name = {"win32": "eclipse_fx.dll", "darwin": "libeclipse_fx.dylib"}.get(sys.platform, "libeclipse_fx.so")
    yield resource_path("native", "bin", name)
    yield os.path.join(resource_path("native", "eclipse_fx", "target", "release"), name)
    if getattr(sys, "_MEIPASS", None):
        yield os.path.join(sys._MEIPASS, name)
    if is_android():
        yield name  # the APK ships it with the other native libraries; dlopen finds it by name


def load_native():
    """The ctypes handle of eclipse_fx, or None when it is missing, disabled or out of date."""
    if os.environ.get("ECLIPSEBOUND_NATIVE", "1") == "0":
        return None
    for path in _lib_candidates():
        if os.path.sep in path and not os.path.exists(path):
            continue
        try:
            lib = ctypes.CDLL(path)
        except OSError:
            continue
        try:
            lib.efx_version.restype = ctypes.c_uint32
            lib.efx_grade_size.restype = ctypes.c_uint32
            if lib.efx_version() != API_VERSION or lib.efx_grade_size() != ctypes.sizeof(_Grade):
                logger.warning("eclipse_fx at %s has another interface version; not used", path)
                continue
            args = [ctypes.c_void_p] + [ctypes.c_int] * 6
            lib.efx_post.argtypes = args + [ctypes.POINTER(_Grade)]
            lib.efx_post.restype = ctypes.c_int
            lib.efx_blur.argtypes = args + [ctypes.c_int, ctypes.c_int]
            lib.efx_blur.restype = ctypes.c_int
        except AttributeError:
            continue
        logger.info("eclipse_fx loaded from %s", path)
        return lib
    return None


class PostFX:
    def __init__(self, native=True):
        self.lib = load_native() if native else None
        self.mode = "full"
        self.grain = False
        self._grades = {}
        self._vignettes = {}
        self._frame = 0

    @property
    def native(self):
        return self.lib is not None

    def configure(self, mode, grain=False):
        """``mode``: "full", "grade" or "off". Grain is only drawn by the native path."""
        self.mode = mode if mode in ("full", "grade", "off") else "grade"
        self.grain = grain

    # ------------------------------------------------------------------ grades
    def _grade(self, mood, bloom=True):
        grade = self._grades.get((mood, bloom))
        if grade is None:
            p = MOODS.get(mood) or MOODS[DEFAULT_MOOD]
            grade = _Grade()
            for ch, name in enumerate(("curve_r", "curve_g", "curve_b")):
                table = getattr(grade, name)
                for i in range(256):
                    table[i] = _curve(i / 255.0, p["contrast"], p["lift"], p["gain"][ch])
            grade.saturation = p["saturation"]
            for i in range(3):
                grade.shadow_tint[i] = p["shadow"][i]
                grade.highlight_tint[i] = p["highlight"][i]
            grade.vignette = p["vignette"]
            grade.bloom_threshold, grade.bloom_strength = p["bloom"]
            if not bloom:
                grade.bloom_strength = 0.0
            self._grades[(mood, bloom)] = grade
        return grade

    @staticmethod
    def _layout(surface):
        if surface.get_bitsize() != 32:
            return None
        # Byte offset of each channel inside a little-endian 32-bit pixel.
        shifts = surface.get_shifts()
        if sys.byteorder == "little":
            return tuple(s // 8 for s in shifts[:3])
        return tuple(3 - s // 8 for s in shifts[:3])

    # ------------------------------------------------------------------- apply
    def apply(self, surface, mood=DEFAULT_MOOD):
        """Grade ``surface`` in place with the look of ``mood`` (a region id or a MOODS key)."""
        if self.mode == "off":
            return
        layout = self._layout(surface) if self.lib is not None else None
        if layout is not None:
            grade = self._grade(mood, self.mode == "full")
            self._frame = (self._frame + 1) & 0xFFFFFFFF
            grade.seed = self._frame * 2654435761 & 0xFFFFFFFF
            grade.grain = 3.0 if self.grain else 0.0
            surface.lock()
            try:
                self.lib.efx_post(surface._pixels_address, surface.get_width(), surface.get_height(),
                                  surface.get_pitch(), *layout, ctypes.byref(grade))
            finally:
                surface.unlock()
            return
        self._apply_pygame(surface, mood)

    def _apply_pygame(self, surface, mood):
        p = MOODS.get(mood) or MOODS[DEFAULT_MOOD]
        w, h = surface.get_size()
        threshold, strength = p["bloom"]
        if strength > 0 and self.mode == "full" and not is_android():
            small = pygame.transform.smoothscale(surface, (w // 4, h // 4))
            small.fill((threshold,) * 3, special_flags=pygame.BLEND_RGB_SUB)
            for _ in range(2):
                small = pygame.transform.smoothscale(pygame.transform.smoothscale(small, (w // 16, h // 16)),
                                                     (w // 4, h // 4))
            k = int(min(255, 255 * strength * 1.6))
            small.fill((k, k, k), special_flags=pygame.BLEND_RGB_MULT)
            surface.blit(pygame.transform.smoothscale(small, (w, h)), (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        gain = tuple(int(min(255, 255 * g * 0.985)) for g in p["gain"])
        surface.fill(gain, special_flags=pygame.BLEND_RGB_MULT)
        surface.blit(self._vignette(w, h, p["vignette"]), (0, 0))

    def _vignette(self, w, h, strength):
        key = (w, h, round(strength, 2))
        surf = self._vignettes.get(key)
        if surf is None:
            sw, sh = w // 8, h // 8
            small = pygame.Surface((sw, sh), pygame.SRCALPHA)
            for y in range(sh):
                ny = ((y + 0.5) / sh * 2 - 1) ** 2 * 0.8
                for x in range(sw):
                    d = ((x + 0.5) / sw * 2 - 1) ** 2 + ny
                    t = min(1.0, max(0.0, (d - 0.3) / 1.3))
                    small.set_at((x, y), (0, 0, 0, int(255 * strength * t * t * (3 - 2 * t))))
            surf = pygame.transform.smoothscale(small, (w, h))
            self._vignettes[key] = surf
        return surf

    # -------------------------------------------------------------------- blur
    def blurred(self, surface, scale=4, radius=3):
        """A blurred, smaller-then-rescaled copy of ``surface``: backdrop for menus over the game."""
        w, h = surface.get_size()
        small = pygame.transform.smoothscale(surface, (max(1, w // scale), max(1, h // scale)))
        layout = self._layout(small) if self.lib is not None else None
        if layout is not None:
            small.lock()
            try:
                self.lib.efx_blur(small._pixels_address, small.get_width(), small.get_height(), small.get_pitch(),
                                  *layout, radius, 3)
            finally:
                small.unlock()
        else:
            small = pygame.transform.smoothscale(
                pygame.transform.smoothscale(small, (max(1, w // (scale * 4)), max(1, h // (scale * 4)))),
                small.get_size())
        return pygame.transform.smoothscale(small, (w, h))


_instance = None


def get_postfx():
    global _instance
    if _instance is None:
        _instance = PostFX()
    return _instance
