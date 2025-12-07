import random
import math
from utils.constants import (
    WAVE_BASE_ENEMIES, WAVE_ENEMY_INCREMENT, SCREEN_WIDTH, SCREEN_HEIGHT,
    ENEMY_SPAWN_DISTANCE, CAKE_POSITION, MONSTER_COLUMNS
)
from entities.enemy import Enemy
from utils.enemy_types import ENEMY_TYPES

class WaveManager:
    def __init__(self, asset_loader):
        self.current_wave = 0
        self.enemies_spawned = 0
        self.enemies_to_spawn = 0
        self.spawn_timer = 0
        self.spawn_delay = 0.4
        self.wave_active = False
        self.wave_complete = False
        self.asset_loader = asset_loader
    
    def start_wave(self):
        self.current_wave += 1
        self.enemies_spawned = 0
        self.enemies_to_spawn = WAVE_BASE_ENEMIES + (self.current_wave - 1) * WAVE_ENEMY_INCREMENT
        self.wave_active = True
        self.wave_complete = False
        self.spawn_timer = 0
    
    def update(self, dt, enemies):
        if not self.wave_active:
            return []
        
        alive_enemies = [e for e in enemies if e.is_alive()]
        
        if self.enemies_spawned < self.enemies_to_spawn:
            self.spawn_timer += dt
            if self.spawn_timer >= self.spawn_delay:
                self.spawn_timer = 0
                new_enemies = self._spawn_enemies(1)
                self.enemies_spawned += len(new_enemies)
                return new_enemies
        
        if self.enemies_spawned >= self.enemies_to_spawn and len(alive_enemies) == 0:
            self.wave_complete = True
            self.wave_active = False
        
        return []
    
    def _get_monster_column(self):
        max_column = min(MONSTER_COLUMNS, max(1, self.current_wave // 2 + 1))
        min_column = max(1, max_column - 3)
        
        weights = []
        for col in range(1, max_column + 1):
            weight = max_column - col + 1
            weights.append(weight)
        
        return random.choices(range(1, max_column + 1), weights=weights)[0]
    
    def _get_enemy_type(self):
        wave = self.current_wave
        if wave <= 2:
            return "normal"
        elif wave <= 5:
            return random.choice(["normal", "fast"])
        elif wave <= 8:
            return random.choice(["normal", "fast", "ranged"])
        else:
            weights = {
                "normal": 3,
                "fast": 2,
                "ranged": 2,
                "tank": 1
            }
            return random.choices(list(weights.keys()), weights=list(weights.values()))[0]
    
    def _spawn_enemies(self, count):
        enemies = []
        cake_x, cake_y = CAKE_POSITION
        
        for _ in range(count):
            side = random.randint(0, 3)
            monster_column = self._get_monster_column()
            enemy_type = self._get_enemy_type()
            
            if side == 0:
                x = random.randint(-ENEMY_SPAWN_DISTANCE, SCREEN_WIDTH + ENEMY_SPAWN_DISTANCE)
                y = -ENEMY_SPAWN_DISTANCE
            elif side == 1:
                x = SCREEN_WIDTH + ENEMY_SPAWN_DISTANCE
                y = random.randint(-ENEMY_SPAWN_DISTANCE, SCREEN_HEIGHT + ENEMY_SPAWN_DISTANCE)
            elif side == 2:
                x = random.randint(-ENEMY_SPAWN_DISTANCE, SCREEN_WIDTH + ENEMY_SPAWN_DISTANCE)
                y = SCREEN_HEIGHT + ENEMY_SPAWN_DISTANCE
            else:
                x = -ENEMY_SPAWN_DISTANCE
                y = random.randint(-ENEMY_SPAWN_DISTANCE, SCREEN_HEIGHT + ENEMY_SPAWN_DISTANCE)
            
            enemy = Enemy(x, y, cake_x, cake_y, monster_column, enemy_type, self.asset_loader)
            enemies.append(enemy)
        
        return enemies
    
    def is_wave_complete(self):
        return self.wave_complete
    
    def get_current_wave(self):
        return self.current_wave

