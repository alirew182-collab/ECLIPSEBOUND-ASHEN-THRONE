import json


class SecretEntry:
    """Одна запись в журнале тайн / архиве воспоминаний."""

    def __init__(self, entry_id, title, category, description, content, discover_condition=None,
                 revealed=False, reveal_text=None):
        self.entry_id = entry_id
        self.title = title
        self.category = category  # lore, character, world, ending, route, artifact, memory
        self.description = description
        self.content = content
        self.discover_condition = discover_condition or {}
        self.revealed = revealed
        self.reveal_text = reveal_text or f"Раскрыто: {title}"

    def reveal(self):
        self.revealed = True

    def as_dict(self):
        return {
            "entry_id": self.entry_id,
            "title": self.title,
            "category": self.category,
            "description": self.description,
            "content": self.content,
            "revealed": self.revealed,
        }

    @classmethod
    def from_dict(cls, data):
        se = cls(
            entry_id=data["entry_id"],
            title=data.get("title", data["entry_id"]),
            category=data.get("category", "lore"),
            description=data.get("description", ""),
            content=data.get("content", ""),
            discover_condition=data.get("discover_condition"),
            revealed=data.get("revealed", False),
        )
        return se


class SecretJournal:
    """Журнал разгаданных и неразгаданных тайн. Игрок может просматривать найденное."""

    def __init__(self):
        self.entries = {}
        self.revealed_order = []

    def add_entry(self, entry):
        self.entries[entry.entry_id] = entry

    def get_entry(self, entry_id):
        return self.entries.get(entry_id)

    def reveal(self, entry_id):
        entry = self.get_entry(entry_id)
        if entry and not entry.revealed:
            entry.reveal()
            self.revealed_order.append(entry_id)
            return True
        return False

    def get_revealed(self):
        return [self.entries[eid] for eid in self.revealed_order if eid in self.entries]

    def get_unrevealed(self):
        return [e for e in self.entries.values() if not e.revealed]

    def get_by_category(self, category):
        return [e for e in self.entries.values() if e.category == category]

    def as_dict(self):
        return {
            "entries": {eid: e.as_dict() for eid, e in self.entries.items()},
            "revealed_order": self.revealed_order,
        }

    @classmethod
    def from_dict(cls, data):
        sj = cls()
        for eid, edata in data.get("entries", {}).items():
            entry = SecretEntry.from_dict(edata)
            sj.entries[eid] = entry
        sj.revealed_order = data.get("revealed_order", [])
        return sj
