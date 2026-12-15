import os

from characters.stats import Stats
from engine.paths import resource_path
from engine import avatar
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
    SecretSceneSystem
)


CASTER_CLASSES = {"Mage", "Necromancer", "Summoner", "Arcane Sovereign"}
RANGED_CLASSES = {"Ranger", "Shadow Hunter"} | CASTER_CLASSES
EVOLVED_FROM = {"Berserker": "Warrior", "Paladin": "Knight", "Spellblade": "Warrior",
                "Shadow Hunter": "Assassin", "Arcane Sovereign": "Mage"}


class Player:
    MAX_HOTBAR = 4

    def __init__(self, name="Hero", class_name="Warrior", data_path=None):
        data_path = data_path or resource_path("data")
        self.name = name
        self.class_name = class_name
        self.base_class = class_name
        self.appearance = avatar.default_for(name, class_name)  # body, skin, hair... (engine.avatar)
        self.data_path = data_path
        self.class_system = ClassSystem(os.path.join(data_path, "classes.json"))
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
        self.potions = 3
        self.hotbar = []
        self.kills = 0
        self.kills_by_type = {}
        self.deaths = 0
        self.bosses_defeated = []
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
        self.auto_fill_hotbar()

    # ------------------------------------------------------------ properties
    @property
    def level(self):
        return self.stats.level if self.stats else 1

    @level.setter
    def level(self, value):
        if self.stats:
            self.stats.level = value

    @property
    def xp(self):
        return self.stats.xp if self.stats else 0

    @xp.setter
    def xp(self, value):
        if self.stats:
            self.stats.xp = value

    @property
    def skill_points(self):
        return self.stats.skill_points if self.stats else 0

    @skill_points.setter
    def skill_points(self, value):
        if self.stats:
            self.stats.skill_points = value

    @property
    def attribute_points(self):
        return self.stats.attribute_points if self.stats else 0

    @attribute_points.setter
    def attribute_points(self, value):
        if self.stats:
            self.stats.attribute_points = value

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
        self.stats = Stats(attributes=self.attributes, level=1, bonus=self.bonus)

    # ----------------------------------------------------------- bonuses
    def bonus(self, stat):
        """Sum of a flat stat bonus from equipment, passives, class, title, awakening."""
        total = self.equipment.get_total_stats().get(stat, 0) if self.equipment else 0
        tree = getattr(self, "skill_tree", None)
        if tree:
            for node in tree.get_unlocked():
                if node.skill_type == "passive":
                    total += node.stats.get(stat, 0) * max(1, node.level)
        evo = getattr(self, "class_evolution", None)
        if evo:
            total += evo.total_bonus(stat)
        titles = getattr(self, "titles", None)
        if titles and titles.equipped_title:
            total += titles.get_title_bonus(titles.equipped_title).get(stat, 0)
        aw = getattr(self, "awakening", None)
        if aw:
            total += aw.get_awakening_bonus().get(stat, 0)
        syn = getattr(self, "synergies", None)
        if syn:
            total += syn.get_active_bonuses().get(stat, 0)
        return total

    def attr(self, name):
        return self.stats.attr(name)

    def is_ranged(self):
        return self.class_name in RANGED_CLASSES

    def is_caster(self):
        return self.class_name in CASTER_CLASSES

    def attack_power(self):
        main = self.attr("INT") if self.is_caster() else (self.attr("AGI") if self.is_ranged() else self.attr("STR"))
        power = 6 + main * 1.8 + self.bonus("ATTACK") + self.stats.level * 1.5
        return power * (1 + self.bonus("ALL_DMG") / 100.0)

    def defense(self):
        return self.bonus("DEFENSE") * 0.6 + self.attr("VIT") * 0.3

    def crit_chance(self):
        return min(0.6, 0.05 + self.attr("LUCK") * 0.004 + self.bonus("CRIT") / 100.0)

    def evade_chance(self):
        return min(0.3, 0.03 + self.attr("AGI") * 0.002)

    def attack_cooldown(self):
        return max(0.25, 0.6 - self.attr("AGI") * 0.004)

    def resistance(self, damage_type):
        if damage_type == "physical":
            return self.defense()
        return self.attr("WIS") * 0.3 + self.bonus("RESIST_ALL") + self.defense() * 0.4

    def move_speed(self):
        return 210 + min(80, self.attr("AGI") * 1.2)

    def mp_regen(self):
        return 1.5 + self.attr("WIS") * 0.12

    # ----------------------------------------------------------- progression
    def add_attribute_point(self, attr, amount=1):
        if self.attribute_points >= amount and attr.upper() in ("STR", "AGI", "VIT", "INT", "WIS", "LUCK"):
            hp_missing = self.stats.max_hp() - self.stats.hp
            self.attributes.add(attr, amount)
            self.attribute_points -= amount
            self.stats.hp = max(1, self.stats.max_hp() - hp_missing)
            self.stats.clamp()
            return True
        return False

    def add_xp(self, amount):
        leveled = self.stats.add_xp(amount)
        self.check_progression()
        return leveled

    def check_progression(self):
        """Unlock achievements, titles, awakenings, hidden classes and synergies.

        Returns a list of ``(kind, display_name)`` notifications for the UI.
        """
        notes = []
        stats = self.game_stats()
        for aid in self.achievements.check_all(self, stats):
            notes.append(("achievement", self.achievements.achievements[aid].display_name))
        for title in self.titles.title_definitions:
            if self.titles.unlock(title, self):
                notes.append(("title", self.titles.display_name(title)))
                if not self.titles.equipped_title:
                    self.titles.equip(title)
        while self.awakening.can_awaken(self.stats.level):
            self.awakening.awaken(self.stats.level)
            notes.append(("awakening", self.awakening.current_name()))
        for cls_id in self.class_evolution.try_unlock_hidden(self):
            notes.append(("hidden_class", self.class_evolution.hidden_name(cls_id)))
            stats["hidden_class"] = True
            for aid in self.achievements.check_all(self, stats):
                notes.append(("achievement", self.achievements.achievements[aid].display_name))
        for syn in self.synergies.check_all([n.skill_id for n in self.skill_tree.get_unlocked()]):
            notes.append(("synergy", syn.display_name))
        return notes

    def game_stats(self):
        return {
            "kills": self.kills,
            "boss_kills": len(self.bosses_defeated),
            "tower_floors": len(self.tower.completed_floors),
            "hidden_class": bool(self.class_evolution.hidden_class_unlocked),
            "endings_seen": len(set(self.ending_manager.seen_endings) | {r.get("ending_id") for r in self.ngplus.completed_playthroughs}),
            "playthroughs": self.ngplus.playthrough_count,
        }

    def evolve(self, target_class):
        ok, msg = self.class_evolution.evolve(target_class, self)
        if ok:
            self.skill_tree.add_class_skills(target_class)
        return ok, msg

    # ----------------------------------------------------------- skills
    def active_skills(self):
        return [n for n in self.skill_tree.get_unlocked() if n.skill_type == "active"]

    def auto_fill_hotbar(self):
        known = [n.skill_id for n in self.active_skills()]
        self.hotbar = [sid for sid in self.hotbar if sid in known]
        for sid in known:
            if len(self.hotbar) >= self.MAX_HOTBAR:
                break
            if sid not in self.hotbar:
                self.hotbar.append(sid)

    def hotbar_skill(self, slot):
        if 0 <= slot < len(self.hotbar):
            return self.skill_tree.nodes.get(self.hotbar[slot])
        return None

    # ----------------------------------------------------------- items
    def can_equip(self, item):
        from items.item import EQUIP_SLOTS
        return any(item.item_type in types for types in EQUIP_SLOTS.values()) and self.stats.level >= item.required_level()

    def equip_item(self, item):
        from items.item import EQUIP_SLOTS
        slot = None
        for s, types in EQUIP_SLOTS.items():
            if item.item_type in types:
                slot = s
                break
        if slot:
            hp_ratio = self.stats.hp / max(1, self.stats.max_hp())
            self.inventory.remove(item.item_id)
            old = self.equipment.equip(item, slot)
            if old:
                self.inventory.add(old)
            self.stats.hp = max(1, int(self.stats.max_hp() * hp_ratio))
            self.stats.clamp()
            return old
        return None

    def unequip_item(self, slot):
        if len(self.inventory) >= self.inventory.capacity:
            return None
        item = self.equipment.unequip(slot)
        if item:
            self.inventory.add(item)
            self.stats.clamp()
        return item

    def use_potion(self):
        if self.potions <= 0 or self.stats.hp >= self.stats.max_hp():
            return 0
        self.potions -= 1
        amount = int(self.stats.max_hp() * 0.45)
        before = self.stats.hp
        self.stats.heal(amount)
        return self.stats.hp - before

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
            "appearance": dict(self.appearance),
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
            "potions": self.potions,
            "hotbar": self.hotbar,
            "kills": self.kills,
            "kills_by_type": self.kills_by_type,
            "deaths": self.deaths,
            "bosses_defeated": self.bosses_defeated,
            "base_class": self.base_class,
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
    def from_dict(cls, data, data_path=None):
        base_class = data.get("base_class") or EVOLVED_FROM.get(data.get("class_name"), data.get("class_name", "Warrior"))
        player = cls(name=data.get("name", "Hero"), class_name=base_class, data_path=data_path)
        player.class_name = data.get("class_name", base_class)
        if isinstance(data.get("appearance"), dict):  # saves before 1.1 have none: keep the stable default
            player.appearance = avatar.normalize(data["appearance"])
        player.attributes = Attributes.from_dict(data.get("attributes", {}))
        player.equipment = Equipment.from_dict(data.get("equipped", {}))
        player.inventory = Inventory.from_dict(data.get("inventory", {"capacity": 60, "items": []}))
        # skill tree must exist before stats so passive bonuses are counted
        player.skill_tree.from_dict(data.get("skill_tree", {}))
        player.class_evolution = ClassEvolutionSystem.from_dict(data.get("class_evolution", {}))
        if player.class_evolution.evolved_class:
            player.skill_tree.add_class_skills(player.class_evolution.evolved_class)
        player.awakening = AwakeningSystem.from_dict(data.get("awakening", {}))
        player.stats = Stats.from_dict(data, attributes=player.attributes, bonus=player.bonus)
        player.potions = data.get("potions", 3)
        player.hotbar = list(data.get("hotbar", []))
        player.kills = data.get("kills", 0)
        player.kills_by_type = dict(data.get("kills_by_type", {}))
        player.deaths = data.get("deaths", 0)
        player.bosses_defeated = list(data.get("bosses_defeated", []))
        player.auto_fill_hotbar()
        player.titles = TitlesSystem.from_dict(data.get("titles", {}))
        player.achievements = AchievementsSystem.from_dict(data.get("achievements", {}))
        player.secondary_class = data.get("secondary_class")
        player.gold = data.get("gold", 100)
        player.skills = data.get("skills", {})
        player.synergies = SynergySystem.from_dict(data.get("synergies", {}))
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
