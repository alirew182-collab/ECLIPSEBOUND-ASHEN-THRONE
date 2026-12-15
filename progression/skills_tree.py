import json
import logging

from engine.paths import resource_path
from localization.localization_manager import loc_text

logger = logging.getLogger(__name__)


class SkillNode:
    MAX_LEVEL = 5

    def __init__(self, skill_id, data):
        self.skill_id = skill_id
        self.name = data.get("name", skill_id)
        self.skill_class = data.get("class", "")
        self.skill_type = data.get("type", "active")  # active, passive
        self.cooldown = float(data.get("cooldown", 0.0))
        self.cost = int(data.get("cost", 0))
        self.damage_type = data.get("damage_type", "physical")
        self.damage_multiplier = float(data.get("damage_multiplier", 1.0))
        self.aoe = bool(data.get("aoe", False))
        self.range = data.get("range")
        self.status = data.get("status")
        self.crit_bonus = float(data.get("crit_bonus", 0.0))  # added to critical chance
        self.execute_bonus = float(data.get("execute_bonus", 0.0))  # extra damage x target's missing health
        self.stagger = float(data.get("stagger", 0.0))  # seconds a non-boss target is stunned
        self.stats = dict(data.get("stats", {}))
        self.description = data.get("description", "")
        self.tier = data.get("tier", 1)
        self.prereqs = data.get("prereqs", [])
        self.unlocked = False
        self.level = 0
        self.max_level = self.MAX_LEVEL

    @property
    def display_name(self):
        return loc_text(self.name, self.skill_id)

    @property
    def text(self):
        return loc_text(self.description)

    def effective_multiplier(self):
        """Each level beyond the first adds 15% damage."""
        return self.damage_multiplier * (1 + 0.15 * max(0, self.level - 1))

    def effective_cooldown(self):
        return self.cooldown * (1 - 0.05 * max(0, self.level - 1))

    def can_unlock(self, unlocked_skills):
        return all(p in unlocked_skills for p in self.prereqs)

    def as_dict(self):
        return {
            "skill_id": self.skill_id,
            "skill_type": self.skill_type,
            "tier": self.tier,
            "unlocked": self.unlocked,
            "level": self.level,
        }

    @classmethod
    def from_dict(cls, data, skill_data):
        node = cls(data["skill_id"], skill_data)
        node.unlocked = data.get("unlocked", False)
        node.level = data.get("level", 0)
        return node


class SkillTree:
    def __init__(self, player_class, data_path=None):
        self.player_class = player_class
        self.data_path = data_path or resource_path("data", "skills.json")
        self.nodes = {}
        self.tree_data = {}
        self.all_skills = {}
        self._load()

    def _load(self):
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.all_skills = data.get("skills", {})
            self.tree_data = data.get("skill_tree", {})
        except (OSError, ValueError) as exc:
            logger.error("Cannot load skills from %s: %s", self.data_path, exc)
            self.all_skills = {}
            self.tree_data = {}

    def build_for_class(self, player_class):
        self.player_class = player_class
        self.nodes = {}
        self.add_class_skills(player_class)

    def add_class_skills(self, class_name):
        """Add the skill tree of ``class_name`` (used for evolution)."""
        for node_data in self.tree_data.get(class_name, []):
            skill_id = node_data["id"]
            if skill_id in self.nodes:
                continue
            node = SkillNode(skill_id, self.all_skills.get(skill_id, {}))
            node.tier = node_data.get("tier", 1)
            node.prereqs = node_data.get("prereqs", [])
            if node.tier == 1 and not node.prereqs:
                node.unlocked = True
                node.level = 1
            self.nodes[skill_id] = node

    def unlocked_ids(self):
        return [n.skill_id for n in self.nodes.values() if n.unlocked]

    def unlock_skill(self, skill_id, player):
        node = self.nodes.get(skill_id)
        if node and not node.unlocked and node.can_unlock(self.unlocked_ids()) and player.skill_points >= 1:
            player.skill_points -= 1
            node.unlocked = True
            node.level = 1
            return True
        return False

    def upgrade_skill(self, skill_id, player):
        node = self.nodes.get(skill_id)
        if node and node.unlocked and node.level < node.max_level and player.skill_points >= 1:
            player.skill_points -= 1
            node.level += 1
            return True
        return False

    def learn(self, skill_id, player):
        """Unlock a locked skill or upgrade an unlocked one."""
        node = self.nodes.get(skill_id)
        if node is None:
            return False
        if node.unlocked:
            return self.upgrade_skill(skill_id, player)
        return self.unlock_skill(skill_id, player)

    def get_unlocked(self):
        return [n for n in self.nodes.values() if n.unlocked]

    def get_all(self):
        return sorted(self.nodes.values(), key=lambda n: (n.tier, n.skill_type != "active"))

    def as_dict(self):
        return {
            "player_class": self.player_class,
            "nodes": {sid: n.as_dict() for sid, n in self.nodes.items()},
        }

    def from_dict(self, data):
        """Restore progress on top of the current class tree.

        Rebuilding from data first means saves from older versions also get
        skills that were added later.
        """
        self.build_for_class(data.get("player_class", self.player_class))
        for sid, ndata in data.get("nodes", {}).items():
            node = self.nodes.get(sid)
            if node is None:
                if sid not in self.all_skills:
                    continue
                node = SkillNode.from_dict(ndata, self.all_skills[sid])
                self.nodes[sid] = node
            node.unlocked = ndata.get("unlocked", node.unlocked)
            node.level = max(ndata.get("level", 0), 1 if node.unlocked else 0)
