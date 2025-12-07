from utils.constants import ENEMY_BASE_SPEED, ENEMY_BASE_HP

ENEMY_TYPES = {
    "normal": {
        "speed_multiplier": 1.0,
        "hp_multiplier": 1.0,
        "size_multiplier": 1.0,
        "can_shoot": False,
        "shoot_range": 0,
        "shoot_damage": 0,
        "shoot_cooldown": 0,
        "name": "Normal"
    },
    "ranged": {
        "speed_multiplier": 0.8,
        "hp_multiplier": 0.7,
        "size_multiplier": 0.9,
        "can_shoot": True,
        "shoot_range": 300,
        "shoot_damage": 1,
        "shoot_cooldown": 2.0,
        "name": "Atirador"
    },
    "tank": {
        "speed_multiplier": 0.4,
        "hp_multiplier": 3.0,
        "size_multiplier": 1.5,
        "can_shoot": False,
        "shoot_range": 0,
        "shoot_damage": 0,
        "shoot_cooldown": 0,
        "name": "Tanque"
    },
    "fast": {
        "speed_multiplier": 1.8,
        "hp_multiplier": 0.5,
        "size_multiplier": 0.8,
        "can_shoot": False,
        "shoot_range": 0,
        "shoot_damage": 0,
        "shoot_cooldown": 0,
        "name": "Rápido"
    }
}

