import pygame
import math
from utils.constants import (
    ENEMY_SIZE, ENEMY_BASE_SPEED, ENEMY_BASE_HP, SCREEN_WIDTH, SCREEN_HEIGHT,
    ENEMY_HP_MULTIPLIER, ENEMY_SPEED_MULTIPLIER
)

class Enemy:
    def __init__(self, x, y, target_x, target_y, monster_column=1, enemy_type="normal", asset_loader=None):
        self.x = float(x)
        self.y = float(y)
        self.target_x = target_x
        self.target_y = target_y
        self.monster_column = max(1, min(monster_column, 12))
        self.enemy_type = enemy_type
        self.asset_loader = asset_loader
        
        from utils.enemy_types import ENEMY_TYPES
        type_data = ENEMY_TYPES.get(enemy_type, ENEMY_TYPES["normal"])
        
        power_multiplier = self.monster_column
        base_hp = ENEMY_BASE_HP * (ENEMY_HP_MULTIPLIER ** (power_multiplier - 1))
        self.max_hp = int(base_hp * type_data["hp_multiplier"])
        self.hp = self.max_hp
        
        base_speed = ENEMY_BASE_SPEED * (ENEMY_SPEED_MULTIPLIER ** (power_multiplier - 1))
        self.speed = base_speed * type_data["speed_multiplier"]
        
        self.size = int(ENEMY_SIZE * type_data["size_multiplier"])
        
        self.can_shoot = type_data["can_shoot"]
        self.shoot_range = type_data["shoot_range"]
        self.shoot_damage = type_data["shoot_damage"]
        self.shoot_cooldown = type_data["shoot_cooldown"]
        self.last_shot_time = -self.shoot_cooldown
        
        self.animation_frame = 0
        self.animation_timer = 0
        self.animation_speed = 0.15
        self.is_dying = False
        self.death_animation_frame = 0
        self.death_animation_duration = 0.5
        self.death_timer = 0
        self.dead_body_created = False
        self.death_row = None
        self.death_sound_played = False
        self.enemy_projectiles = []
        
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        if distance > 0:
            self.velocity_x = (dx / distance) * self.speed
            self.velocity_y = (dy / distance) * self.speed
        else:
            self.velocity_x = 0
            self.velocity_y = 0
        
        self.rect = pygame.Rect(
            self.x - self.size // 2,
            self.y - self.size // 2,
            self.size,
            self.size
        )
    
    def take_damage(self, damage):
        self.hp -= damage
        if self.hp <= 0 and not self.is_dying:
            self.is_dying = True
            self.death_timer = 0
            self.death_animation_frame = 0
            import random
            self.death_row = random.randint(0, 2)
    
    def is_alive(self):
        if self.is_dying:
            return self.death_timer < self.death_animation_duration
        return self.hp > 0
    
    def update(self, dt, current_time, cake):
        if self.is_dying:
            self.death_timer += dt
            if self.death_timer < self.death_animation_duration:
                self.animation_timer += dt
                if self.animation_timer >= self.animation_speed:
                    self.animation_timer = 0
                    self.death_animation_frame = (self.death_animation_frame + 1) % 3
            return
        
        self.x += self.velocity_x * dt * 60
        self.y += self.velocity_y * dt * 60
        
        if self.can_shoot:
            distance_to_cake = self.get_distance_to_target()
            if distance_to_cake <= self.shoot_range:
                if current_time - self.last_shot_time >= self.shoot_cooldown:
                    from entities.bullet import Bullet
                    projectile = Bullet(self.x, self.y, self.target_x, self.target_y)
                    projectile.damage = self.shoot_damage
                    projectile.speed = 4
                    projectile._calculate_velocity()
                    self.enemy_projectiles.append(projectile)
                    self.last_shot_time = current_time
        
        for proj in self.enemy_projectiles[:]:
            proj.update(dt)
            if proj.is_off_screen(SCREEN_WIDTH, SCREEN_HEIGHT):
                self.enemy_projectiles.remove(proj)
            elif proj.rect.colliderect(cake.rect):
                cake.take_damage(proj.damage)
                self.enemy_projectiles.remove(proj)
        
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 3
        
        self.rect.center = (int(self.x), int(self.y))
    
    def get_angle_to_target(self):
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        angle_rad = math.atan2(dy, dx)
        angle_deg = math.degrees(angle_rad)
        return angle_deg - 90
    
    def draw(self, screen):
        for proj in self.enemy_projectiles:
            proj.draw(screen)
        
        if self.asset_loader:
            if self.is_dying:
                sprite = self.asset_loader.get_monster_sprite(
                    self.monster_column, 
                    self.death_animation_frame, 
                    is_dead=True,
                    death_row=self.death_row
                )
            else:
                sprite = self.asset_loader.get_monster_sprite(
                    self.monster_column, 
                    self.animation_frame, 
                    is_dead=False
                )
            
            if sprite:
                if self.is_dying:
                    scaled_sprite = pygame.transform.scale(sprite, (self.size, self.size))
                    sprite_rect = scaled_sprite.get_rect(center=(int(self.x), int(self.y)))
                    screen.blit(scaled_sprite, sprite_rect)
                else:
                    angle = self.get_angle_to_target()
                    rotated_sprite = pygame.transform.rotate(sprite, -angle)
                    scaled_sprite = pygame.transform.scale(rotated_sprite, (self.size, self.size))
                    sprite_rect = scaled_sprite.get_rect(center=(int(self.x), int(self.y)))
                    screen.blit(scaled_sprite, sprite_rect)
                return
        
        color = (139, 69, 19)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.size // 2)
    
    def get_distance_to_target(self):
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        return math.sqrt(dx * dx + dy * dy)

