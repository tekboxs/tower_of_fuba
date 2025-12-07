import pygame
import math
from utils.constants import CLICK_DAMAGE, CLICK_COOLDOWN, CLICK_RANGE

class ClickSystem:
    def __init__(self):
        self.damage = CLICK_DAMAGE
        self.cooldown = CLICK_COOLDOWN
        self.range = CLICK_RANGE
        self.last_click_time = -self.cooldown
    
    def can_click(self, current_time):
        return current_time - self.last_click_time >= self.cooldown
    
    def click(self, mouse_pos, enemies, current_time):
        if not self.can_click(current_time):
            return None
        
        self.last_click_time = current_time
        
        hit_enemy = None
        min_distance = float('inf')
        
        for enemy in enemies:
            if not enemy.is_alive() or enemy.is_dying:
                continue
            
            dx = enemy.x - mouse_pos[0]
            dy = enemy.y - mouse_pos[1]
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance <= self.range and distance < min_distance:
                min_distance = distance
                hit_enemy = enemy
        
        if hit_enemy:
            was_alive = hit_enemy.hp > 0
            hit_enemy.take_damage(self.damage)
            return hit_enemy
        
        return None
    
    def upgrade_damage(self, amount):
        self.damage += amount
    
    def upgrade_cooldown(self, amount):
        self.cooldown = max(0.05, self.cooldown - amount)
    
    def upgrade_range(self, amount):
        self.range += amount
    
    def draw_range(self, screen, mouse_pos):
        if mouse_pos:
            pygame.draw.circle(screen, (255, 255, 0, 100), mouse_pos, self.range, 2)

