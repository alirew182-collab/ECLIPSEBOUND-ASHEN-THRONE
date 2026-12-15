

class NPCSchedule:
    def __init__(self, npc_id):
        self.npc_id = npc_id
        self.schedule = {}  # hour -> activity
        self.current_activity = "idle"

    def set_activity(self, hour, activity):
        self.schedule[hour] = activity

    def get_activity(self, hour):
        """The activity that started most recently at or before ``hour`` (wrapping past midnight)."""
        if not self.schedule:
            return "idle"
        started = [h for h in self.schedule if h <= hour]
        return self.schedule[max(started) if started else max(self.schedule)]

    def update(self, hour):
        self.current_activity = self.get_activity(hour)


class Scheduler:
    def __init__(self):
        self.npcs = {}
        self.game_hour = 8  # start at 8 AM
        self.day = 1
        self.time_scale = 1.0  # real-time multiplier

    def add_npc(self, npc_id, schedule):
        self.npcs[npc_id] = NPCSchedule(npc_id)
        for hour, activity in schedule.items():
            self.npcs[npc_id].set_activity(int(hour), activity)

    def update(self, dt):
        """Advance game time: 1 real second = ``time_scale`` game minutes."""
        self.minutes = getattr(self, "minutes", 0.0) + dt * self.time_scale
        while self.minutes >= 60:
            self.minutes -= 60
            self.game_hour += 1
            if self.game_hour >= 24:
                self.game_hour = 0
                self.day += 1
            for schedule in self.npcs.values():
                schedule.update(self.game_hour)

    def daylight(self):
        """0.0 at midnight .. 1.0 at noon (used for the day/night tint)."""
        import math
        hour = self.game_hour + getattr(self, "minutes", 0.0) / 60.0
        return 0.5 - 0.5 * math.cos((hour / 24.0) * math.tau)

    def clock(self):
        """Current game time as (day, hour, minute)."""
        return self.day, self.game_hour, int(getattr(self, "minutes", 0.0))

    def get_npc_activity(self, npc_id, hour=None):
        h = hour if hour is not None else self.game_hour
        if npc_id in self.npcs:
            return self.npcs[npc_id].get_activity(h)
        return "idle"
