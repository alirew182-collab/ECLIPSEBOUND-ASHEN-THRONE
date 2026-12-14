import time

from localization.localization_manager import loc_text


class QuestObjective:
    """One objective. ``obj_type`` is kill, talk, reach, boss, level or tower."""

    def __init__(self, obj_id, obj_type, target, amount, description):
        self.obj_id = obj_id
        self.obj_type = obj_type
        self.target = target
        self.amount = max(1, int(amount))
        self.description = description
        self.current = 0
        self.completed = False

    @property
    def text(self):
        return loc_text(self.description, self.target)

    def update(self, amount=1):
        if self.completed:
            return False
        self.current = min(self.amount, self.current + amount)
        if self.current >= self.amount:
            self.completed = True
        return True

    def as_dict(self):
        return {
            "obj_id": self.obj_id,
            "obj_type": self.obj_type,
            "target": self.target,
            "amount": self.amount,
            "current": self.current,
            "completed": self.completed,
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, data):
        obj = cls(
            obj_id=data.get("obj_id", data.get("id", "")),
            obj_type=data.get("obj_type", data.get("type", "kill")),
            target=data.get("target", ""),
            amount=data.get("amount", 1),
            description=data.get("description", ""),
        )
        obj.current = data.get("current", 0)
        obj.completed = data.get("completed", obj.current >= obj.amount)
        return obj


class Quest:
    def __init__(self, quest_id, data):
        self.quest_id = quest_id
        self.name = data.get("name", quest_id)
        self.description = data.get("description", "")
        self.type = data.get("type", "side")
        self.level_req = data.get("level_req", 1)
        self.objectives = [
            QuestObjective(od.get("id", f"o{i}"), od.get("type", "kill"), od.get("target", ""),
                           od.get("amount", 1), od.get("description", ""))
            for i, od in enumerate(data.get("objectives", []))
        ]
        self.rewards = data.get("rewards", {"xp": 50, "gold": 50})
        self.next = list(data.get("next", []))
        self.on_complete = data.get("on_complete", {})
        self.status = "available"
        self.start_time = None
        self.completion_time = None
        self.expires_at = data.get("expires_at")

    @property
    def title(self):
        return loc_text(self.name, self.quest_id)

    @property
    def text(self):
        return loc_text(self.description)

    def start(self):
        self.status = "active"
        self.start_time = time.time()

    def update_objective(self, obj_id, amount=1):
        for obj in self.objectives:
            if obj.obj_id == obj_id:
                obj.update(amount)

    def is_completed(self):
        return self.status == "active" and all(obj.completed for obj in self.objectives)

    def complete(self):
        if self.is_completed():
            self.status = "completed"
            self.completion_time = time.time()
            return True
        return False

    def get_progress_text(self):
        return " | ".join(f"{o.text}: {o.current}/{o.amount}" for o in self.objectives)

    def as_dict(self):
        return {
            "quest_id": self.quest_id,
            "name": self.name,
            "description": self.description,
            "type": self.type,
            "level_req": self.level_req,
            "status": self.status,
            "objectives": [o.as_dict() for o in self.objectives],
            "rewards": self.rewards,
            "next": self.next,
            "on_complete": self.on_complete,
            "start_time": self.start_time,
            "completion_time": self.completion_time,
            "expires_at": self.expires_at,
        }

    @classmethod
    def from_dict(cls, data, quest_data=None):
        """Restore a quest. Accepts ``from_dict(data)`` or the legacy ``from_dict(qid, data)``."""
        if quest_data is not None:
            qid, data = data, dict(quest_data)
        else:
            data = dict(data)
            qid = data.get("quest_id", data.get("id", ""))
        quest = cls(qid, data)
        quest.status = data.get("status", "available")
        quest.start_time = data.get("start_time")
        quest.completion_time = data.get("completion_time")
        quest.objectives = [QuestObjective.from_dict(o) for o in data.get("objectives", [])]
        return quest
