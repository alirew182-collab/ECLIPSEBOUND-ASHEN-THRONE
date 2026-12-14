import time


class QuestObjective:
    def __init__(self, obj_id, obj_type, target, amount, description):
        self.obj_id = obj_id
        self.obj_type = obj_type  # kill, collect, talk, reach
        self.target = target
        self.amount = amount
        self.description = description
        self.current = 0
        self.completed = False

    def update(self, amount=1):
        if self.completed:
            return
        self.current += amount
        if self.current >= self.amount:
            self.current = self.amount
            self.completed = True

    def as_dict(self):
        return {
            "obj_id": self.obj_id,
            "obj_type": self.obj_type,
            "target": self.target,
            "amount": self.amount,
            "current": self.current,
            "completed": self.completed
        }

    @classmethod
    def from_dict(cls, data):
        obj = cls(
            obj_id=data.get("obj_id", data.get("id", "")),
            obj_type=data.get("obj_type", data.get("type", "kill")),
            target=data.get("target", ""),
            amount=data.get("amount", 1),
            description=data.get("description", "")
        )
        obj.current = data.get("current", 0)
        obj.completed = data.get("completed", False)
        return obj


class Quest:
    def __init__(self, quest_id, data):
        self.quest_id = quest_id
        self.name = data.get("name", "Квест")
        self.description = data.get("description", "")
        self.type = data.get("type", "main")
        self.level_req = data.get("level_req", 1)
        self.objectives = []
        for od in data.get("objectives", []):
            self.objectives.append(QuestObjective(
                obj_id=od.get("id", ""),
                obj_type=od.get("type", "kill"),
                target=od.get("target", ""),
                amount=od.get("amount", 1),
                description=od.get("description", "")
            ))
        self.rewards = data.get("rewards", {"xp": 50, "gold": 100})
        self.status = "available"
        self.start_time = None
        self.completion_time = None
        self.expires_at = data.get("expires_at")

    def start(self):
        self.status = "active"
        self.start_time = time.time()

    def update_objective(self, obj_id, amount=1):
        for obj in self.objectives:
            if obj.obj_id == obj_id:
                obj.update(amount)

    def is_completed(self):
        return all(obj.completed for obj in self.objectives) and self.status == "active"

    def complete(self):
        if self.is_completed():
            self.status = "completed"
            self.completion_time = time.time()
            return True
        return False

    def get_progress_text(self):
        parts = []
        for obj in self.objectives:
            parts.append(f"{obj.description}: {obj.current}/{obj.amount}")
        return " | ".join(parts)

    def as_dict(self):
        return {
            "quest_id": self.quest_id,
            "name": self.name,
            "type": self.type,
            "status": self.status,
            "objectives": [o.as_dict() for o in self.objectives],
            "rewards": self.rewards,
            "start_time": self.start_time,
            "completion_time": self.completion_time,
            "expires_at": self.expires_at
        }

    @classmethod
    def from_dict(cls, data, quest_data=None):
        if quest_data is not None:
            data = quest_data
        data["quest_id"] = data.get("quest_id", data.get("id", ""))
        quest = cls(data["quest_id"], data)
        quest.status = data.get("status", "available")
        quest.start_time = data.get("start_time")
        quest.completion_time = data.get("completion_time")
        quest.objectives = [QuestObjective.from_dict(o) for o in data.get("objectives", [])]
        return quest
