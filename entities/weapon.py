import pygame
import math
from utils.constants import WEAPON_FIRE_RATE, WEAPON_RANGE, WEAPON_DAMAGE
from entities.bullet import Bullet

class Weapon:
    def __init__(self, x, y, weapon_type="rapid"):
        self.x = x
        self.y = y
        self.weapon_type = weapon_type
        from utils.weapon_types import WEAPON_TYPES
        weapon_data = WEAPON_TYPES.get(weapon_type, WEAPON_TYPES["rapid"])
        self.fire_rate = weapon_data["fire_rate"]
        self.range = weapon_data["range"]
        self.damage = weapon_data["damage"]
        self.weapon_color = weapon_data["color"]
        self.last_shot_time = 0
        self.bullet_speed_multiplier = 1.0
        self.double_shot = False
    
    def find_nearest_enemy(self, enemies):
        if not enemies:
            return None
        
        nearest = None
        min_distance = float('inf')
        
        for enemy in enemies:
            if not enemy.is_alive():
                continue
            
            dx = enemy.x - self.x
            dy = enemy.y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance < min_distance and distance <= self.range:
                min_distance = distance
                nearest = enemy
        
        return nearest
    
    def shoot(self, current_time, enemies, audio_manager=None):
        if current_time - self.last_shot_time < self.fire_rate:
            return None
        
        target = self.find_nearest_enemy(enemies)
        if target:
            self.last_shot_time = current_time
            
            if audio_manager:
                sound_map = {
                    "rapid": "fast_gun",
                    "heavy": "heavy_gun",
                    "sniper": "sniper"
                }
                sound_name = sound_map.get(self.weapon_type, "normal_gun")
                audio_manager.play_sound(sound_name)
            
            bullets = []
            
            bullet = Bullet(self.x, self.y, target.x, target.y, self.weapon_color)
            bullet.damage = self.damage
            bullet.speed = bullet.speed * self.bullet_speed_multiplier
            bullet._calculate_velocity()
            bullets.append(bullet)
            
            if self.double_shot:
                import math
                angle = math.atan2(target.y - self.y, target.x - self.x)
                spread_angle = 0.2
                offset_x = math.cos(angle + spread_angle) * 20
                offset_y = math.sin(angle + spread_angle) * 20
                bullet2 = Bullet(self.x + offset_x, self.y + offset_y, target.x, target.y, self.weapon_color)
                bullet2.damage = self.damage
                bullet2.speed = bullet2.speed * self.bullet_speed_multiplier
                bullet2._calculate_velocity()
                bullets.append(bullet2)
            
            return bullets if self.double_shot else bullet
        
        return None
    
    def upgrade_damage(self, amount):
        self.damage += amount
    
    def upgrade_fire_rate(self, amount):
        self.fire_rate = max(0.1, self.fire_rate - amount)
    
    def upgrade_range(self, amount):
        self.range += amount
    
    def upgrade_bullet_speed(self, amount):
        self.bullet_speed_multiplier += amount
    
    def change_weapon_type(self, weapon_type):
        from utils.weapon_types import WEAPON_TYPES
        weapon_data = WEAPON_TYPES.get(weapon_type, WEAPON_TYPES["rapid"])
        self.weapon_type = weapon_type
        self.fire_rate = weapon_data["fire_rate"]
        self.range = weapon_data["range"]
        self.damage = weapon_data["damage"]
        self.weapon_color = weapon_data["color"]
    
    def draw(self, screen, show_range=False):
        if show_range:
            color = tuple(min(255, c + 50) for c in self.weapon_color)
            pygame.draw.circle(screen, color, (self.x, self.y), self.range, 2)

