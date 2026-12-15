

TRUE_ENDING = "end_true"
# Endings seen in any playthrough on this device (from the NG+ profile); set by the game.
_seen = set()


def set_seen(ending_ids):
    _seen.clear()
    _seen.update(e for e in ending_ids if e)


def normal_ending_ids():
    """The six main endings: good, neutral, bad, worst, false, eradicated (not the secret one,
    not the true one)."""
    from story import content
    return [e["ending_id"] for e in content.load("story_endings").get("endings", [])
            if e.get("category") not in ("true", "secret")]


def seen_normal():
    return _seen.intersection(normal_ending_ids())


def seen_all():
    return set(_seen)


def all_normal_seen():
    return len(seen_normal()) >= len(normal_ending_ids())


class Ending:
    """Одна концовка с условиями открытия и описанием."""

    CATEGORIES = [
        "true", "good", "bad", "worst", "false", "eradicated", "neutral", "secret",
    ]

    def __init__(self, ending_id, name, category, description, unlock_conditions=None,
                 epilogue_text=None, requires_ng_plus=False, secret_hint=None):
        self.ending_id = ending_id
        self.name = name
        self.category = category  # true, good, bad, worst, false, eradicated, neutral, secret
        self.description = description
        self.unlock_conditions = unlock_conditions or {}  # {flags: {}, variables: {}, route_flags: {}}
        self.epilogue_text = epilogue_text or ""
        self.requires_ng_plus = requires_ng_plus
        self.secret_hint = secret_hint or ""
        self.unlocked = False
        self.seen = False
        self.priority = 0

    def check_unlock(self, story_flags, route_manager, playthrough_count=1):
        """Проверяет все условия открытия концовки."""
        # Флаги событий
        for flag_id, required in self.unlock_conditions.get("flags", {}).items():
            if story_flags.has_flag(flag_id) != required:
                return False
        # Флаги концовок (выбор у Оракула и т.п.)
        for flag_id in self.unlock_conditions.get("ending_flags", []):
            if not story_flags.has_ending_flag(flag_id):
                return False
        # Переменные: минимальные и максимальные значения
        for var_id, min_val in self.unlock_conditions.get("variables", {}).items():
            if story_flags.get(var_id) < min_val:
                return False
        for var_id, max_val in self.unlock_conditions.get("max_variables", {}).items():
            if story_flags.get(var_id) > max_val:
                return False
        # Флаги маршрутов
        for flag_id, required in self.unlock_conditions.get("route_flags", {}).items():
            if story_flags.has_route_flag(flag_id) != required:
                return False
        need = self.unlock_conditions.get("endings_seen")
        if need and len(seen_normal()) < need:
            return False
        # Количество прохождений
        min_playthroughs = self.unlock_conditions.get("min_playthroughs", 1)
        if playthrough_count < min_playthroughs:
            return False
        # Требует NG+
        if self.requires_ng_plus and playthrough_count < 2:
            return False
        return True

    def unlock(self):
        self.unlocked = True

    def mark_seen(self):
        self.seen = True

    def as_dict(self):
        return {
            "ending_id": self.ending_id,
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "unlocked": self.unlocked,
            "seen": self.seen,
            "requires_ng_plus": self.requires_ng_plus,
            "secret_hint": self.secret_hint,
            "priority": self.priority,
            "unlock_conditions": self.unlock_conditions,
            "epilogue_text": self.epilogue_text,
        }

    @classmethod
    def from_dict(cls, data):
        ending = cls(
            ending_id=data["ending_id"],
            name=data.get("name", data["ending_id"]),
            category=data.get("category", "neutral"),
            description=data.get("description", ""),
            unlock_conditions=data.get("unlock_conditions"),
            epilogue_text=data.get("epilogue_text"),
            requires_ng_plus=data.get("requires_ng_plus", False),
            secret_hint=data.get("secret_hint", ""),
        )
        ending.priority = data.get("priority", 0)
        ending.unlocked = data.get("unlocked", False)
        ending.seen = data.get("seen", False)
        return ending


class EndingManager:
    """Управление всеми концовками игры."""

    def __init__(self):
        self.endings = {}
        self.seen_endings = []
        self.current_ending = None

    def add_ending(self, ending):
        self.endings[ending.ending_id] = ending

    def get_ending(self, ending_id):
        return self.endings.get(ending_id)

    def check_unlocks(self, story_flags, route_manager, playthrough_count=1):
        """Разблокирует все endings, условия которых выполнены."""
        newly_unlocked = []
        for ending in self.endings.values():
            if not ending.unlocked and ending.check_unlock(story_flags, route_manager, playthrough_count):
                ending.unlock()
                newly_unlocked.append(ending.ending_id)
        return newly_unlocked

    def set_current(self, ending_id):
        self.current_ending = ending_id
        ending = self.get_ending(ending_id)
        if ending:
            ending.mark_seen()
            if ending_id not in self.seen_endings:
                self.seen_endings.append(ending_id)

    def get_unlocked(self):
        return [e for e in self.endings.values() if e.unlocked]

    def get_by_category(self, category):
        return [e for e in self.endings.values() if e.category == category]

    def as_dict(self):
        return {
            "endings": {eid: e.as_dict() for eid, e in self.endings.items()},
            "seen_endings": self.seen_endings,
            "current_ending": self.current_ending,
        }

    @classmethod
    def from_dict(cls, data):
        em = cls()
        for eid, edata in data.get("endings", {}).items():
            ending = Ending.from_dict(edata)
            em.endings[eid] = ending
        em.seen_endings = data.get("seen_endings", [])
        em.current_ending = data.get("current_ending")
        return em
