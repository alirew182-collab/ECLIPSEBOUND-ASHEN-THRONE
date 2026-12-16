"""Centralised localisation.

* Translations are JSON files in ``localization/<code>.json`` with nested keys
  addressed by dotted paths (``ui.menu.new_game``).
* Missing keys fall back to English, then to the caller-supplied default,
  then to the key itself, so the UI never crashes on a missing string.
* ``{placeholders}`` are substituted safely: an unknown placeholder is left
  as-is instead of raising.
* Game data (regions, quests, NPCs...) may carry ``{"en": ..., "ru": ...}``
  dictionaries; :func:`loc_text` picks the right variant.
"""

import json
import logging
import os
import string

import pygame

from engine.paths import resource_path

logger = logging.getLogger(__name__)

# pygame.image.tobytes appeared in pygame 2.1.3; the Android build (python-for-android) ships 2.1.0,
# where the same function is called tostring.
_tobytes = getattr(pygame.image, "tobytes", None) or pygame.image.tostring


class _SafeDict(dict):
    def __missing__(self, key):
        return "{" + key + "}"


_FORMATTER = string.Formatter()


def safe_format(text, **kwargs):
    if not kwargs or "{" not in text:
        return text
    try:
        return _FORMATTER.vformat(text, (), _SafeDict(**kwargs))
    except (ValueError, IndexError, AttributeError) as exc:
        logger.warning("Bad format string %r: %s", text, exc)
        return text


class LocalizationManager:
    SUPPORTED_LANGUAGES = {
        "ru": {"name": "Русский", "native": "Русский", "rtl": False, "font": "default"},
        "en": {"name": "English", "native": "English", "rtl": False, "font": "default"},
        "kk": {"name": "Қазақша", "native": "Қазақша", "rtl": False, "font": "default"},
        "de": {"name": "Deutsch", "native": "Deutsch", "rtl": False, "font": "default"},
        "fr": {"name": "Français", "native": "Français", "rtl": False, "font": "default"},
        "es": {"name": "Español", "native": "Español", "rtl": False, "font": "default"},
        "pt": {"name": "Português", "native": "Português", "rtl": False, "font": "default"},
        "it": {"name": "Italiano", "native": "Italiano", "rtl": False, "font": "default"},
        "pl": {"name": "Polski", "native": "Polski", "rtl": False, "font": "default"},
        "tr": {"name": "Türkçe", "native": "Türkçe", "rtl": False, "font": "default"},
        "zh": {"name": "中文", "native": "简体中文", "rtl": False, "font": "cjk"},
        "ja": {"name": "日本語", "native": "日本語", "rtl": False, "font": "japanese"},
        "ko": {"name": "한국어", "native": "한국어", "rtl": False, "font": "korean"},
        "ar": {"name": "العربية", "native": "العربية", "rtl": True, "font": "arabic"},
    }

    FALLBACK_LANGUAGE = "en"
    # Content that only exists in Russian/English falls back through this chain.
    CONTENT_FALLBACK = ("en", "ru")

    FONT_CANDIDATES = {
        "default": [
            resource_path("assets", "fonts", "game.ttf"),
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "/system/fonts/Roboto-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ],
        "cjk": [
            resource_path("assets", "fonts", "cjk.ttf"),
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/msgothic.ttc",
            "C:/Windows/Fonts/malgun.ttf",
            "C:/Windows/Fonts/simhei.ttf",
            "/system/fonts/NotoSansCJK-Regular.ttc",
            "/system/fonts/DroidSansFallback.ttf",
            "/system/fonts/NotoSansSC-Regular.otf",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
            "/System/Library/Fonts/PingFang.ttc",
        ],
        "japanese": [
            resource_path("assets", "fonts", "japanese.ttf"),
            "C:/Windows/Fonts/YuGothM.ttc",
            "C:/Windows/Fonts/meiryo.ttc",
            "C:/Windows/Fonts/msgothic.ttc",
            "/system/fonts/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
        ],
        "korean": [
            resource_path("assets", "fonts", "korean.ttf"),
            "C:/Windows/Fonts/malgun.ttf",
            "C:/Windows/Fonts/gulim.ttc",
            "/system/fonts/NotoSansCJK-Regular.ttc",
            "/system/fonts/NotoSansKR-Regular.otf",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/System/Library/Fonts/AppleSDGothicNeo.ttc",
        ],
        "arabic": [
            resource_path("assets", "fonts", "arabic.ttf"),
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "/system/fonts/NotoNaskhArabic-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ],
    }

    def __init__(self, data_path=None):
        self.data_path = data_path or resource_path("localization")
        self.translations = {}
        self.current_language = self.FALLBACK_LANGUAGE
        self.fonts = {}  # (font_path, size) -> pygame.font.Font
        self.font_override = None
        self.missing_keys = set()
        self._load_all_translations()
        self._set_language(self.FALLBACK_LANGUAGE)

    def _load_all_translations(self):
        if not os.path.isdir(self.data_path):
            logger.error("Localization path %s does not exist", self.data_path)
            return
        for lang_code in self.SUPPORTED_LANGUAGES:
            filepath = os.path.join(self.data_path, f"{lang_code}.json")
            if not os.path.exists(filepath):
                logger.warning("Missing localization file: %s", filepath)
                continue
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    self.translations[lang_code] = json.load(f)
            except (OSError, ValueError) as exc:
                logger.error("Failed to load localization %s: %s", lang_code, exc)

    def _set_language(self, lang_code):
        if lang_code in self.translations:
            self.current_language = lang_code
        else:
            logger.warning("Language %s not available, using %s", lang_code, self.FALLBACK_LANGUAGE)
            self.current_language = self.FALLBACK_LANGUAGE

    def set_language(self, lang_code, save_to_db=None):
        self._set_language(lang_code)
        if save_to_db is not None:
            try:
                save_to_db.set_setting("language", self.current_language)
            except Exception as exc:
                logger.warning("Could not persist language: %s", exc)
        return self.current_language

    def get_language(self):
        return self.current_language

    def get_supported_languages(self):
        return self.SUPPORTED_LANGUAGES

    def is_rtl(self):
        return self.SUPPORTED_LANGUAGES.get(self.current_language, {}).get("rtl", False)

    def needs_cjk_font(self):
        return self.SUPPORTED_LANGUAGES.get(self.current_language, {}).get("font") == "cjk"

    def needs_arabic_font(self):
        return self.SUPPORTED_LANGUAGES.get(self.current_language, {}).get("font") == "arabic"

    # ------------------------------------------------------------- lookup
    def has_key(self, key, lang=None):
        return self._get_nested(self.translations.get(lang or self.current_language, {}), key) is not None

    def t(self, key, /, default=None, **kwargs):
        text = self._get_nested(self.translations.get(self.current_language, {}), key)
        if text is None:
            text = self._get_nested(self.translations.get(self.FALLBACK_LANGUAGE, {}), key)
        if text is None:
            if key not in self.missing_keys:
                self.missing_keys.add(key)
                logger.debug("Missing translation: %s (lang=%s)", key, self.current_language)
            text = default if default is not None else key
        if not isinstance(text, str):
            text = str(text)
        return safe_format(text, **kwargs)

    def loc_text(self, value, default=""):
        """Resolve a data value that is either a plain string or a {lang: text} dict."""
        if value is None:
            return default
        if isinstance(value, dict):
            for lang in (self.current_language,) + self.CONTENT_FALLBACK:
                if value.get(lang):
                    return value[lang]
            return next(iter(value.values()), default)
        return str(value)

    @staticmethod
    def _get_nested(obj, key):
        current = obj
        for part in key.split("."):
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
        return current if not isinstance(current, dict) else None

    # -------------------------------------------------------------- fonts
    def get_font(self, size, lang=None):
        font_path = self._get_font_path(lang)
        cache_key = (font_path, size)
        font = self.fonts.get(cache_key)
        if font is not None:
            return font
        try:
            font = pygame.font.Font(font_path, size) if font_path else pygame.font.Font(None, int(size * 1.3))
        except (OSError, pygame.error):
            font = pygame.font.Font(None, int(size * 1.3))
        self.fonts[cache_key] = font
        return font

    def _get_font_path(self, lang=None):
        if self.font_override:
            return self.font_override
        key = lang or self.current_language
        cache = self.__dict__.setdefault("_font_path_cache", {})  # os.path.exists ran ~18 times per frame
        if key not in cache:
            cache[key] = self._find_font_path(key)
        return cache[key]

    def _find_font_path(self, lang):
        font_type = self.SUPPORTED_LANGUAGES.get(lang, {}).get("font", "default")
        for path in self.FONT_CANDIDATES.get(font_type, []) + self.FONT_CANDIDATES["default"]:
            if os.path.exists(path):
                return path
        return None

    # Text in another script than the UI language (e.g. a Korean hero name in the English UI)
    # is rendered with the first installed font that has all of its glyphs.
    def _font_covers(self, path, text):
        key = ("cover", path)
        known = self.fonts.setdefault(key, {})
        missing_ref = self.fonts.get(("notdef", path))
        font = self.get_font_by_path(path, 20)
        if missing_ref is None:
            missing_ref = _tobytes(font.render("\U000F0000", True, (255, 255, 255)), "RGBA")
            self.fonts[("notdef", path)] = missing_ref
        for ch in text:
            if ch.isspace() or ord(ch) < 128:
                continue
            ok = known.get(ch)
            if ok is None:
                ok = _tobytes(font.render(ch, True, (255, 255, 255)), "RGBA") != missing_ref
                known[ch] = ok
            if not ok:
                return False
        return True

    def get_font_by_path(self, path, size):
        cache_key = (path, size)
        font = self.fonts.get(cache_key)
        if font is None:
            try:
                font = pygame.font.Font(path, size) if path else pygame.font.Font(None, int(size * 1.3))
            except (OSError, pygame.error):
                font = pygame.font.Font(None, int(size * 1.3))
            self.fonts[cache_key] = font
        return font

    def font_for_text(self, text, size):
        """Font for ``text``: the UI language font, or a fallback that has all its glyphs."""
        primary = self._get_font_path()
        if not primary or self.font_override or all(ord(ch) < 128 for ch in text):
            return self.get_font(size)
        if self._font_covers(primary, text):
            return self.get_font(size)
        for group in ("default", "cjk", "japanese", "korean", "arabic"):
            for path in self.FONT_CANDIDATES[group]:
                if os.path.exists(path) and path != primary and self._font_covers(path, text):
                    return self.get_font_by_path(path, size)
        return self.get_font(size)

    DISPLAY_FONT = resource_path("assets", "fonts", "title.ttf")
    DISPLAY_SCALE = 1.18  # Cormorant has a small x-height: draw it a bit larger than body text

    def display_font_for_text(self, text, size):
        """Serif small-caps font for titles, names and buttons in Latin and Cyrillic languages.

        Other scripts (and text the display font cannot draw) use the normal text font."""
        lang_font = self.SUPPORTED_LANGUAGES.get(self.current_language, {}).get("font", "default")
        path = self.DISPLAY_FONT
        if self.font_override or lang_font != "default" or not os.path.exists(path):
            return self.font_for_text(text, size)
        if not all(ord(ch) < 128 for ch in text) and not self._font_covers(path, text):
            return self.font_for_text(text, size)
        return self.get_font_by_path(path, int(round(size * self.DISPLAY_SCALE)))

    def missing_glyphs(self, text, lang=None):
        """Characters of ``text`` the font of ``lang`` cannot draw (used by tests/selftest)."""
        path = self._get_font_path(lang)
        if not path:
            return [ch for ch in text if ord(ch) >= 128 and not ch.isspace()]
        return [ch for ch in dict.fromkeys(text) if not self._font_covers(path, ch)]

    def set_custom_font(self, font_path):
        self.font_override = font_path
        self.fonts = {}


_localization_manager = None


def get_localization(data_path=None):
    global _localization_manager
    if _localization_manager is None:
        _localization_manager = LocalizationManager(data_path)
    return _localization_manager


def set_language(lang_code, save_to_db=None):
    return get_localization().set_language(lang_code, save_to_db)


def get_language():
    return get_localization().get_language()


def t(key, /, default=None, **kwargs):
    return get_localization().t(key, default, **kwargs)


def loc_text(value, default=""):
    return get_localization().loc_text(value, default)
