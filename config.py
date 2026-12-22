import pygame

# Game title
GAME_TITLE = "Eclipsebound: Ashen Throne"
VERSION = "0.14.0"
SAVE_VERSION = "1.1.0"

# Display settings
FPS = 60
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_FLAGS = pygame.RESIZABLE
# All screens draw to a fixed logical canvas that is scaled to the window.
LOGICAL_WIDTH = 1280
LOGICAL_HEIGHT = 720

# Colors (Dark Fantasy premium theme)
COLOR_BG = (14, 12, 18)
COLOR_PANEL = (26, 21, 30)
COLOR_PANEL_HOVER = (48, 34, 42)
COLOR_GOLD = (222, 184, 104)
COLOR_GOLD_DARK = (150, 116, 62)
COLOR_TEXT = (238, 230, 216)
COLOR_TEXT_DIM = (158, 146, 134)
COLOR_ACCENT = (120, 90, 160)
COLOR_BORDER = (82, 66, 70)
COLOR_HEALTH = (204, 52, 64)
COLOR_MANA = (66, 122, 220)
COLOR_STAMINA = (118, 186, 98)
COLOR_XP = (180, 122, 240)
COLOR_UI_SHADOW = (0, 0, 0, 120)

# Rarity colors
RARITY_COLORS = {
    "Common": (180, 180, 180),
    "Uncommon": (80, 200, 80),
    "Rare": (60, 140, 255),
    "Epic": (180, 60, 255),
    "Legendary": (255, 180, 40),
    "Mythic": (255, 40, 100),
    "Divine": (255, 240, 60),
    "Ancient": (100, 255, 255),
}

# Game states
STATE_MENU = "menu"
STATE_CHARACTER_CREATION = "character_creation"
STATE_GAME = "game"
STATE_PAUSE = "pause"
STATE_INVENTORY = "inventory"
STATE_CHARACTER_SCREEN = "character_screen"
STATE_SKILL_TREE = "skill_tree"
STATE_QUEST_LOG = "quest_log"
STATE_WORLD_MAP = "world_map"
STATE_DIALOGUE = "dialogue"
STATE_BOSS_SCREEN = "boss_screen"
STATE_SETTINGS = "settings"
STATE_SAVE_LOAD = "save_load"
STATE_SECRET_JOURNAL = "secret_journal"
STATE_ENDINGS = "endings"
STATE_NG_PLUS = "ng_plus"
STATE_LANGUAGE = "language_select"
STATE_SHOP = "shop"
STATE_GAME_OVER = "game_over"
STATE_TRAINING = "training"
STATE_MASTER = "master"
STATE_TOWER_MAP = "tower_map"
STATE_CODEX = "codex"
STATE_ARTS = "arts"

# Attribute names
ATTRIBUTES = ["STR", "AGI", "VIT", "INT", "WIS", "LUCK"]

# Base classes
BASE_CLASSES = ["Warrior", "Knight", "Assassin", "Mage", "Necromancer", "Summoner", "Ranger", "Paladin", "Berserker", "Spellblade", "Shadow Hunter", "Arcane Sovereign"]

# Max level
MAX_LEVEL = 100

# Tile size for world map
TILE_SIZE = 40

# Save system (slot 0 is the autosave slot)
MAX_SAVE_SLOTS = 5
AUTOSAVE_SLOT = 0
CHECKPOINT_SLOT = 90  # hidden: saved before the final boss, never listed in the save screen
AUTOSAVE_INTERVAL = 180.0

# Graphics quality settings
GRAPHICS_QUALITY = {
    # postfx: "off", "grade" (colour grade and vignette) or "full" (plus bloom); see engine/postfx.py
    "low": {"particles": 0.25, "max_particles": 120, "screen_shake": False, "ambient": False, "postfx": "off"},
    "medium": {"particles": 0.5, "max_particles": 300, "screen_shake": True, "ambient": True, "postfx": "grade"},
    "high": {"particles": 0.8, "max_particles": 600, "screen_shake": True, "ambient": True, "postfx": "full"},
    "ultra": {"particles": 1.0, "max_particles": 1200, "screen_shake": True, "ambient": True, "postfx": "full",
              "grain": True},
}
DEFAULT_GRAPHICS_QUALITY = "medium"
RARETY_COLORS = RARITY_COLORS  # backward-compatible alias
