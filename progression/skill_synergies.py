"""Skill synergies: learning both skills of a pair grants a permanent bonus."""

from localization.localization_manager import loc_text

SYNERGIES = [
    ("steel_storm", {"en": "Steel Storm", "ru": "Стальная буря"}, ["warrior_power_strike", "warrior_whirlwind"], {"ATTACK": 8}),
    ("bulwark_charge", {"en": "Bulwark Charge", "ru": "Натиск бастиона"}, ["knight_shield_bash", "knight_holy_charge"], {"DEFENSE": 10}),
    ("shadow_dance", {"en": "Venom Dance", "ru": "Ядовитый танец"}, ["assassin_backstab", "assassin_venom"], {"CRIT": 6}),
    ("fire_combo", {"en": "Frostfire", "ru": "Ледяное пламя"}, ["mage_fireball", "mage_ice_shard"], {"ALL_DMG": 8}),
    ("grave_pact", {"en": "Grave Pact", "ru": "Могильный договор"}, ["necro_bone_spear", "necro_blight"], {"MP": 40}),
    ("spirit_storm", {"en": "Spirit Storm", "ru": "Буря духов"}, ["summoner_spirit_bolt", "summoner_storm_wisp"], {"ALL_DMG": 8}),
    ("hunters_mark", {"en": "Hunter's Mark", "ru": "Метка охотника"}, ["ranger_power_shot", "ranger_poison_arrow"], {"CRIT": 6}),
    ("holy_ground", {"en": "Holy Ground", "ru": "Святая земля"}, ["paladin_smite", "paladin_consecrate"], {"RESIST_ALL": 8}),
    ("blood_frenzy", {"en": "Blood Frenzy", "ru": "Кровавое безумие"}, ["berserker_rend", "berserker_rampage"], {"LIFESTEAL": 4}),
    ("storm_edge", {"en": "Storm Edge", "ru": "Грозовой клинок"}, ["spellblade_arc_slash", "spellblade_frost_edge"], {"ATTACK": 10}),
    ("night_hunt", {"en": "Night Hunt", "ru": "Ночная охота"}, ["hunter_shadow_shot", "hunter_mark"], {"CRIT": 8}),
    ("dominion", {"en": "Dominion", "ru": "Владычество"}, ["sovereign_arcane_bolt", "sovereign_gravity_well"], {"ALL_DMG": 10}),
]


class SkillSynergy:
    def __init__(self, synergy_id, name, skill_ids, bonus_stats):
        self.synergy_id = synergy_id
        self.name = name
        self.skill_ids = skill_ids
        self.bonus_stats = bonus_stats
        self.active = False

    @property
    def display_name(self):
        return loc_text(self.name, self.synergy_id)

    @property
    def bonus_description(self):
        return ", ".join(f"{k} +{v}" for k, v in self.bonus_stats.items())

    def check_active(self, unlocked_skills):
        self.active = all(s in unlocked_skills for s in self.skill_ids)
        return self.active

    def as_dict(self):
        return {"synergy_id": self.synergy_id, "active": self.active}


class SynergySystem:
    def __init__(self):
        self.synergies = {sid: SkillSynergy(sid, name, skills, bonus) for sid, name, skills, bonus in SYNERGIES}

    def check_all(self, unlocked_skill_ids):
        """Re-evaluate all synergies; returns those that just became active."""
        newly = []
        unlocked = set(unlocked_skill_ids)
        for syn in self.synergies.values():
            was = syn.active
            if syn.check_active(unlocked) and not was:
                newly.append(syn)
        return newly

    def get_active(self):
        return [s for s in self.synergies.values() if s.active]

    def get_active_bonuses(self):
        total = {}
        for syn in self.get_active():
            for stat, val in syn.bonus_stats.items():
                total[stat] = total.get(stat, 0) + val
        return total

    def as_dict(self):
        return {sid: s.as_dict() for sid, s in self.synergies.items()}

    @classmethod
    def from_dict(cls, data):
        ss = cls()
        for sid, sdata in (data or {}).items():
            if sid in ss.synergies and isinstance(sdata, dict):
                ss.synergies[sid].active = sdata.get("active", False)
        return ss
