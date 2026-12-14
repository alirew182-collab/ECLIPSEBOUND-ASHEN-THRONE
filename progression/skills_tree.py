import json
import os


class SkillNode:
    def __init__(self, skill_id, data):
        self.skill_id = skill_id
        self.name = data.get("name", "Навык")
        self.skill_class = data.get("class", "")
        self.skill_type = data.get("type", "active")  # active, passive
        self.cooldown = data.get("cooldown", 0.0)
        self.cost = data.get("cost", 0)
        self.damage_type = data.get("damage_type", "physical")
        self.damage_multiplier = data.get("damage_multiplier", 1.0)
        self.description = data.get("description", "")
        self.tier = data.get("tier", 1)
        self.prereqs = data.get("prereqs", [])
        self.unlocked = False
        self.level = 0
        self.max_level = 5

    def can_unlock(self, unlocked_skills):
        return all(p in unlocked_skills for p in self.prereqs)

    def as_dict(self):
        return {
            "skill_id": self.skill_id,
            "name": self.name,
            "skill_type": self.skill_type,
            "tier": self.tier,
            "unlocked": self.unlocked,
            "level": self.level
        }

    @classmethod
    def from_dict(cls, data, skill_data):
        node = cls(data["skill_id"], skill_data)
        node.unlocked = data.get("unlocked", False)
        node.level = data.get("level", 0)
        return node


class SkillTree:
    def __init__(self, player_class, data_path="data/skills.json"):
        self.player_class = player_class
        self.data_path = data_path
        self.nodes = {}
        self.tree_data = {}
        self._load()

    def _load(self):
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.all_skills = data.get("skills", {})
            self.tree_data = data.get("skill_tree", {})
        except Exception:
            self.all_skills = {}
            self.tree_data = {}

    def build_for_class(self, player_class):
        self.player_class = player_class
        self.nodes = {}
        class_tree = self.tree_data.get(player_class, [])
        for node_data in class_tree:
            skill_id = node_data["id"]
            skill_info = self.all_skills.get(skill_id, {})
            node = SkillNode(skill_id, skill_info)
            node.tier = node_data.get("tier", 1)
            node.prereqs = node_data.get("prereqs", [])
            self.nodes[skill_id] = node
        # Always unlock tier 1 skills with no prereqs
        for node in self.nodes.values():
            if node.tier == 1 and not node.prereqs:
                node.unlocked = True

    def unlock_skill(self, skill_id, player):
        if skill_id in self.nodes:
            node = self.nodes[skill_id]
            if not node.unlocked and node.can_unlock([n.skill_id for n in self.nodes.values() if n.unlocked]):
                if player.skill_points >= 1:
                    player.skill_points -= 1
                    node.unlocked = True
                    node.level = 1
                    return True
        return False

    def upgrade_skill(self, skill_id, player):
        if skill_id in self.nodes:
            node = self.nodes[skill_id]
            if node.unlocked and node.level < node.max_level:
                if player.skill_points >= 1:
                    player.skill_points -= 1
                    node.level += 1
                    return True
        return False

    def get_unlocked(self):
        return [n for n in self.nodes.values() if n.unlocked]

    def as_dict(self):
        return {
            "player_class": self.player_class,
            "nodes": {sid: n.as_dict() for sid, n in self.nodes.items()}
        }

    def from_dict(self, data):
        self.player_class = data.get("player_class", "Warrior")
        self.nodes = {}
        for sid, ndata in data.get("nodes", {}).items():
            skill_info = self.all_skills.get(sid, {})
            node = SkillNode.from_dict(ndata, skill_info)
            self.nodes[sid] = node
