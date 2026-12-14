import json
import os
import logging
from config import SAVE_DIR

logger = logging.getLogger(__name__)


class LocalizationManager:
    """Централизованная система локализации игры.

    Поддерживает:
    - Загрузка переводов из JSON файлов
    - Fallback на английский если перевод отсутствует
    - Сохранение выбранного языка
    - Поддержка Unicode (кириллица, CJK, арабский)
    - Динамическое обновление интерфейса при смене языка
    - Подстановка переменных в переводах (например, {player_name})
    """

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
        "ja": {"name": "日本語", "native": "日本語", "rtl": False, "font": "cjk"},
        "ko": {"name": "한국어", "native": "한국어", "rtl": False, "font": "cjk"},
        "ar": {"name": "العربية", "native": "العربية", "rtl": True, "font": "arabic"},
    }

    FALLBACK_LANGUAGE = "en"

    def __init__(self, data_path="localization"):
        self.data_path = data_path
        self.translations = {}
        self.current_language = self.FALLBACK_LANGUAGE
        self.fonts = {}  # size -> pygame.font.Font
        self.font_override = None  # optional custom font path for CJK/Arabic
        self._load_all_translations()
        self._set_language(self.FALLBACK_LANGUAGE)

    def _load_all_translations(self):
        """Загружает все файлы переводов."""
        if not os.path.exists(self.data_path):
            logger.warning(f"Localization path {self.data_path} does not exist")
            return
        for lang_code in self.SUPPORTED_LANGUAGES:
            filepath = os.path.join(self.data_path, f"{lang_code}.json")
            if os.path.exists(filepath):
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        self.translations[lang_code] = json.load(f)
                    logger.info(f"Loaded localization: {lang_code}")
                except Exception as e:
                    logger.error(f"Failed to load localization {lang_code}: {e}")
            else:
                logger.warning(f"Missing localization file: {filepath}")

    def _set_language(self, lang_code):
        """Устанавливает текущий язык с fallback."""
        if lang_code in self.translations:
            self.current_language = lang_code
        else:
            logger.warning(f"Language {lang_code} not available, using fallback {self.FALLBACK_LANGUAGE}")
            self.current_language = self.FALLBACK_LANGUAGE

    def set_language(self, lang_code, save_to_db=None):
        """Устанавливает язык и опционально сохраняет в БД."""
        old_lang = self.current_language
        self._set_language(lang_code)
        if save_to_db and old_lang != self.current_language:
            try:
                save_to_db.set_setting("language", self.current_language)
            except Exception:
                pass
        return self.current_language

    def get_language(self):
        return self.current_language

    def get_supported_languages(self):
        return self.SUPPORTED_LANGUAGES

    def is_rtl(self):
        """Возвращает True если текущий язык пишется справа налево."""
        lang_info = self.SUPPORTED_LANGUAGES.get(self.current_language, {})
        return lang_info.get("rtl", False)

    def needs_cjk_font(self):
        """Возвращает True если текущий язык требует CJK шрифт."""
        lang_info = self.SUPPORTED_LANGUAGES.get(self.current_language, {})
        return lang_info.get("font") == "cjk"

    def needs_arabic_font(self):
        """Возвращает True если текущий язык требует арабский шрифт."""
        lang_info = self.SUPPORTED_LANGUAGES.get(self.current_language, {})
        return lang_info.get("font") == "arabic"

    def t(self, key, **kwargs):
        """Получает перевод по ключу с подстановкой переменных.

        Пример: t("menu.new_game", player_name="Ашар")
        """
        # Try current language
        text = self._get_nested(self.translations.get(self.current_language, {}), key)
        if text is None:
            # Try fallback language
            text = self._get_nested(self.translations.get(self.FALLBACK_LANGUAGE, {}), key)
        if text is None:
            # Return key as last resort
            logger.warning(f"Missing translation: {key} (lang={self.current_language})")
            text = key

        # Substitute variables
        if kwargs:
            try:
                text = text.format(**kwargs)
            except (KeyError, ValueError) as e:
                logger.warning(f"Translation format error for key '{key}': {e}")
        return text

    def _get_nested(self, obj, key):
        """Получает вложенное значение по точечному ключу (например, 'menu.new_game')."""
        parts = key.split(".")
        current = obj
        for part in parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
        return current

    def get_font(self, size):
        """Возвращает шрифт appropriate для текущего языка."""
        if size in self.fonts:
            return self.fonts[size]
        # Try to load appropriate font
        font_path = self._get_font_path()
        try:
            if font_path and os.path.exists(font_path):
                font = pygame.font.Font(font_path, size)
            else:
                font = pygame.font.SysFont("segoeui", size)
        except Exception:
            try:
                font = pygame.font.Font(None, size)
            except Exception:
                font = pygame.font.Font(pygame.font.get_default_font(), size)
        self.fonts[size] = font
        return font

    def _get_font_path(self):
        """Возвращает путь к шрифту для текущего языка или None."""
        if self.font_override:
            return self.font_override
        lang_info = self.SUPPORTED_LANGUAGES.get(self.current_language, {})
        font_type = lang_info.get("font", "default")
        if font_type == "cjk":
            # Try common CJK fonts
            for path in [
                "C:/Windows/Fonts/msyh.ttc",  # Microsoft YaHei
                "C:/Windows/Fonts/simhei.ttf",  # SimHei
                "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
                "/System/Library/Fonts/PingFang.ttc",
            ]:
                if os.path.exists(path):
                    return path
        elif font_type == "arabic":
            for path in [
                "C:/Windows/Fonts/arial.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            ]:
                if os.path.exists(path):
                    return path
        return None

    def set_custom_font(self, font_path):
        """Устанавливает пользовательский путь к шрифту."""
        self.font_override = font_path
        self.fonts = {}  # Clear cache


# Global instance
_localization_manager = None


def get_localization(data_path="localization"):
    global _localization_manager
    if _localization_manager is None:
        _localization_manager = LocalizationManager(data_path)
    return _localization_manager


def set_language(lang_code, save_to_db=None):
    loc = get_localization()
    return loc.set_language(lang_code, save_to_db)


def get_language():
    loc = get_localization()
    return loc.get_language()


def t(key, **kwargs):
    loc = get_localization()
    return loc.t(key, **kwargs)


import pygame  # noqa: E402
