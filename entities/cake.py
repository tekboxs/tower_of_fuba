import pygame
from utils.constants import CAKE_POSITION, CAKE_MAX_HP, CAKE_SIZE

class Cake:
    def __init__(self, asset_loader):
        self.x, self.y = CAKE_POSITION
        self.max_hp = CAKE_MAX_HP
        self.hp = CAKE_MAX_HP
        self.size = CAKE_SIZE
        self.base_size = CAKE_SIZE
        self.sprite = asset_loader.get_asset("cake")
        self.rect = pygame.Rect(
            self.x - self.size // 2,
            self.y - self.size // 2,
            self.size,
            self.size
        )
        self.damage_timer = 0
        self.damage_duration = 0.3
        self.is_damaged = False
        self.squash_amount = 0.0
    
    def take_damage(self, damage):
        self.hp = max(0, self.hp - damage)
        self.is_damaged = True
        self.damage_timer = 0
        self.squash_amount = 0.3
    
    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)
    
    def is_alive(self):
        return self.hp > 0
    
    def get_hp_percentage(self):
        return self.hp / self.max_hp if self.max_hp > 0 else 0
    
    def update(self, dt):
        if self.is_damaged:
            self.damage_timer += dt
            if self.damage_timer < self.damage_duration:
                progress = self.damage_timer / self.damage_duration
                self.squash_amount = 0.3 * (1 - progress)
            else:
                self.is_damaged = False
                self.squash_amount = 0.0
        
        self.rect.center = (self.x, self.y)
    
    def draw(self, screen):
        current_width = int(self.base_size * (1 + self.squash_amount))
        current_height = int(self.base_size * (1 - self.squash_amount * 0.5))
        
        if self.sprite:
            scaled_sprite = pygame.transform.scale(self.sprite, (current_width, current_height))
            sprite_rect = scaled_sprite.get_rect(center=(self.x, self.y))
            screen.blit(scaled_sprite, sprite_rect)
        else:
            color = (255, 200, 150)
            pygame.draw.ellipse(screen, color, 
                              (self.x - current_width // 2, 
                               self.y - current_height // 2,
                               current_width, current_height))
        
        hp_bar_width = 120
        hp_bar_height = 10
        hp_bar_x = self.x - hp_bar_width // 2
        hp_bar_y = self.y - self.size // 2 - 20
        
        pygame.draw.rect(screen, (255, 0, 0), (hp_bar_x, hp_bar_y, hp_bar_width, hp_bar_height))
        pygame.draw.rect(screen, (0, 255, 0), (hp_bar_x, hp_bar_y, hp_bar_width * self.get_hp_percentage(), hp_bar_height))

