import time


class MemoryEcho:
    """Фрагмент воспоминания из предыдущего прохождения, переносящийся в NG+."""

    def __init__(self, echo_id, title, description, content, source_playthrough,
                 source_ending, unlock_conditions=None, revealed=False):
        self.echo_id = echo_id
        self.title = title
        self.description = description
        self.content = content  # полный текст воспоминания
        self.source_playthrough = source_playthrough
        self.source_ending = source_ending
        self.unlock_conditions = unlock_conditions or {}
        self.revealed = revealed
        self.reveal_time = None

    def reveal(self):
        if not self.revealed:
            self.revealed = True
            self.reveal_time = time.time()

    def as_dict(self):
        return {
            "echo_id": self.echo_id,
            "title": self.title,
            "description": self.description,
            "content": self.content,
            "source_playthrough": self.source_playthrough,
            "source_ending": self.source_ending,
            "revealed": self.revealed,
            "reveal_time": self.reveal_time,
        }

    @classmethod
    def from_dict(cls, data):
        me = cls(
            echo_id=data["echo_id"],
            title=data.get("title", data["echo_id"]),
            description=data.get("description", ""),
            content=data.get("content", ""),
            source_playthrough=data.get("source_playthrough", 1),
            source_ending=data.get("source_ending", ""),
            revealed=data.get("revealed", False),
        )
        me.reveal_time = data.get("reveal_time")
        return me


class NGPlusSystem:
    """Система New Game Plus с межпрохождением памятью.

    После завершения игры:
    - сохраняется история прохождения (маршрут, концовка, переменные)
    - открываются новые диалоги, квесты, локации
    - Memory Echoes переносятся и влияют на следующий запуск
    """

    def __init__(self):
        self.playthrough_count = 0
        self.completed_playthroughs = []  # список записей о завершённых прохождениях
        self.memory_echoes = {}  # echo_id -> MemoryEcho
        self.persistent_flags = set()  # флаги, сохраняющиеся между прохождениями
        self.persistent_variables = {}  # переменные, сохраняющиеся между прохождениями
        self.unlocked_routes_across_playthroughs = set()
        self.new_game_plus_active = False
        # What the hero carries between cycles (0.11): relics found, fusions discovered, Tower
        # memories seen, characters met, lore read, masters who trusted him. Lists of ids.
        self.archive = {kind: [] for kind in self.ARCHIVE_KINDS}

    ARCHIVE_KINDS = ("relics", "fusions", "memories", "characters", "lore", "masters", "romances")

    def remember(self, kind, item_id):
        """Add ``item_id`` to the cross-cycle archive; True if it is new."""
        bucket = self.archive.setdefault(kind, [])
        if item_id in bucket:
            return False
        bucket.append(item_id)
        return True

    def remembers(self, kind, item_id):
        return item_id in self.archive.get(kind, [])

    def record_playthrough(self, playthrough_id, ending_id, route_id, story_flags, play_time_seconds):
        """Завершает текущее прохождение и записывает его в историю."""
        record = {
            "playthrough_id": playthrough_id,
            "ending_id": ending_id,
            "route_id": route_id,
            "play_time_seconds": play_time_seconds,
            "completed_at": time.time(),
            "final_flags": sorted(story_flags.flags),
            "final_route_flags": sorted(story_flags.route_flags),
            "final_variables": {vid: v.get() for vid, v in story_flags.variables.items()},
        }
        self.completed_playthroughs.append(record)
        self.playthrough_count = len(self.completed_playthroughs)
        self.new_game_plus_active = self.playthrough_count > 0

        # Генерируем Memory Echoes на основе исхода
        self._generate_echoes(record)

    def _generate_echoes(self, record):
        """Создаёт фрагменты воспоминаний на основе завершённого прохождения."""
        ending_id = record["ending_id"]
        echo_id = f"echo_{record['playthrough_id']}_{ending_id}"

        # Базовое эхо для каждого завершённого прохождения
        if echo_id not in self.memory_echoes:
            self.memory_echoes[echo_id] = MemoryEcho(
                echo_id=echo_id,
                title={"en": f"Memory of cycle #{record['playthrough_id']}",
                       "ru": f"Воспоминание цикла №{record['playthrough_id']}"},
                description={"en": "A fragment of a previous life.", "ru": "Фрагмент прошлой жизни."},
                content={
                    "en": f"In cycle #{record['playthrough_id']} you reached the ending '{ending_id}'. Part of that truth stays with you.",
                    "ru": f"В цикле №{record['playthrough_id']} ты пришёл к концовке «{ending_id}». Часть этой истины остаётся с тобой.",
                },
                source_playthrough=record["playthrough_id"],
                source_ending=ending_id,
                revealed=False,
            )

    def get_revealed_echoes(self):
        return [e for e in self.memory_echoes.values() if e.revealed]

    def get_unrevealed_echoes(self):
        return [e for e in self.memory_echoes.values() if not e.revealed]

    def reveal_echo(self, echo_id):
        echo = self.memory_echoes.get(echo_id)
        if echo:
            echo.reveal()
            return True
        return False

    def has_persistent_flag(self, flag_id):
        return flag_id in self.persistent_flags

    def add_persistent_flag(self, flag_id):
        self.persistent_flags.add(flag_id)

    def get_persistent_variable(self, var_id, default=0):
        return self.persistent_variables.get(var_id, default)

    def set_persistent_variable(self, var_id, value):
        self.persistent_variables[var_id] = value

    def as_dict(self):
        return {
            "playthrough_count": self.playthrough_count,
            "completed_playthroughs": self.completed_playthroughs,
            "memory_echoes": {eid: e.as_dict() for eid, e in self.memory_echoes.items()},
            "persistent_flags": list(self.persistent_flags),
            "persistent_variables": self.persistent_variables,
            "unlocked_routes_across_playthroughs": list(self.unlocked_routes_across_playthroughs),
            "new_game_plus_active": self.new_game_plus_active,
            "archive": self.archive,
        }

    @classmethod
    def from_dict(cls, data):
        ng = cls()
        ng.playthrough_count = data.get("playthrough_count", 0)
        ng.completed_playthroughs = data.get("completed_playthroughs", [])
        for eid, edata in data.get("memory_echoes", {}).items():
            ng.memory_echoes[eid] = MemoryEcho.from_dict(edata)
        ng.persistent_flags = set(data.get("persistent_flags", []))
        ng.persistent_variables = data.get("persistent_variables", {})
        ng.unlocked_routes_across_playthroughs = set(data.get("unlocked_routes_across_playthroughs", []))
        ng.new_game_plus_active = data.get("new_game_plus_active", ng.playthrough_count > 0)
        for kind, ids in (data.get("archive") or {}).items():
            ng.archive[kind] = list(ids)
        return ng
