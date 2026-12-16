import hashlib
import json
import logging
import os
import shutil
import sqlite3
import time

from config import CHECKPOINT_SLOT, MAX_SAVE_SLOTS, SAVE_VERSION
from engine import paths

logger = logging.getLogger(__name__)


class SaveCorruptedError(Exception):
    """Raised when a save slot exists but its payload fails validation."""


class SaveManager:
    """Saves game profiles and settings in an SQLite database.

    * The database lives in the per-user data directory (see ``engine.paths``),
      so the game works from a read-only install folder and from any CWD.
    * Every payload is stored with a SHA-256 checksum; a corrupted slot is
      reported instead of crashing the game.
    * Before overwriting a slot the previous payload is kept in ``backups``
      so one bad save never destroys progress.
    * Databases created by 1.0.0 (relative ``savegames/saves.db``) are
      migrated automatically on first start.
    """

    def __init__(self, db_path=None):
        if db_path is None:
            db_path = os.path.join(paths.save_dir(), "saves.db")
            if not os.environ.get("ECLIPSEBOUND_DATA_DIR"):  # isolated data dirs (tests) never import old saves
                self._migrate_legacy(db_path)
        self.db_path = db_path
        directory = os.path.dirname(os.path.abspath(self.db_path))
        os.makedirs(directory, exist_ok=True)
        self.conn = None
        self._init_db()

    # ------------------------------------------------------------------ setup
    @staticmethod
    def _migrate_legacy(target):
        if os.path.exists(target):
            return
        for legacy in paths.legacy_save_paths():
            if os.path.abspath(legacy) != os.path.abspath(target) and os.path.exists(legacy):
                try:
                    shutil.copy2(legacy, target)
                    logger.info("Migrated legacy save database from %s", legacy)
                except OSError as exc:
                    logger.warning("Could not migrate legacy saves from %s: %s", legacy, exc)
                return

    def _init_db(self):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS saves (
                slot INTEGER PRIMARY KEY,
                save_name TEXT NOT NULL,
                character_name TEXT NOT NULL,
                character_class TEXT NOT NULL,
                level INTEGER NOT NULL,
                current_region TEXT,
                playtime_seconds INTEGER DEFAULT 0,
                saved_at REAL NOT NULL,
                data TEXT NOT NULL
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS backups (
                slot INTEGER PRIMARY KEY,
                saved_at REAL NOT NULL,
                data TEXT NOT NULL
            )
        """)
        columns = {row[1] for row in self.conn.execute("PRAGMA table_info(saves)")}
        if "checksum" not in columns:
            self.conn.execute("ALTER TABLE saves ADD COLUMN checksum TEXT")
        self.conn.commit()

    @staticmethod
    def _checksum(payload):
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    # ------------------------------------------------------------------ saves
    def list_saves(self):
        """Return a list of save slot summaries."""
        cursor = self.conn.execute(
            "SELECT slot, save_name, character_name, character_class, level, "
            "current_region, playtime_seconds, saved_at FROM saves WHERE slot <= ? ORDER BY slot",
            (MAX_SAVE_SLOTS,),
        )
        saves = []
        for row in cursor.fetchall():
            saves.append({
                "slot": row[0],
                "save_name": row[1],
                "character_name": row[2],
                "character_class": row[3],
                "level": row[4],
                "current_region": row[5],
                "playtime_seconds": row[6],
                "saved_at": row[7],
            })
        return saves

    def save_exists(self, slot):
        cursor = self.conn.execute("SELECT 1 FROM saves WHERE slot = ?", (slot,))
        return cursor.fetchone() is not None

    def save_game(self, slot, save_name, player, world_manager, quest_system, playtime_seconds=0):
        """Save the full game state to a slot."""
        if not (0 <= slot <= MAX_SAVE_SLOTS or slot == CHECKPOINT_SLOT):
            raise ValueError(f"Invalid save slot: {slot}")
        data = {
            "player": player.as_dict(),
            "world": world_manager.as_dict() if world_manager else {},
            "quests": quest_system.as_dict() if quest_system else {},
            "version": SAVE_VERSION,
        }
        payload = json.dumps(data, ensure_ascii=False)
        # Round-trip check: never write something we cannot read back.
        json.loads(payload)
        now = time.time()
        region = world_manager.get_current_region() if world_manager else None
        region_id = region.id if region else None
        previous = self.conn.execute("SELECT data FROM saves WHERE slot = ?", (slot,)).fetchone()
        if previous:
            self.conn.execute(
                "INSERT OR REPLACE INTO backups (slot, saved_at, data) VALUES (?, ?, ?)",
                (slot, now, previous[0]),
            )
        self.conn.execute(
            """INSERT OR REPLACE INTO saves
               (slot, save_name, character_name, character_class, level,
                current_region, playtime_seconds, saved_at, data, checksum)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (slot, save_name, player.name, player.class_name, player.stats.level,
             region_id, int(playtime_seconds), now, payload, self._checksum(payload)),
        )
        self.conn.commit()
        return True

    def load_game(self, slot):
        """Load a save slot. Returns a dict or None if the slot is empty.

        Raises :class:`SaveCorruptedError` when the slot cannot be read; the
        backup copy (previous save of that slot) is tried first.
        """
        cursor = self.conn.execute(
            "SELECT save_name, character_name, character_class, level, current_region, "
            "playtime_seconds, data, checksum FROM saves WHERE slot = ?", (slot,)
        )
        row = cursor.fetchone()
        if not row:
            return None
        payload, checksum = row[6], row[7]
        data = None
        if checksum is None or checksum == self._checksum(payload):
            try:
                data = json.loads(payload)
            except ValueError:
                data = None
        if not isinstance(data, dict) or "player" not in data:
            backup = self.conn.execute("SELECT data FROM backups WHERE slot = ?", (slot,)).fetchone()
            try:
                data = json.loads(backup[0]) if backup else None
            except ValueError:
                data = None
            if not isinstance(data, dict) or "player" not in data:
                raise SaveCorruptedError(f"Save slot {slot} is corrupted")
            logger.warning("Slot %s was corrupted, restored from backup", slot)
        data = self.migrate(data)
        return {
            "save_name": row[0],
            "character_name": row[1],
            "character_class": row[2],
            "level": row[3],
            "current_region": row[4],
            "playtime_seconds": row[5],
            "data": data,
        }

    @staticmethod
    def migrate(data):
        """Upgrade save payloads written by older versions."""
        version = str(data.get("version", "1.0.0"))
        if version.startswith("1.0"):
            player = data.setdefault("player", {})
            player.setdefault("potions", 3)
            player.setdefault("hotbar", [])
            player.setdefault("kills", 0)
            data["version"] = SAVE_VERSION
        return data

    def delete_save(self, slot):
        self.conn.execute("DELETE FROM saves WHERE slot = ?", (slot,))
        self.conn.execute("DELETE FROM backups WHERE slot = ?", (slot,))
        self.conn.commit()

    # ---- Settings persistence ----
    _MISSING = object()

    def get_setting(self, key, default=None):
        # some settings are read every frame (touch controls); keep them in memory after the first read
        cache = self.__dict__.setdefault("_settings_cache", {})
        value = cache.get(key, self._MISSING)
        if value is self._MISSING:
            row = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
            if row is None:
                value = None
            else:
                try:
                    value = json.loads(row[0])
                except ValueError:
                    value = row[0]
            cache[key] = value
        return default if value is None else value

    def set_setting(self, key, value):
        self.__dict__.setdefault("_settings_cache", {}).pop(key, None)
        payload = json.dumps(value)
        self.conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, payload)
        )
        self.conn.commit()

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None
