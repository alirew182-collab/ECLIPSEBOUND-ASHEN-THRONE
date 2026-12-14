import json
import os
from characters.stats import Stats
from characters.attributes import Attributes
from progression.class_tree import ClassSystem
from progression.class_evolution import ClassEvolutionSystem, TowerSystem
from items.inventory import Inventory
from items.equipment import Equipment
from progression.skills_tree import SkillTree
from progression.titles import TitlesSystem
from progression.achievements import AchievementsSystem
from progression.awakening import AwakeningSystem
from progression.skill_synergies import SynergySystem
from story.story_flags import StoryFlags
from story.routes import RouteManager
from story.endings import EndingManager
from story.secret_journal import SecretJournal
from story.ngplus import NGPlusSystem
from story.mechanics import (
    MemoryEchoSystem, LegacySystem, FateChangeSystem, HiddenHistorySystem,
    WorldConsequenceSystem, RelationshipSystem, AlternateEventSystem,
    SecretAchievementSystem, CrossPlaythroughDiscoverySystem, CorruptionSystem,
    AncientKnowledgeSystem, CycleStabilitySystem, ForgottenMemoriesSystem,
    MoralDilemmaSystem, FactionInfluenceSystem, HiddenReputationSystem,
    TruthDiscoverySystem, AlternativeRouteSystem, TimelineMemorySystem,
    SecretSceneSystem, MECHANICS_CLASSES
)


class Player:
    def __init__(self, name="Hero", class_name="Warrior", data_path="data"):
        self.name = name
        self.class_name = class_name
        self.data_path = data_path
        self.class_system = ClassSystem(os.path.join(data_path, "classes.json"))
        self.level = 1
        self.xp = 0
        self.skill_points = 0
        self.attribute_points = 0
        self.attributes = Attributes()
        self.stats = None
        self.skills = {}
        self.equipment = Equipment()
        self.inventory = Inventory()
        self.titles = TitlesSystem()
        self.achievements = AchievementsSystem()
        self.awakening = AwakeningSystem()
        self.synergies = SynergySystem()
        self.class_evolution = ClassEvolutionSystem()
        self.tower = TowerSystem()
        self.gold = 100
        self.secondary_class = None
        self.quest_system = None
        # Сюжетные системы
        self.story_flags = StoryFlags()
        self.route_manager = RouteManager()
        self.ending_manager = EndingManager()
        self.secret_journal = SecretJournal()
        self.ngplus = NGPlusSystem()
        # Original story mechanics (20 systems)
        self.memory_echo = MemoryEchoSystem(self)
        self.legacy = LegacySystem(self)
        self.fate_change = FateChangeSystem(self)
        self.hidden_history = HiddenHistorySystem(self)
        self.world_consequence = WorldConsequenceSystem(self)
        self.relationship = RelationshipSystem(self)
        self.alternate_event = AlternateEventSystem(self)
        self.secret_achievement = SecretAchievementSystem(self)
        self.cross_playthrough = CrossPlaythroughDiscoverySystem(self)
        self.corruption = CorruptionSystem(self)
        self.ancient_knowledge = AncientKnowledgeSystem(self)
        self.cycle_stability = CycleStabilitySystem(self)
        self.forgotten_memories = ForgottenMemoriesSystem(self)
        self.moral_dilemma = MoralDilemmaSystem(self)
        self.faction_influence = FactionInfluenceSystem(self)
        self.hidden_reputation = HiddenReputationSystem(self)
        self.truth_discovery = TruthDiscoverySystem(self)
        self.alternative_route = AlternativeRouteSystem(self)
        self.timeline_memory = TimelineMemorySystem(self)
        self.secret_scene = SecretSceneSystem(self)
        self._initialize_class(class_name)
        self.skill_tree = SkillTree(class_name, os.path.join(data_path, "skills.json"))
        self.skill_tree.build_for_class(class_name)

    def _initialize_class(self, class_name):
        cls_data = self.class_system.get_class(class_name)
        if not cls_data:
            cls_data = {"base_attributes": {"STR": 10, "AGI": 10, "VIT": 10, "INT": 10, "WIS": 10, "LUCK": 10}}
        base_attrs = cls_data.get("base_attributes", {})
        self.attributes = Attributes(
            str=base_attrs.get("STR", 10),
            agi=base_attrs.get("AGI", 10),
            vit=base_attrs.get("VIT", 10),
            int=base_attrs.get("INT", 10),
            wis=base_attrs.get("WIS", 10),
            luck=base_attrs.get("LUCK", 10)
        )
        self.stats = Stats(attributes=self.attributes, level=1)
        self.skill_points = 0
        self.attribute_points = 0

    def add_attribute_point(self, attr, amount=1):
        if self.attribute_points >= amount:
            self.attributes.add(attr, amount)
            self.attribute_points -= amount
            self.stats = Stats(attributes=self.attributes, level=self.stats.level)
            self.stats.xp = self.xp
            self.stats.xp_to_next = self.stats._xp_for_level(self.stats.level + 1)
            self.stats.skill_points = self.skill_points
            self.stats.attribute_points = self.attribute_points
            self.stats.hp = self.stats.max_hp()
            self.stats.mp = self.stats.max_mp()
            self.stats.stamina = self.stats.max_stamina()
            return True
        return False

    def add_xp(self, amount):
        leveled = self.stats.add_xp(amount)
        self.xp = self.stats.xp
        self.skill_points = self.stats.skill_points
        self.attribute_points = self.stats.attribute_points
        # Check level-based achievements
        self.achievements.unlock("first_steps", self)
        self.achievements.unlock("seasoned", self)
        self.achievements.unlock("legendary_hero", self)
        # Check awakening
        if self.awakening.can_awaken(self.stats.level) and not self.awakening.is_awakened:
            self.awakening.awaken(self.stats.level)
        return leveled

    def equip_item(self, item):
        from items.item import EQUIP_SLOTS
        slot = None
        for s, types in EQUIP_SLOTS.items():
            if item.item_type in types:
                slot = s
                break
        if slot:
            old = self.equipment.equip(item, slot)
            self.inventory.remove(item.item_id)
            return old
        return None

    def unequip_item(self, slot):
        item = self.equipment.unequip(slot)
        if item:
            self.inventory.add(item)
        return item

    def get_total_stats(self):
        eq_stats = self.equipment.get_total_stats()
        # Add awakening bonus
        aw_bonus = self.awakening.get_awakening_bonus()
        for stat, val in aw_bonus.items():
            eq_stats[stat] = eq_stats.get(stat, 0) + val
        # Add synergy bonuses
        syn_bonus = self.synergies.get_active_bonuses()
        for stat, val in syn_bonus.items():
            eq_stats[stat] = eq_stats.get(stat, 0) + val
        return eq_stats

    def as_dict(self):
        return {
            "name": self.name,
            "class_name": self.class_name,
            "secondary_class": self.secondary_class,
            "level": self.stats.level,
            "xp": self.xp,
            "skill_points": self.skill_points,
            "attribute_points": self.attribute_points,
            "attributes": self.attributes.as_dict(),
            "hp": self.stats.hp,
            "mp": self.stats.mp,
            "stamina": self.stats.stamina,
            "gold": self.gold,
            "equipped": self.equipment.as_dict(),
            "inventory": self.inventory.as_dict(),
            "titles": self.titles.as_dict(),
            "achievements": self.achievements.as_dict(),
            "skills": self.skills,
            "awakening": self.awakening.as_dict(),
            "synergies": self.synergies.as_dict(),
            "skill_tree": self.skill_tree.as_dict(),
            "class_evolution": self.class_evolution.as_dict(),
            "tower": self.tower.as_dict(),
            "story_flags": self.story_flags.as_dict(),
            "route_manager": self.route_manager.as_dict(),
            "ending_manager": self.ending_manager.as_dict(),
            "secret_journal": self.secret_journal.as_dict(),
            "ngplus": self.ngplus.as_dict(),
            "mechanics": {
                "memory_echo": self.memory_echo.as_dict(),
                "legacy": self.legacy.as_dict(),
                "fate_change": self.fate_change.as_dict(),
                "hidden_history": self.hidden_history.as_dict(),
                "world_consequence": self.world_consequence.as_dict(),
                "relationship": self.relationship.as_dict(),
                "alternate_event": self.alternate_event.as_dict(),
                "secret_achievement": self.secret_achievement.as_dict(),
                "cross_playthrough": self.cross_playthrough.as_dict(),
                "corruption": self.corruption.as_dict(),
                "ancient_knowledge": self.ancient_knowledge.as_dict(),
                "cycle_stability": self.cycle_stability.as_dict(),
                "forgotten_memories": self.forgotten_memories.as_dict(),
                "moral_dilemma": self.moral_dilemma.as_dict(),
                "faction_influence": self.faction_influence.as_dict(),
                "hidden_reputation": self.hidden_reputation.as_dict(),
                "truth_discovery": self.truth_discovery.as_dict(),
                "alternative_route": self.alternative_route.as_dict(),
                "timeline_memory": self.timeline_memory.as_dict(),
                "secret_scene": self.secret_scene.as_dict(),
            },
        }

    @classmethod
    def from_dict(cls, data, data_path="data"):
        player = cls(name=data.get("name", "Hero"), class_name=data.get("class_name", "Warrior"), data_path=data_path)
        player.level = data.get("level", 1)
        player.xp = data.get("xp", 0)
        player.skill_points = data.get("skill_points", 0)
        player.attribute_points = data.get("attribute_points", 0)
        player.attributes = Attributes.from_dict(data.get("attributes", {}))
        player.stats = Stats.from_dict(data)
        player.equipment = Equipment.from_dict(data.get("equipped", {}))
        player.inventory = Inventory.from_dict(data.get("inventory", {"capacity": 60, "items": []}))
        player.titles = TitlesSystem.from_dict(data.get("titles", {}))
        player.achievements = AchievementsSystem.from_dict(data.get("achievements", {}))
        player.secondary_class = data.get("secondary_class")
        player.gold = data.get("gold", 100)
        player.skills = data.get("skills", {})
        player.awakening = AwakeningSystem.from_dict(data.get("awakening", {}))
        player.synergies = SynergySystem.from_dict(data.get("synergies", {}))
        player.skill_tree = SkillTree(player.class_name, os.path.join(data_path, "skills.json"))
        player.skill_tree.from_dict(data.get("skill_tree", {}))
        player.class_evolution = ClassEvolutionSystem.from_dict(data.get("class_evolution", {}))
        player.tower = TowerSystem.from_dict(data.get("tower", {}))
        player.story_flags = StoryFlags.from_dict(data.get("story_flags", {}))
        player.route_manager = RouteManager.from_dict(data.get("route_manager", {}))
        player.ending_manager = EndingManager.from_dict(data.get("ending_manager", {}))
        player.secret_journal = SecretJournal.from_dict(data.get("secret_journal", {}))
        player.ngplus = NGPlusSystem.from_dict(data.get("ngplus", {}))
        # Restore mechanics
        mech_data = data.get("mechanics", {})
        player.memory_echo = MemoryEchoSystem.from_dict(mech_data.get("memory_echo", {}), player)
        player.legacy = LegacySystem.from_dict(mech_data.get("legacy", {}), player)
        player.fate_change = FateChangeSystem.from_dict(mech_data.get("fate_change", {}), player)
        player.hidden_history = HiddenHistorySystem.from_dict(mech_data.get("hidden_history", {}), player)
        player.world_consequence = WorldConsequenceSystem.from_dict(mech_data.get("world_consequence", {}), player)
        player.relationship = RelationshipSystem.from_dict(mech_data.get("relationship", {}), player)
        player.alternate_event = AlternateEventSystem.from_dict(mech_data.get("alternate_event", {}), player)
        player.secret_achievement = SecretAchievementSystem.from_dict(mech_data.get("secret_achievement", {}), player)
        player.cross_playthrough = CrossPlaythroughDiscoverySystem.from_dict(mech_data.get("cross_playthrough", {}), player)
        player.corruption = CorruptionSystem.from_dict(mech_data.get("corruption", {}), player)
        player.ancient_knowledge = AncientKnowledgeSystem.from_dict(mech_data.get("ancient_knowledge", {}), player)
        player.cycle_stability = CycleStabilitySystem.from_dict(mech_data.get("cycle_stability", {}), player)
        player.forgotten_memories = ForgottenMemoriesSystem.from_dict(mech_data.get("forgotten_memories", {}), player)
        player.moral_dilemma = MoralDilemmaSystem.from_dict(mech_data.get("moral_dilemma", {}), player)
        player.faction_influence = FactionInfluenceSystem.from_dict(mech_data.get("faction_influence", {}), player)
        player.hidden_reputation = HiddenReputationSystem.from_dict(mech_data.get("hidden_reputation", {}), player)
        player.truth_discovery = TruthDiscoverySystem.from_dict(mech_data.get("truth_discovery", {}), player)
        player.alternative_route = AlternativeRouteSystem.from_dict(mech_data.get("alternative_route", {}), player)
        player.timeline_memory = TimelineMemorySystem.from_dict(mech_data.get("timeline_memory", {}), player)
        player.secret_scene = SecretSceneSystem.from_dict(mech_data.get("secret_scene", {}), player)
        return player
