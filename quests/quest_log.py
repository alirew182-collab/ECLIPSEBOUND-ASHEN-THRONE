from quests.quest import Quest
from story import content


class QuestLog:
    """Available / active / completed quests of one playthrough."""

    def __init__(self, data_path=None):
        self.data_path = data_path
        self.active_quests = {}
        self.completed_quests = {}
        self.available_quests = {}
        self.all_quests = content.quests()

    def knows(self, quest_id):
        return (quest_id in self.active_quests or quest_id in self.completed_quests
                or quest_id in self.available_quests)

    def add_available(self, quest_id, quest_data=None):
        if self.knows(quest_id):
            return None
        qdata = dict(quest_data or self.all_quests.get(quest_id, {}))
        if not qdata:
            return None
        qdata["quest_id"] = quest_id
        quest = Quest(quest_id, qdata)
        self.available_quests[quest_id] = quest
        return quest

    def accept_quest(self, quest_id, player, force=False):
        quest = self.available_quests.get(quest_id)
        if quest is None:
            return False
        if not force and player.stats.level < quest.level_req:
            return False
        self.available_quests.pop(quest_id)
        quest.start()
        self.active_quests[quest_id] = quest
        return True

    def complete_quest(self, quest_id, player):
        quest = self.active_quests.get(quest_id)
        if quest is None or not quest.complete():
            return False
        self.completed_quests[quest_id] = self.active_quests.pop(quest_id)
        rewards = quest.rewards
        if rewards.get("xp"):
            player.add_xp(rewards["xp"])
        if rewards.get("gold"):
            player.gold += rewards["gold"]
        return True

    def update_objective(self, quest_id, obj_id, amount=1):
        if quest_id in self.active_quests:
            self.active_quests[quest_id].update_objective(obj_id, amount)

    def get_active(self):
        return list(self.active_quests.values())

    def get_available(self):
        return list(self.available_quests.values())

    def get_completed(self):
        return list(self.completed_quests.values())

    def as_dict(self):
        return {
            "active": {qid: q.as_dict() for qid, q in self.active_quests.items()},
            "completed": {qid: q.as_dict() for qid, q in self.completed_quests.items()},
            "available": {qid: q.as_dict() for qid, q in self.available_quests.items()},
        }

    @classmethod
    def from_dict(cls, data):
        ql = cls()
        for bucket, target in (("active", ql.active_quests), ("completed", ql.completed_quests),
                               ("available", ql.available_quests)):
            for qid, qdata in data.get(bucket, {}).items():
                merged = dict(ql.all_quests.get(qid, {}))
                merged.update(qdata)
                merged["quest_id"] = qid
                target[qid] = Quest.from_dict(merged)
        return ql
