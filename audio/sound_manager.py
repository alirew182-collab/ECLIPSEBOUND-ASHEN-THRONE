"""Procedural audio: every sound effect and music loop is synthesised at runtime.

No external audio files are shipped, so there is nothing to license. Buffers
are generated once and cached; music plays on a dedicated mixer channel so
switching tracks never stacks loops on top of each other.
"""

import array
import logging
import math
import random

import pygame

logger = logging.getLogger(__name__)

SAMPLE_RATE = 22050


class SoundManager:
    SFX_DEFINITIONS = {
        "attack": [(220, 70, "square"), (160, 60, "noise")],
        "crit": [(440, 80, "square"), (660, 120, "square")],
        "dodge": [(600, 60, "sine"), (900, 50, "sine")],
        "block": [(300, 120, "saw")],
        "heal": [(523, 90, "sine"), (659, 90, "sine"), (784, 140, "sine")],
        "levelup": [(523, 100, "sine"), (659, 100, "sine"), (784, 100, "sine"), (1046, 220, "sine")],
        "item_get": [(880, 70, "sine"), (1175, 110, "sine")],
        "menu_select": [(520, 50, "sine")],
        "menu_back": [(330, 60, "sine")],
        "boss_hit": [(110, 200, "square"), (80, 120, "noise")],
        "boss_death": [(220, 200, "saw"), (165, 200, "saw"), (110, 400, "saw")],
        "quest_complete": [(659, 110, "sine"), (784, 110, "sine"), (988, 220, "sine")],
        "craft": [(400, 150, "saw")],
        "damage_taken": [(150, 120, "square")],
        "coin": [(1318, 50, "square"), (1760, 90, "square")],
        "death": [(330, 200, "saw"), (247, 200, "saw"), (165, 500, "saw")],
    }

    # Root note + minor-key arpeggio per mood; each track is 8 seconds.
    MUSIC_DEFINITIONS = {
        "menu": (110.0, [0, 3, 7, 10, 7, 3], 0.55),
        "town": (146.8, [0, 4, 7, 12, 7, 4], 0.45),
        "forest": (130.8, [0, 3, 7, 3, 10, 7], 0.5),
        "dungeon": (98.0, [0, 1, 7, 6, 3, 1], 0.6),
        "desert": (123.5, [0, 1, 4, 7, 8, 7], 0.5),
        "mountain": (116.5, [0, 5, 7, 12, 10, 5], 0.55),
        "boss": (82.4, [0, 3, 6, 7, 6, 3], 0.25),
        "ending": (130.8, [0, 4, 7, 11, 7, 4], 0.7),
    }

    def __init__(self):
        self.enabled = True
        self.music_enabled = True
        self.music_volume = 0.5
        self.sfx_volume = 0.7
        self.sounds = {}
        self.music_cache = {}
        self.current_music = None
        self.music_channel = None
        self.available = self._init_mixer()
        if self.available:
            self._generate_sfx()

    # ----------------------------------------------------------------- setup
    def _init_mixer(self):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=1024)
            pygame.mixer.set_num_channels(16)
            pygame.mixer.set_reserved(1)
            self.music_channel = pygame.mixer.Channel(0)
            return True
        except Exception as exc:  # no audio device (CI, some Android emulators)
            logger.info("Audio disabled: %s", exc)
            return False

    def apply_settings(self, save_manager):
        self.set_music_volume(save_manager.get_setting("volume_music", self.music_volume))
        self.set_sfx_volume(save_manager.get_setting("volume_sfx", self.sfx_volume))
        self.enabled = bool(save_manager.get_setting("sound_enabled", True))
        if not self.enabled:
            self.stop_music()

    @staticmethod
    def _wave(kind, phase):
        if kind == "sine":
            return math.sin(phase)
        if kind == "square":
            return 1.0 if math.sin(phase) >= 0 else -1.0
        if kind == "saw":
            x = phase / (2 * math.pi)
            return 2.0 * (x - math.floor(x + 0.5))
        if kind == "noise":
            return random.uniform(-1.0, 1.0)
        return 0.0

    def _render(self, segments, volume=0.45):
        samples = array.array("h")
        for freq, dur_ms, kind in segments:
            n = int(SAMPLE_RATE * dur_ms / 1000.0)
            attack = max(1, int(n * 0.08))
            for i in range(n):
                env = min(1.0, i / attack) * (1.0 - i / n) ** 1.5
                v = self._wave(kind, 2 * math.pi * freq * i / SAMPLE_RATE)
                s = int(max(-1.0, min(1.0, v * volume * env)) * 32767)
                samples.append(s)
                samples.append(s)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def _generate_sfx(self):
        for sid, segments in self.SFX_DEFINITIONS.items():
            try:
                snd = self._render(segments)
                snd.set_volume(self.sfx_volume)
                self.sounds[sid] = snd
            except Exception as exc:
                logger.warning("Could not synthesise %s: %s", sid, exc)

    def _make_track(self, name):
        root, pattern, tempo = self.MUSIC_DEFINITIONS.get(name, self.MUSIC_DEFINITIONS["menu"])
        root = round(root * 16) / 16.0  # whole number of cycles in 8 s -> click-free loop
        total = int(SAMPLE_RATE * 8.0)
        note_len = int(SAMPLE_RATE * tempo)
        samples = array.array("h")
        for i in range(total):
            t = i / SAMPLE_RATE
            step = (i // note_len) % len(pattern)
            pos = (i % note_len) / note_len
            freq = root * 2 ** (pattern[step] / 12.0)
            env = (1.0 - pos) ** 2
            lead = math.sin(2 * math.pi * freq * 2 * t) * env * 0.35
            pad = (math.sin(2 * math.pi * root * t) + 0.5 * math.sin(2 * math.pi * root * 1.5 * t)) * 0.25
            lfo = 0.8 + 0.2 * math.sin(2 * math.pi * 0.125 * t)  # 0.125 Hz -> seamless 8 s loop
            v = (lead + pad) * lfo * 0.5
            s = int(max(-1.0, min(1.0, v)) * 32767)
            samples.append(s)
            samples.append(s)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    # -------------------------------------------------------------- playback
    def play_sfx(self, sid):
        if not (self.available and self.enabled):
            return
        snd = self.sounds.get(sid)
        if snd:
            try:
                snd.play()
            except pygame.error:
                pass

    def play_music(self, track_name, loop=-1):
        if not self.available:
            return
        if track_name == self.current_music and self.music_channel.get_busy():
            return
        self.current_music = track_name
        if not (self.enabled and self.music_enabled):
            return
        track = self.music_cache.get(track_name)
        if track is None:
            try:
                track = self._make_track(track_name)
            except Exception as exc:
                logger.warning("Could not synthesise music %s: %s", track_name, exc)
                return
            self.music_cache[track_name] = track
        self.music_channel.stop()
        self.music_channel.set_volume(self.music_volume)
        self.music_channel.play(track, loops=loop, fade_ms=600)

    def stop_music(self):
        if self.available and self.music_channel:
            self.music_channel.stop()

    def set_music_volume(self, v):
        self.music_volume = max(0.0, min(1.0, float(v)))
        if self.available and self.music_channel:
            self.music_channel.set_volume(self.music_volume)

    def set_sfx_volume(self, v):
        self.sfx_volume = max(0.0, min(1.0, float(v)))
        for s in self.sounds.values():
            s.set_volume(self.sfx_volume)

    def toggle(self):
        self.enabled = not self.enabled
        if not self.enabled:
            self.stop_music()
        else:
            track, self.current_music = self.current_music, None
            if track:
                self.play_music(track)
        return self.enabled
