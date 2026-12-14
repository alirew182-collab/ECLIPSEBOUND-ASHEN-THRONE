import json
import os
import random
from quests.quest import Quest


class QuestLog:
    def __init__(self, data_path="data/quests.json"):
        self.data_path = data_path
        self.active_quests = {}
        self.completed_quests = {}
        self.available_quests = {}
        self.all_quests = {}
        self._load_quests()

    def _load_quests(self):
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.all_quests = data.get("quests", {})
        except Exception:
            self.all_quests = {}

    def add_available(self, quest_id, quest_data):
        qdata = dict(quest_data)
        qdata["quest_id"] = quest_id
        self.available_quests[quest_id] = Quest.from_dict(qdata)

    def accept_quest(self, quest_id, player):
        if quest_id in self.available_quests:
            if player.stats.level < self.available_quests[quest_id].level_req:
                return False
            quest = self.available_quests.pop(quest_id)
            quest.start()
            self.active_quests[quest_id] = quest
            return True
        return False

    def complete_quest(self, quest_id, player):
        if quest_id in self.active_quests:
            quest = self.active_quests[quest_id]
            if quest.complete():
                self.completed_quests[quest_id] = self.active_quests.pop(quest_id)
                # Apply rewards
                rewards = quest.rewards
                if "xp" in rewards:
                    player.add_xp(rewards["xp"])
                if "gold" in rewards:
                    player.gold += rewards["gold"]
                return True
        return False

    def update_objective(self, quest_id, obj_id, amount=1):
        if quest_id in self.active_quests:
            self.active_quests[quest_id].update_objective(obj_id, amount)

    def get_active(self):
        return list(self.active_quests.values())

    def get_completed(self):
        return list(self.completed_quests.values())

    def as_dict(self):
        return {
            "active": {qid: q.as_dict() for qid, q in self.active_quests.items()},
            "completed": {qid: q.as_dict() for qid, q in self.completed_quests.items()},
            "available": {qid: q.as_dict() for qid, q in self.available_quests.items()}
        }

    @classmethod
    def from_dict(cls, data):
        ql = cls()
        for qid, qdata in data.get("active", {}).items():
            ql.active_quests[qid] = Quest.from_dict(qid, qdata)
        for qid, qdata in data.get("completed", {}).items():
            ql.completed_quests[qid] = Quest.from_dict(qid, qdata)
        for qid, qdata in data.get("available", {}).items():
            ql.available_quests[qid] = Quest.from_dict(qid, qdata)
        return ql
