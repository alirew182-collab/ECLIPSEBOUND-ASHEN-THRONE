import random


class QuestGenerator:
    def __init__(self, world_manager):
        self.world_manager = world_manager
        self.quest_templates = {
            "slay_monster": {
                "name": "Охота на {target}",
                "desc": "Убейте {amount} {target} в регионе {region}",
                "type": "side",
                "obj_type": "kill",
                "reward_xp": 100,
                "reward_gold": 50
            },
            "deliver_item": {
                "name": "Доставка {item}",
                "desc": "Принесите {item} в {region}",
                "type": "side",
                "obj_type": "collect",
                "reward_xp": 75,
                "reward_gold": 75
            },
            "explore_region": {
                "name": "Исследование {region}",
                "desc": "Посетите регион {region}",
                "type": "side",
                "obj_type": "reach",
                "reward_xp": 150,
                "reward_gold": 100
            }
        }

    def generate_daily_quest(self, player_level, region_id):
        template = random.choice(list(self.quest_templates.values()))
        region = self.world_manager.world_map.get_region(region_id)
        region_name = region.name if region else "Неизвестный регион"
        target = random.choice(["гоблинов", "скелетов", "волков", "бандитов"])
        item = random.choice(["лечебное зелье", "редкий кристалл", "древний свиток"])
        amount = random.randint(3, 10)
        quest_id = f"daily_{random.randint(1000, 9999)}"
        fmt_args = {"target": target, "item": item, "amount": amount, "region": region_name}
        data = {
            "name": template["name"].format(**fmt_args),
            "description": template["desc"].format(**fmt_args),
            "type": "daily",
            "level_req": max(1, player_level - 2),
            "objectives": [
                {
                    "id": f"obj_{quest_id}",
                    "type": template["obj_type"],
                    "target": target if template["obj_type"] == "kill" else item,
                    "amount": amount,
                    "description": f"Обработать {target if template['obj_type'] == 'kill' else item}"
                }
            ],
            "rewards": {"xp": template["reward_xp"], "gold": template["reward_gold"]}
        }
        return quest_id, data

    def generate_weekly_challenge(self, player_level):
        quest_id = f"weekly_{random.randint(1000, 9999)}"
        data = {
            "name": "Испытание Недели",
            "description": "Достигните уровня {level} и победите 5 элитных врагов".format(level=player_level + 5),
            "type": "weekly",
            "level_req": player_level,
            "objectives": [
                {"id": "obj_level", "type": "reach", "target": f"level_{player_level+5}", "amount": 1, "description": f"Достичь уровня {player_level+5}"},
                {"id": "obj_kills", "type": "kill", "target": "элитный враг", "amount": 5, "description": "Победить 5 элитных врагов"}
            ],
            "rewards": {"xp": 500, "gold": 500}
        }
        return quest_id, data
