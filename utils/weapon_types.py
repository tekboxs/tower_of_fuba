from utils.constants import WEAPON_FIRE_RATE, WEAPON_RANGE, WEAPON_DAMAGE

WEAPON_TYPES = {
    "rapid": {
        "name": "Rápida",
        "fire_rate": WEAPON_FIRE_RATE * 0.5,
        "range": WEAPON_RANGE,
        "damage": WEAPON_DAMAGE,
        "color": (100, 200, 255),
        "description": "Tiro rápido, dano médio"
    },
    "heavy": {
        "name": "Pesada",
        "fire_rate": WEAPON_FIRE_RATE * 2.0,
        "range": WEAPON_RANGE * 0.8,
        "damage": WEAPON_DAMAGE * 3,
        "color": (255, 100, 100),
        "description": "Tiro lento, muito dano"
    },
    "sniper": {
        "name": "Longo Alcance",
        "fire_rate": WEAPON_FIRE_RATE * 1.2,
        "range": WEAPON_RANGE * 1.8,
        "damage": WEAPON_DAMAGE * 0.7,
        "color": (150, 255, 150),
        "description": "Alcance longo, dano baixo"
    }
}

