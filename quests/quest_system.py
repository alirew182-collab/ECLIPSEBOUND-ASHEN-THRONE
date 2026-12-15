from quests.quest_generator import QuestGenerator
from quests.quest_log import QuestLog


class QuestSystem:
    """Connects game events (kills, talks, travel, levels, bosses) with quest objectives."""

    START_ACTIVE = ("q_intro",)

    def __init__(self, world_manager):
        self.world_manager = world_manager
        self.quest_log = None
        self.generator = QuestGenerator(world_manager)
        self.listeners = []  # callables(message_key, **kwargs)

    def initialize(self):
        self.quest_log = QuestLog()
        for qid, qdata in self.quest_log.all_quests.items():
            if qdata.get("auto_accept"):
                self.quest_log.add_available(qid)
        for qid in self.START_ACTIVE:
            self.quest_log.add_available(qid)
            self.quest_log.accept_quest(qid, None, force=True)

    def _emit(self, key, **kwargs):
        for listener in self.listeners:
            listener(key, **kwargs)

    def give_quest(self, quest_id, player, activate=True):
        quest = self.quest_log.add_available(quest_id)
        if quest is None:
            return False
        # A quest handed over in a conversation starts at once; its level is a recommendation shown in the log,
        # never a hidden "available" state the player has to discover.
        if activate:
            self.quest_log.accept_quest(quest_id, player, force=True)
            self._emit("quest_started", name=quest.title)
        else:
            self._emit("quest_available", name=quest.title)
        return True

    def accept(self, quest_id, player):
        quest = self.quest_log.available_quests.get(quest_id)
        if quest and self.quest_log.accept_quest(quest_id, player):
            self._emit("quest_started", name=quest.title)
            self.notify(player, "level", str(player.stats.level))
            self.check_reach(player)
            return True
        return False

    def check_reach(self, player):
        """Re-evaluate objectives that depend on current state (region, level)."""
        region = self.world_manager.get_current_region() if self.world_manager else None
        if region:
            self.notify(player, "reach", region.id)
        for wm_region in (self.world_manager.world_map.regions.values() if self.world_manager else []):
            if wm_region.visited:
                self.notify(player, "reach", wm_region.id)
        self.notify(player, "level", str(player.stats.level))
        tower = getattr(player, "tower", None)
        if tower is not None:
            self.notify(player, "tower", str(len(tower.completed_floors)))

    def notify(self, player, obj_type, target, amount=1):
        """Advance every active objective matching ``obj_type``/``target``.

        Returns the list of quests completed by this event.
        """
        if self.quest_log is None:
            return []
        completed = []
        for quest in list(self.quest_log.active_quests.values()):
            changed = False
            for obj in quest.objectives:
                if obj.completed or obj.obj_type != obj_type:
                    continue
                if obj_type == "talk" and any(not o.completed for o in quest.objectives if o.obj_type != "talk"):
                    continue  # "report back" objectives count only after the rest is done
                if obj_type in ("level", "tower"):
                    try:
                        if int(target) >= int(obj.target):
                            changed |= obj.update(obj.amount)
                    except ValueError:
                        pass
                elif obj.target == target:
                    changed |= obj.update(amount)
            if changed:
                self._emit("objective_progress", name=quest.title, progress=quest.get_progress_text())
            if quest.is_completed():
                completed.append(quest)
        for quest in completed:
            self._finish(quest, player)
        return completed

    def _finish(self, quest, player):
        if not self.quest_log.complete_quest(quest.quest_id, player):
            return
        effects = quest.on_complete or {}
        for flag in effects.get("flags", []):
            player.story_flags.set_flag(flag)
        for var, delta in effects.get("variables", {}).items():
            player.story_flags.add(var, delta)
        self._emit("quest_complete", name=quest.title, xp=quest.rewards.get("xp", 0), gold=quest.rewards.get("gold", 0))
        for next_id in quest.next:
            self.give_quest(next_id, player, activate=True)

    def get_daily_quest(self, player, region_id):
        qid, qdata = self.generator.generate_daily_quest(player.stats.level, region_id)
        self.quest_log.add_available(qid, qdata)
        return qid

    def get_weekly_challenge(self, player):
        qid, qdata = self.generator.generate_weekly_challenge(player.stats.level)
        self.quest_log.add_available(qid, qdata)
        return qid

    def as_dict(self):
        return self.quest_log.as_dict() if self.quest_log else {}

    @classmethod
    def from_dict(cls, data, world_manager):
        qs = cls(world_manager)
        qs.quest_log = QuestLog.from_dict(data or {})
        if not data:
            qs.initialize()
        return qs
