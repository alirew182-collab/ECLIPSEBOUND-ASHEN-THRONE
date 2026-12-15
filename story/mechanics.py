import time


class MemoryEchoSystem:
    """Механика 1: Система воспоминаний — фрагменты из предыдущих прохождений."""

    def __init__(self, player):
        self.player = player
        self.echoes = []
        self.active_echo = None

    def add_echo(self, echo_id, title, content, trigger_condition=None):
        echo = {
            "echo_id": echo_id,
            "title": title,
            "content": content,
            "trigger_condition": trigger_condition or {},
            "discovered": False,
            "discovered_at": None,
        }
        self.echoes.append(echo)

    def check_triggers(self, story_flags):
        """Проверяет условия триггеров эха и помечает обнаруженные."""
        for echo in self.echoes:
            if echo["discovered"]:
                continue
            cond = echo["trigger_condition"]
            ok = True
            for var_id, min_val in cond.get("variables", {}).items():
                if story_flags.get(var_id) < min_val:
                    ok = False
                    break
            for flag_id, required in cond.get("flags", {}).items():
                if story_flags.has_flag(flag_id) != required:
                    ok = False
                    break
            if ok:
                echo["discovered"] = True
                echo["discovered_at"] = time.time()
                # Add to secret journal
                self.player.secret_journal.reveal(echo["echo_id"])

    def get_discovered(self):
        return [e for e in self.echoes if e["discovered"]]

    def as_dict(self):
        return {"echoes": self.echoes}

    @classmethod
    def from_dict(cls, data, player):
        mes = cls(player)
        mes.echoes = data.get("echoes", [])
        return mes


class LegacySystem:
    """Механика 2: Система наследия — вещи, которые передаются между циклами."""

    def __init__(self, player):
        self.player = player
        self.legacy_items = []
        self.legacy_knowledge = []
        self.legacy_flags = set()

    def add_legacy_item(self, item_id, name, description):
        self.legacy_items.append({
            "item_id": item_id, "name": name, "description": description
        })

    def add_legacy_knowledge(self, knowledge_id, title, content):
        self.legacy_knowledge.append({
            "knowledge_id": knowledge_id, "title": title, "content": content
        })

    def apply_to_new_cycle(self, player):
        """Применяет наследие к новому циклу."""
        for flag_id in self.legacy_flags:
            player.story_flags.set_flag(flag_id, True)
        # Legacy knowledge gives starting knowledge boost
        for _kn in self.legacy_knowledge:
            player.story_flags.add("knowledge", 5)

    def as_dict(self):
        return {
            "legacy_items": self.legacy_items,
            "legacy_knowledge": self.legacy_knowledge,
            "legacy_flags": list(self.legacy_flags),
        }

    @classmethod
    def from_dict(cls, data, player):
        ls = cls(player)
        ls.legacy_items = data.get("legacy_items", [])
        ls.legacy_knowledge = data.get("legacy_knowledge", [])
        ls.legacy_flags = set(data.get("legacy_flags", []))
        return ls


class FateChangeSystem:
    """Механика 3: Система изменения судьбы — можно изменить судьбу NPC."""

    def __init__(self, player):
        self.player = player
        self.fate_decisions = {}  # npc_id -> fate_decision

    def set_fate(self, npc_id, decision):
        """Устанавливает судьбу NPC."""
        self.fate_decisions[npc_id] = decision
        self.player.story_flags.set_flag(f"fate_{npc_id}", True)

    def get_fate(self, npc_id):
        return self.fate_decisions.get(npc_id)

    def has_fate_decision(self, npc_id):
        return npc_id in self.fate_decisions

    def as_dict(self):
        return {"fate_decisions": self.fate_decisions}

    @classmethod
    def from_dict(cls, data, player):
        fcs = cls(player)
        fcs.fate_decisions = data.get("fate_decisions", {})
        return fcs


class HiddenHistorySystem:
    """Механика 4: Система скрытой истории — фрагменты truths, доступные через исследование."""

    def __init__(self, player):
        self.player = player
        self.history_fragments = {}
        self.discovered_fragments = set()

    def add_fragment(self, fragment_id, title, content, unlock_condition=None):
        self.history_fragments[fragment_id] = {
            "title": title, "content": content,
            "unlock_condition": unlock_condition or {},
        }

    def discover(self, fragment_id, story_flags):
        """Открывает фрагмент если условия выполнены."""
        if fragment_id in self.discovered_fragments:
            return False
        frag = self.history_fragments.get(fragment_id)
        if not frag:
            return False
        cond = frag["unlock_condition"]
        for var_id, min_val in cond.get("variables", {}).items():
            if story_flags.get(var_id) < min_val:
                return False
        for flag_id, required in cond.get("flags", {}).items():
            if story_flags.has_flag(flag_id) != required:
                return False
        self.discovered_fragments.add(fragment_id)
        self.player.secret_journal.reveal(fragment_id)
        return True

    def get_discovered(self):
        return [self.history_fragments[fid] for fid in self.discovered_fragments]

    def as_dict(self):
        return {
            "fragments": self.history_fragments,
            "discovered": list(self.discovered_fragments),
        }

    @classmethod
    def from_dict(cls, data, player):
        hhs = cls(player)
        hhs.history_fragments = data.get("fragments", {})
        hhs.discovered_fragments = set(data.get("discovered", []))
        return hhs


class WorldConsequenceSystem:
    """Механика 5: Система мировых последствий — решения меняют мир."""

    def __init__(self, player):
        self.player = player
        self.world_changes = {}  # region_id -> list of changes

    def add_change(self, region_id, change_id, description, permanent=True):
        if region_id not in self.world_changes:
            self.world_changes[region_id] = []
        self.world_changes[region_id].append({
            "change_id": change_id, "description": description,
            "permanent": permanent,
        })

    def get_changes(self, region_id):
        return self.world_changes.get(region_id, [])

    def as_dict(self):
        return {"world_changes": self.world_changes}

    @classmethod
    def from_dict(cls, data, player):
        wcs = cls(player)
        wcs.world_changes = data.get("world_changes", {})
        return wcs


class RelationshipSystem:
    """Механика 6: Система отношений — персонажиremember solutions."""

    def __init__(self, player):
        self.player = player
        self.relationships = {}  # npc_id -> score

    def get(self, npc_id):
        return self.relationships.get(npc_id, 0)

    def add(self, npc_id, delta):
        current = self.relationships.get(npc_id, 0)
        self.relationships[npc_id] = max(-100, min(100, current + delta))
        return self.relationships[npc_id]

    def as_dict(self):
        return {"relationships": self.relationships}

    @classmethod
    def from_dict(cls, data, player):
        rs = cls(player)
        rs.relationships = data.get("relationships", {})
        return rs


class AlternateEventSystem:
    """Механика 7: Система альтернативных событий — разные версии событий."""

    def __init__(self, player):
        self.player = player
        self.alternate_events = {}  # event_id -> list of variants

    def add_variant(self, event_id, variant_id, condition, description):
        if event_id not in self.alternate_events:
            self.alternate_events[event_id] = []
        self.alternate_events[event_id].append({
            "variant_id": variant_id, "condition": condition,
            "description": description,
        })

    def get_active_variant(self, event_id, story_flags):
        variants = self.alternate_events.get(event_id, [])
        for variant in variants:
            cond = variant["condition"]
            ok = True
            for var_id, min_val in cond.get("variables", {}).items():
                if story_flags.get(var_id) < min_val:
                    ok = False
                    break
            if ok:
                return variant
        return variants[0] if variants else None

    def as_dict(self):
        return {"alternate_events": self.alternate_events}

    @classmethod
    def from_dict(cls, data, player):
        aes = cls(player)
        aes.alternate_events = data.get("alternate_events", {})
        return aes


class SecretAchievementSystem:
    """Механика 8: Система секретных достижений."""

    def __init__(self, player):
        self.player = player
        self.secret_achievements = {}
        self.unlocked_secret = set()

    def add_achievement(self, ach_id, name, description, condition):
        self.secret_achievements[ach_id] = {
            "name": name, "description": description, "condition": condition,
        }

    def check(self, story_flags):
        newly = []
        for ach_id, ach in self.secret_achievements.items():
            if ach_id in self.unlocked_secret:
                continue
            cond = ach["condition"]
            ok = True
            for var_id, min_val in cond.get("variables", {}).items():
                if story_flags.get(var_id) < min_val:
                    ok = False
                    break
            for flag_id, required in cond.get("flags", {}).items():
                if story_flags.has_flag(flag_id) != required:
                    ok = False
                    break
            if ok:
                self.unlocked_secret.add(ach_id)
                newly.append(ach_id)
        return newly

    def as_dict(self):
        return {
            "achievements": self.secret_achievements,
            "unlocked": list(self.unlocked_secret),
        }

    @classmethod
    def from_dict(cls, data, player):
        sas = cls(player)
        sas.secret_achievements = data.get("achievements", {})
        sas.unlocked_secret = set(data.get("unlocked", []))
        return sas


class CrossPlaythroughDiscoverySystem:
    """Механика 9: Система межпрохожденческих открытий."""

    def __init__(self, player):
        self.player = player
        self.discoveries = {}  # discovery_id -> data

    def add_discovery(self, discovery_id, title, content, source_playthrough):
        self.discoveries[discovery_id] = {
            "title": title, "content": content,
            "source_playthrough": source_playthrough,
        }

    def as_dict(self):
        return {"discoveries": self.discoveries}

    @classmethod
    def from_dict(cls, data, player):
        cps = cls(player)
        cps.discoveries = data.get("discoveries", {})
        return cps


# ===== Additional mechanics 10-20 =====

class CorruptionSystem:
    """Механика 10: Система порчи мира — растёт с использованием тёмной магии."""

    def __init__(self, player):
        self.player = player
        self.corruption_level = 0

    def add(self, amount):
        self.corruption_level = min(100, self.corruption_level + amount)
        self.player.story_flags.set("world_corruption", self.corruption_level)
        return self.corruption_level

    def reduce(self, amount):
        self.corruption_level = max(0, self.corruption_level - amount)
        self.player.story_flags.set("world_corruption", self.corruption_level)
        return self.corruption_level

    def as_dict(self):
        return {"corruption_level": self.corruption_level}

    @classmethod
    def from_dict(cls, data, player):
        cs = cls(player)
        cs.corruption_level = data.get("corruption_level", 0)
        player.story_flags.set("world_corruption", cs.corruption_level)
        return cs


class AncientKnowledgeSystem:
    """Механика 11: Система древних знаний."""

    def __init__(self, player):
        self.player = player
        self.knowledge_fragments = set()

    def add_fragment(self, fragment_id):
        self.knowledge_fragments.add(fragment_id)
        self.player.story_flags.add("ancient_truth", 5)

    def count(self):
        return len(self.knowledge_fragments)

    def as_dict(self):
        return {"knowledge_fragments": list(self.knowledge_fragments)}

    @classmethod
    def from_dict(cls, data, player):
        aks = cls(player)
        aks.knowledge_fragments = set(data.get("knowledge_fragments", []))
        player.story_flags.set("ancient_truth", min(100, aks.count() * 5))
        return aks


class CycleStabilitySystem:
    """Механика 12: Система стабильности цикла (для NG+)."""

    def __init__(self, player):
        self.player = player
        self.stability = 100

    def destabilize(self, amount):
        self.stability = max(0, self.stability - amount)
        self.player.story_flags.set("timeline_stability", self.stability)

    def stabilize(self, amount):
        self.stability = min(100, self.stability + amount)
        self.player.story_flags.set("timeline_stability", self.stability)

    def as_dict(self):
        return {"stability": self.stability}

    @classmethod
    def from_dict(cls, data, player):
        css = cls(player)
        css.stability = data.get("stability", 100)
        player.story_flags.set("timeline_stability", css.stability)
        return css


class ForgottenMemoriesSystem:
    """Механика 13: Система забытых воспоминаний."""

    def __init__(self, player):
        self.player = player
        self.memories_recovered = 0

    def recover(self, count=1):
        self.memories_recovered = min(100, self.memories_recovered + count)
        self.player.story_flags.set("forgotten_memories", self.memories_recovered)
        return self.memories_recovered

    def as_dict(self):
        return {"memories_recovered": self.memories_recovered}

    @classmethod
    def from_dict(cls, data, player):
        fms = cls(player)
        fms.memories_recovered = data.get("memories_recovered", 0)
        player.story_flags.set("forgotten_memories", fms.memories_recovered)
        return fms


class MoralDilemmaSystem:
    """Механика 14: Система моральных дилемм."""

    def __init__(self, player):
        self.player = player
        self.dilemmas_resolved = {}

    def resolve(self, dilemma_id, choice):
        """choice: 'good', 'evil', 'neutral'"""
        self.dilemmas_resolved[dilemma_id] = choice
        if choice == "good":
            self.player.story_flags.add("moral_alignment", 10)
        elif choice == "evil":
            self.player.story_flags.add("moral_alignment", -10)
            self.player.story_flags.add("betrayal", 5)
        else:
            self.player.story_flags.add("moral_alignment", 0)

    def as_dict(self):
        return {"dilemmas_resolved": self.dilemmas_resolved}

    @classmethod
    def from_dict(cls, data, player):
        mds = cls(player)
        mds.dilemmas_resolved = data.get("dilemmas_resolved", {})
        return mds


class FactionInfluenceSystem:
    """Механика 15: Система влияния на фракции."""

    def __init__(self, player):
        self.player = player
        self.faction_rep = {}  # faction_id -> score

    def get(self, faction_id):
        return self.faction_rep.get(faction_id, 0)

    def add(self, faction_id, delta):
        current = self.faction_rep.get(faction_id, 0)
        self.faction_rep[faction_id] = max(-100, min(100, current + delta))
        self.player.story_flags.add("faction_influence", abs(delta) // 2)
        return self.faction_rep[faction_id]

    def as_dict(self):
        return {"faction_rep": self.faction_rep}

    @classmethod
    def from_dict(cls, data, player):
        fis = cls(player)
        fis.faction_rep = data.get("faction_rep", {})
        return fis


class HiddenReputationSystem:
    """Механика 16: Система скрытой репутации у теневых организаций."""

    def __init__(self, player):
        self.player = player
        self.hidden_rep = 0

    def add(self, amount):
        self.hidden_rep = min(100, self.hidden_rep + amount)
        self.player.story_flags.set("hidden_reputation", self.hidden_rep)
        return self.hidden_rep

    def as_dict(self):
        return {"hidden_rep": self.hidden_rep}

    @classmethod
    def from_dict(cls, data, player):
        hrs = cls(player)
        hrs.hidden_rep = data.get("hidden_rep", 0)
        player.story_flags.set("hidden_reputation", hrs.hidden_rep)
        return hrs


class TruthDiscoverySystem:
    """Механика 17: Система открытия истин — отслеживает прогресс к True Ending."""

    def __init__(self, player):
        self.player = player
        self.truths_discovered = set()

    def discover(self, truth_id):
        self.truths_discovered.add(truth_id)
        self.player.story_flags.add("knowledge", 10)
        self.player.story_flags.add("ancient_truth", 5)

    def count(self):
        return len(self.truths_discovered)

    def as_dict(self):
        return {"truths_discovered": list(self.truths_discovered)}

    @classmethod
    def from_dict(cls, data, player):
        tds = cls(player)
        tds.truths_discovered = set(data.get("truths_discovered", []))
        player.story_flags.set("knowledge", min(100, tds.count() * 10))
        player.story_flags.set("ancient_truth", min(100, tds.count() * 5))
        return tds


class AlternativeRouteSystem:
    """Механика 18: Система альтернативных маршрутов."""

    def __init__(self, player):
        self.player = player
        self.routes_taken = set()

    def mark_route(self, route_id):
        self.routes_taken.add(route_id)
        self.player.route_manager.set_route_flag(f"route_{route_id}", True)

    def as_dict(self):
        return {"routes_taken": list(self.routes_taken)}

    @classmethod
    def from_dict(cls, data, player):
        ars = cls(player)
        ars.routes_taken = set(data.get("routes_taken", []))
        for rid in ars.routes_taken:
            player.route_manager.set_route_flag(f"route_{rid}", True)
        return ars


class TimelineMemorySystem:
    """Механика 19: Система памяти временных линий."""

    def __init__(self, player):
        self.player = player
        self.timeline_memories = []

    def add_memory(self, cycle, description):
        self.timeline_memories.append({
            "cycle": cycle, "description": description,
        })

    def as_dict(self):
        return {"timeline_memories": self.timeline_memories}

    @classmethod
    def from_dict(cls, data, player):
        tms = cls(player)
        tms.timeline_memories = data.get("timeline_memories", [])
        return tms


class SecretSceneSystem:
    """Механика 20: Система секретных сцен."""

    def __init__(self, player):
        self.player = player
        self.secret_scenes_unlocked = set()

    def unlock(self, scene_id):
        self.secret_scenes_unlocked.add(scene_id)

    def is_unlocked(self, scene_id):
        return scene_id in self.secret_scenes_unlocked

    def as_dict(self):
        return {"secret_scenes_unlocked": list(self.secret_scenes_unlocked)}

    @classmethod
    def from_dict(cls, data, player):
        sss = cls(player)
        sss.secret_scenes_unlocked = set(data.get("secret_scenes_unlocked", []))
        return sss


# Registry of all mechanics
MECHANICS_CLASSES = {
    "memory_echo": MemoryEchoSystem,
    "legacy": LegacySystem,
    "fate_change": FateChangeSystem,
    "hidden_history": HiddenHistorySystem,
    "world_consequence": WorldConsequenceSystem,
    "relationship": RelationshipSystem,
    "alternate_event": AlternateEventSystem,
    "secret_achievement": SecretAchievementSystem,
    "cross_playthrough": CrossPlaythroughDiscoverySystem,
    "corruption": CorruptionSystem,
    "ancient_knowledge": AncientKnowledgeSystem,
    "cycle_stability": CycleStabilitySystem,
    "forgotten_memories": ForgottenMemoriesSystem,
    "moral_dilemma": MoralDilemmaSystem,
    "faction_influence": FactionInfluenceSystem,
    "hidden_reputation": HiddenReputationSystem,
    "truth_discovery": TruthDiscoverySystem,
    "alternative_route": AlternativeRouteSystem,
    "timeline_memory": TimelineMemorySystem,
    "secret_scene": SecretSceneSystem,
}
