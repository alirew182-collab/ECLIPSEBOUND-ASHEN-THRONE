

class HiddenVariable:
    """Одна скрытая сюжетная переменная с диапазоном и описанием."""

    def __init__(self, var_id, name, description, min_value=0, max_value=100, default=0, hidden=True):
        self.var_id = var_id
        self.name = name
        self.description = description
        self.min_value = min_value
        self.max_value = max_value
        self.hidden = hidden
        self.value = default

    def set(self, value):
        self.value = max(self.min_value, min(self.max_value, value))

    def add(self, delta):
        self.value = max(self.min_value, min(self.max_value, self.value + delta))
        return self.value

    def get(self):
        return self.value

    def as_dict(self):
        return {
            "var_id": self.var_id,
            "name": self.name,
            "description": self.description,
            "min_value": self.min_value,
            "max_value": self.max_value,
            "hidden": self.hidden,
            "value": self.value,
        }

    @classmethod
    def from_dict(cls, data):
        hv = cls(
            var_id=data["var_id"],
            name=data.get("name", data["var_id"]),
            description=data.get("description", ""),
            min_value=data.get("min_value", 0),
            max_value=data.get("max_value", 100),
            default=data.get("value", 0),
            hidden=data.get("hidden", True),
        )
        hv.value = data.get("value", 0)
        return hv


class StoryFlags:
    """Система скрытых сюжетных показателей и флагов.

    Важные переменные:
    - trust: доверие ключевых персонажей к герою
    - betrayal: уровень предательств героем
    - knowledge: объём раскрытых истин о мире
    - world_corruption: степень порчи мира древним злом
    - ancient_true: знание истинной истории цивилизаций
    - faction_influence: влияние на фракции
    - character_fate: судьбы важных персонажей (биты)
    - hidden_reputation: скрытая репутация у тайных организаций
    - moral_alignment: моральный компас (-100 зло .. +100 добро)
    - timeline_stability: стабильность временных линий (для NG+)
    - forgotten_memories: количество восстановленных воспоминаний
    """

    DEFINITIONS = {
        "trust": {"name": "Доверие", "description": "Насколько ключевые персонажи доверяют герою", "min": 0, "max": 100, "default": 50, "hidden": True},
        "betrayal": {"name": "Предательство", "description": "Частота и тяжесть предательств со стороны героя", "min": 0, "max": 100, "default": 0, "hidden": True},
        "knowledge": {"name": "Знание истин", "description": "Объём раскрытых тайн мира", "min": 0, "max": 100, "default": 0, "hidden": True},
        "world_corruption": {"name": "Порча мира", "description": "Степень заражения мира древним злом", "min": 0, "max": 100, "default": 0, "hidden": True},
        "ancient_truth": {"name": "Древняя истина", "description": "Понимание истинной истории цивилизаций", "min": 0, "max": 100, "default": 0, "hidden": True},
        "faction_influence": {"name": "Влияние на фракции", "description": "Авторитет героя у тайных организаций", "min": 0, "max": 100, "default": 0, "hidden": True},
        "character_fate": {"name": "Судьбы персонажей", "description": "Битовая маска судеб важных NPC", "min": 0, "max": 1000000, "default": 0, "hidden": True},
        "hidden_reputation": {"name": "Скрытая репутация", "description": "Репутация у теневых организаций", "min": 0, "max": 100, "default": 0, "hidden": True},
        "moral_alignment": {"name": "Моральный компас", "description": "От -100 (зло) до +100 (добро)", "min": -100, "max": 100, "default": 0, "hidden": True},
        "timeline_stability": {"name": "Стабильность линии", "description": "Стабильность текущей временной линии (NG+)", "min": 0, "max": 100, "default": 100, "hidden": True},
        "forgotten_memories": {"name": "Воспоминания", "description": "Количество восстановленных фрагментов прошлого", "min": 0, "max": 100, "default": 0, "hidden": True},
    }

    def __init__(self):
        self.variables = {}
        for var_id, definition in self.DEFINITIONS.items():
            self.variables[var_id] = HiddenVariable(
                var_id=var_id,
                name=definition["name"],
                description=definition["description"],
                min_value=definition["min"],
                max_value=definition["max"],
                default=definition["default"],
                hidden=definition["hidden"],
            )
        # Бинарные флаги событий и решений
        self.flags = set()
        self.route_flags = set()  # флаги, determining route availability
        self.ending_flags = set()  # флаги, открывающие конкретные концовки

    def _ensure(self, var_id):
        """Create a custom variable (e.g. per-character trust) on first use."""
        v = self.variables.get(var_id)
        if v is None:
            default = 50 if var_id.endswith("_trust") else 0
            v = HiddenVariable(var_id, var_id, "", 0, 100, default, True)
            self.variables[var_id] = v
        return v

    def get(self, var_id):
        v = self.variables.get(var_id)
        if v is None:
            return 50 if var_id.endswith("_trust") else 0
        return v.get()

    def set(self, var_id, value):
        self._ensure(var_id).set(value)

    def add(self, var_id, delta):
        return self._ensure(var_id).add(delta)

    def has_flag(self, flag_id):
        return flag_id in self.flags

    def set_flag(self, flag_id, value=True):
        if value:
            self.flags.add(flag_id)
        else:
            self.flags.discard(flag_id)

    def has_route_flag(self, flag_id):
        return flag_id in self.route_flags

    def set_route_flag(self, flag_id, value=True):
        if value:
            self.route_flags.add(flag_id)
        else:
            self.route_flags.discard(flag_id)

    def has_ending_flag(self, flag_id):
        return flag_id in self.ending_flags

    def set_ending_flag(self, flag_id, value=True):
        if value:
            self.ending_flags.add(flag_id)
        else:
            self.ending_flags.discard(flag_id)

    def as_dict(self):
        return {
            "variables": {vid: v.as_dict() for vid, v in self.variables.items()},
            "flags": list(self.flags),
            "route_flags": list(self.route_flags),
            "ending_flags": list(self.ending_flags),
        }

    @classmethod
    def from_dict(cls, data):
        sf = cls()
        for vid, vdata in data.get("variables", {}).items():
            sf.variables[vid] = HiddenVariable.from_dict(vdata)
        sf.flags = set(data.get("flags", []))
        sf.route_flags = set(data.get("route_flags", []))
        sf.ending_flags = set(data.get("ending_flags", []))
        return sf

    def get_summary_for_debug(self):
        """Возвращает читаемую сводку (только для отладки/разработчика)."""
        lines = []
        for _vid, v in self.variables.items():
            marker = "[HIDDEN]" if v.hidden else "[VISIBLE]"
            lines.append(f"{marker} {v.name}: {v.get()}/{v.max_value}")
        return "\n".join(lines)
