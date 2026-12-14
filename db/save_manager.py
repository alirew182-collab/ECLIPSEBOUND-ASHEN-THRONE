import os
import json
import sqlite3
import time
from config import SAVE_DIR, MAX_SAVE_SLOTS


class SaveManager:
    """Handles saving and loading game profiles using SQLite."""

    def __init__(self, db_path=None):
        if db_path is None:
            db_path = os.path.join(SAVE_DIR, "saves.db")
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.conn = None
        self._init_db()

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
        self.conn.commit()

    def list_saves(self):
        """Return a list of save slot summaries."""
        cursor = self.conn.execute(
            "SELECT slot, save_name, character_name, character_class, level, "
            "current_region, playtime_seconds, saved_at FROM saves ORDER BY slot"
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
        if not (1 <= slot <= MAX_SAVE_SLOTS):
            raise ValueError(f"Invalid save slot: {slot}")
        data = {
            "player": player.as_dict(),
            "world": world_manager.as_dict() if world_manager else {},
            "quests": quest_system.as_dict() if quest_system else {},
            "version": "1.0.0",
        }
        payload = json.dumps(data, ensure_ascii=False)
        now = time.time()
        region_id = (world_manager.get_current_region().id
                     if world_manager and world_manager.get_current_region() else None)
        self.conn.execute(
            """INSERT OR REPLACE INTO saves
               (slot, save_name, character_name, character_class, level,
                current_region, playtime_seconds, saved_at, data)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (slot, save_name, player.name, player.class_name, player.stats.level,
             region_id, int(playtime_seconds), now, payload),
        )
        self.conn.commit()
        return True

    def load_game(self, slot):
        """Load a save slot. Returns (player_dict, world_dict, quest_dict, save_name) or None."""
        cursor = self.conn.execute(
            "SELECT save_name, character_name, character_class, level, current_region, "
            "playtime_seconds, data FROM saves WHERE slot = ?", (slot,)
        )
        row = cursor.fetchone()
        if not row:
            return None
        data = json.loads(row[6])
        return {
            "save_name": row[0],
            "character_name": row[1],
            "character_class": row[2],
            "level": row[3],
            "current_region": row[4],
            "playtime_seconds": row[5],
            "data": data,
        }

    def delete_save(self, slot):
        self.conn.execute("DELETE FROM saves WHERE slot = ?", (slot,))
        self.conn.commit()

    # ---- Settings persistence ----
    def get_setting(self, key, default=None):
        cursor = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        if row is None:
            return default
        try:
            return json.loads(row[0])
        except Exception:
            return row[0]

    def set_setting(self, key, value):
        if isinstance(value, (dict, list, bool, int, float)):
            payload = json.dumps(value)
        else:
            payload = str(value)
        self.conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, payload)
        )
        self.conn.commit()

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None
