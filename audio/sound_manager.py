import os
import math
import pygame
from config import SAVE_DIR


class SoundManager:
    """Procedural audio system: original SFX and background music generated via synthesis."""

    def __init__(self):
        self.enabled = True
        self.music_volume = 0.6
        self.sfx_volume = 0.8
        self.sounds = {}
        self.current_music = None
        self.music_tracks = {}
        self._init_mixer()
        self._generate_sfx()
        self._generate_music()

    def _init_mixer(self):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        except Exception:
            self.enabled = False

    def _tone(self, frequency, duration_ms, volume=0.5, wave="sine", fade=0.05):
        """Generate a mono PCM16 tone buffer."""
        if not self.enabled:
            return None
        sample_rate = 22050
        n_samples = int(sample_rate * duration_ms / 1000.0)
        buf = bytearray()
        fade_samples = int(sample_rate * fade)
        for i in range(n_samples):
            t = i / sample_rate
            if wave == "sine":
                val = math.sin(2 * math.pi * frequency * t)
            elif wave == "square":
                val = 1.0 if math.sin(2 * math.pi * frequency * t) >= 0 else -1.0
            elif wave == "saw":
                val = 2.0 * (t * frequency - math.floor(t * frequency + 0.5))
            elif wave == "noise":
                import random
                val = random.uniform(-1, 1)
            else:
                val = 0.0
            # Envelope fade in/out
            env = 1.0
            if i < fade_samples:
                env = i / fade_samples
            elif i > n_samples - fade_samples:
                env = (n_samples - i) / fade_samples
            sample = int(val * volume * env * 32767)
            sample = max(-32768, min(32767, sample))
            buf += sample.to_bytes(2, 'little', signed=True) * 2  # stereo
        sound = pygame.mixer.Sound(buffer=bytes(buf))
        sound.set_volume(self.sfx_volume)
        return sound

    def _generate_sfx(self):
        definitions = {
            "attack": {"freq": 220, "dur": 120, "vol": 0.5, "wave": "square"},
            "crit": {"freq": 440, "dur": 180, "vol": 0.7, "wave": "square"},
            "dodge": {"freq": 600, "dur": 90, "vol": 0.4, "wave": "sine"},
            "block": {"freq": 300, "dur": 150, "vol": 0.5, "wave": "sine"},
            "heal": {"freq": 700, "dur": 200, "vol": 0.5, "wave": "sine"},
            "levelup": {"freq": 550, "dur": 300, "vol": 0.7, "wave": "sine"},
            "item_get": {"freq": 800, "dur": 120, "vol": 0.5, "wave": "sine"},
            "menu_select": {"freq": 500, "dur": 80, "vol": 0.4, "wave": "sine"},
            "menu_back": {"freq": 300, "dur": 80, "vol": 0.4, "wave": "sine"},
            "boss_hit": {"freq": 120, "dur": 250, "vol": 0.8, "wave": "square"},
            "boss_death": {"freq": 100, "dur": 500, "vol": 0.9, "wave": "square"},
            "quest_complete": {"freq": 700, "dur": 300, "vol": 0.6, "wave": "sine"},
            "craft": {"freq": 400, "dur": 150, "vol": 0.5, "wave": "saw"},
            "damage_taken": {"freq": 150, "dur": 120, "vol": 0.6, "wave": "square"},
        }
        for sid, d in definitions.items():
            s = self._tone(d["freq"], d["dur"], d["vol"], d["wave"])
            if s:
                self.sounds[sid] = s

    def _generate_music(self):
        """Generate short looping ambient tracks per biome/mood."""
        if not self.enabled:
            return
        tracks = {
            "menu": [(220, 0.5), (330, 0.5), (440, 0.5), (550, 0.8)],
            "town": [(260, 0.4), (330, 0.4), (390, 0.4), (520, 0.7)],
            "forest": [(200, 0.35), (250, 0.35), (300, 0.6)],
            "dungeon": [(120, 0.6), (150, 0.6), (180, 0.4)],
            "boss": [(110, 0.8), (165, 0.8), (220, 0.6), (330, 0.4)],
        }
        # Music is streamed; we generate a short tone sequence as placeholder ambient bed
        # Store definitions instead of full buffers for memory
        self.music_tracks = tracks

    def play_sfx(self, sid):
        if not self.enabled:
            return
        s = self.sounds.get(sid)
        if s:
            try:
                s.play()
            except Exception:
                pass

    def play_music(self, track_name, loop=-1):
        if not self.enabled:
            return
        self.current_music = track_name
        # Stop any music and play a procedural ambient loop as a repeating tone
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        # Generate a short seamless ambient bed and play it
        sound = self._make_ambient_bed(track_name)
        if sound:
            sound.set_volume(self.music_volume)
            try:
                sound.play(loops=loop)
            except Exception:
                pass

    def stop_music(self):
        if self.enabled:
            try:
                pygame.mixer.music.stop()
            except Exception:
                pass

    def _make_ambient_bed(self, track_name):
        sample_rate = 22050
        duration_ms = 3000  # 3-second seamless bed
        n = int(sample_rate * duration_ms / 1000.0)
        buf = bytearray()
        notes = self.music_tracks.get(track_name, [(220, 0.4)])
        for i in range(n):
            t = i / sample_rate
            mix = 0.0
            for freq, vol in notes:
                mix += math.sin(2 * math.pi * freq * t) * vol
            mix /= max(1, len(notes))
            # gentle LFO
            lfo = 0.85 + 0.15 * math.sin(2 * math.pi * 0.3 * t)
            sample = int(mix * lfo * 0.25 * 32767)
            sample = max(-32768, min(32767, sample))
            buf += sample.to_bytes(2, 'little', signed=True) * 2
        sound = pygame.mixer.Sound(buffer=bytes(buf))
        sound.set_volume(self.music_volume)
        return sound

    def set_music_volume(self, v):
        self.music_volume = max(0.0, min(1.0, v))
        for s in self.sounds.values():
            pass

    def set_sfx_volume(self, v):
        self.sfx_volume = max(0.0, min(1.0, v))
        for s in self.sounds.values():
            s.set_volume(self.sfx_volume)

    def toggle(self):
        self.enabled = not self.enabled
        if not self.enabled:
            self.stop_music()
        return self.enabled
