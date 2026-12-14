import time


class NPCSchedule:
    def __init__(self, npc_id):
        self.npc_id = npc_id
        self.schedule = {}  # hour -> activity
        self.current_activity = "idle"

    def set_activity(self, hour, activity):
        self.schedule[hour] = activity

    def get_activity(self, hour):
        return self.schedule.get(hour, "idle")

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
        # Advance game time: 1 real second = time_scale game minutes
        pass

    def get_npc_activity(self, npc_id, hour=None):
        h = hour if hour is not None else self.game_hour
        if npc_id in self.npcs:
            return self.npcs[npc_id].get_activity(h)
        return "idle"
