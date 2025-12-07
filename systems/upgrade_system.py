from utils.constants import (
    UPGRADE_DAMAGE_INCREASE, UPGRADE_FIRE_RATE_DECREASE,
    UPGRADE_RANGE_INCREASE, UPGRADE_HP_INCREASE, UPGRADE_BULLET_SPEED_INCREASE,
    BULLET_SPEED, UPGRADE_CLICK_DAMAGE, UPGRADE_CLICK_COOLDOWN, UPGRADE_CLICK_RANGE
)

class UpgradeSystem:
    def __init__(self):
        self.available_upgrades = [
            {
                "name": "Aumentar Dano",
                "description": f"+{UPGRADE_DAMAGE_INCREASE} de dano",
                "type": "damage",
                "is_golden": False
            },
            {
                "name": "Taxa de Tiro Mais Rápida",
                "description": f"-{UPGRADE_FIRE_RATE_DECREASE}s de intervalo",
                "type": "fire_rate",
                "is_golden": False
            },
            {
                "name": "Aumentar Alcance",
                "description": f"+{UPGRADE_RANGE_INCREASE} de alcance",
                "type": "range",
                "is_golden": False
            },
            {
                "name": "Aumentar HP do Bolo",
                "description": f"+{UPGRADE_HP_INCREASE} de HP máximo",
                "type": "hp",
                "is_golden": False
            },
            {
                "name": "Projéteis Mais Rápidos",
                "description": f"+{UPGRADE_BULLET_SPEED_INCREASE} de velocidade",
                "type": "bullet_speed",
                "is_golden": False
            },
            {
                "name": "Clique Mais Forte",
                "description": f"+{UPGRADE_CLICK_DAMAGE} de dano no clique",
                "type": "click_damage",
                "is_golden": False,
                "color": (180, 120, 50)
            },
            {
                "name": "Clique Mais Rápido",
                "description": f"-{UPGRADE_CLICK_COOLDOWN}s de cooldown",
                "type": "click_cooldown",
                "is_golden": False,
                "color": (50, 150, 50)
            },
            {
                "name": "Clique Mais Longo",
                "description": f"+{UPGRADE_CLICK_RANGE} de alcance",
                "type": "click_range",
                "is_golden": False,
                "color": (50, 50, 150)
            },
            {
                "name": "Arma: Rápida",
                "description": "Tiro rápido, dano médio",
                "type": "weapon_rapid",
                "is_golden": False,
                "color": (50, 100, 180)
            },
            {
                "name": "Arma: Pesada",
                "description": "Tiro lento, muito dano",
                "type": "weapon_heavy",
                "is_golden": False,
                "color": (180, 50, 50)
            },
            {
                "name": "Arma: Longo Alcance",
                "description": "Alcance longo, dano baixo",
                "type": "weapon_sniper",
                "is_golden": False,
                "color": (50, 150, 80)
            }
        ]
        
        self.golden_upgrades = [
            {
                "name": "Dano Massivo",
                "description": "+5 de dano",
                "type": "golden_damage",
                "is_golden": True
            },
            {
                "name": "Tiro Ultra Rápido",
                "description": "-0.3s de intervalo",
                "type": "golden_fire_rate",
                "is_golden": True
            },
            {
                "name": "Alcance Máximo",
                "description": "+150 de alcance",
                "type": "golden_range",
                "is_golden": True
            },
            {
                "name": "Bolo Invulnerável",
                "description": "+50 de HP máximo",
                "type": "golden_hp",
                "is_golden": True
            },
            {
                "name": "Projéteis Relâmpago",
                "description": "+6 de velocidade",
                "type": "golden_bullet_speed",
                "is_golden": True
            },
            {
                "name": "Tiro Duplo",
                "description": "Atira 2 projéteis por vez",
                "type": "golden_double_shot",
                "is_golden": True
            },
            {
                "name": "Clique Destruidor",
                "description": "+10 de dano no clique",
                "type": "golden_click_damage",
                "is_golden": True
            },
            {
                "name": "Clique Instantâneo",
                "description": "-0.2s de cooldown",
                "type": "golden_click_cooldown",
                "is_golden": True
            }
        ]
    
    def get_upgrade_options(self, count=3, wave_number=1):
        import random
        is_golden_wave = (wave_number % 5 == 0) and wave_number > 0
        
        if is_golden_wave:
            return random.sample(self.golden_upgrades, min(count, len(self.golden_upgrades)))
        else:
            return random.sample(self.available_upgrades, min(count, len(self.available_upgrades)))
    
    def apply_upgrade(self, upgrade_type, weapons, cake, click_system=None):
        from entities.weapon import Weapon
        from utils.constants import CAKE_POSITION
        
        if upgrade_type == "damage":
            for weapon in weapons:
                weapon.upgrade_damage(UPGRADE_DAMAGE_INCREASE)
        elif upgrade_type == "fire_rate":
            for weapon in weapons:
                weapon.upgrade_fire_rate(UPGRADE_FIRE_RATE_DECREASE)
        elif upgrade_type == "range":
            for weapon in weapons:
                weapon.upgrade_range(UPGRADE_RANGE_INCREASE)
        elif upgrade_type == "hp":
            cake.max_hp += UPGRADE_HP_INCREASE
            cake.hp += UPGRADE_HP_INCREASE
        elif upgrade_type == "bullet_speed":
            for weapon in weapons:
                weapon.upgrade_bullet_speed(UPGRADE_BULLET_SPEED_INCREASE / BULLET_SPEED)
        elif upgrade_type == "click_damage" and click_system:
            click_system.upgrade_damage(UPGRADE_CLICK_DAMAGE)
        elif upgrade_type == "click_cooldown" and click_system:
            click_system.upgrade_cooldown(UPGRADE_CLICK_COOLDOWN)
        elif upgrade_type == "click_range" and click_system:
            click_system.upgrade_range(UPGRADE_CLICK_RANGE)
        elif upgrade_type == "weapon_rapid":
            new_weapon = Weapon(CAKE_POSITION[0], CAKE_POSITION[1], "rapid")
            weapons.append(new_weapon)
        elif upgrade_type == "weapon_heavy":
            new_weapon = Weapon(CAKE_POSITION[0], CAKE_POSITION[1], "heavy")
            weapons.append(new_weapon)
        elif upgrade_type == "weapon_sniper":
            new_weapon = Weapon(CAKE_POSITION[0], CAKE_POSITION[1], "sniper")
            weapons.append(new_weapon)
        elif upgrade_type == "golden_damage":
            for weapon in weapons:
                weapon.upgrade_damage(5)
        elif upgrade_type == "golden_fire_rate":
            for weapon in weapons:
                weapon.upgrade_fire_rate(0.3)
        elif upgrade_type == "golden_range":
            for weapon in weapons:
                weapon.upgrade_range(150)
        elif upgrade_type == "golden_hp":
            cake.max_hp += 50
            cake.hp += 50
        elif upgrade_type == "golden_bullet_speed":
            for weapon in weapons:
                weapon.upgrade_bullet_speed(6 / BULLET_SPEED)
        elif upgrade_type == "golden_double_shot":
            for weapon in weapons:
                weapon.double_shot = True
        elif upgrade_type == "golden_click_damage" and click_system:
            click_system.upgrade_damage(10)
        elif upgrade_type == "golden_click_cooldown" and click_system:
            click_system.upgrade_cooldown(0.2)

