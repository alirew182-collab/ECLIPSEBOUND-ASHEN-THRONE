from quests.quest_log import QuestLog
from quests.quest_generator import QuestGenerator


class QuestSystem:
    def __init__(self, world_manager):
        self.world_manager = world_manager
        self.quest_log = None
        self.generator = QuestGenerator(world_manager)
        self._init_main_quests()

    def _init_main_quests(self):
        # Initialize quest log once world manager is ready
        pass

    def initialize(self):
        from quests.quest_log import QuestLog
        self.quest_log = QuestLog()
        # Add some starting available quests
        self._add_starting_quests()

    def _add_starting_quests(self):
        start_quests = {
            "q_intro": {
                "name": "Пробуждение",
                "description": "Поговорите со старейшиной Маркуса о Пеплюс и башне испытаний.",
                "type": "main",
                "level_req": 1,
                "objectives": [
                    {"id": "obj_talk", "type": "talk", "target": "elder_marcus", "amount": 1, "description": "Поговорить со старейшиной Маркусом"}
                ],
                "rewards": {"xp": 100, "gold": 50}
            },
            "q_forest": {
                "name": "Очистка Леса",
                "description": "Убейте 5 гоблинов в Пеппельном Лесу.",
                "type": "side",
                "level_req": 3,
                "objectives": [
                    {"id": "obj_kills", "type": "kill", "target": "гоблинов", "amount": 5, "description": "Убить гоблинов"}
                ],
                "rewards": {"xp": 150, "gold": 100}
            },
            "q_tower_entry": {
                "name": "Вход в Башню",
                "description": "Достигните 10 уровня и поднимитесь на 5 этажей Башни Испытаний.",
                "type": "main",
                "level_req": 5,
                "objectives": [
                    {"id": "obj_level", "type": "reach", "target": "level_10", "amount": 1, "description": "Достичь 10 уровня"},
                ],
                "rewards": {"xp": 300, "gold": 200}
            },
            "q_ruins": {
                "name": "Тонущие Руины",
                "description": "Исследуйте Тонущие Руины и найдите древний артефакт.",
                "type": "main",
                "level_req": 12,
                "objectives": [
                    {"id": "obj_reach", "type": "reach", "target": "sunken_ruins", "amount": 1, "description": "Посетить Тонущие Руины"}
                ],
                "rewards": {"xp": 400, "gold": 300}
            },
            "q_boss_castle": {
                "name": "Тень Чёрного Замка",
                "description": "Подойдите к Чёрному Замку иprepareйтесь к рейду на босса.",
                "type": "main",
                "level_req": 40,
                "objectives": [
                    {"id": "obj_reach", "type": "reach", "target": "black_castle", "amount": 1, "description": "Добраться до Чёрного Замка"}
                ],
                "rewards": {"xp": 1000, "gold": 800}
            },
        }
        for qid, qdata in start_quests.items():
            self.quest_log.add_available(qid, qdata)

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
        qs.quest_log = QuestLog.from_dict(data) if data else QuestLog()
        qs.generator = QuestGenerator(world_manager)
        return qs
