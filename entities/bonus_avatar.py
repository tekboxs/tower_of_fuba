import pygame
import math
import random
from utils.constants import SCREEN_WIDTH, SCREEN_HEIGHT

class BonusAvatar:
    def __init__(self, x, y, avatar_sprite, asset_loader):
        self.x = float(x)
        self.y = float(y)
        self.sprite = avatar_sprite
        self.asset_loader = asset_loader
        self.size = 80
        self.rect = pygame.Rect(
            self.x - self.size // 2,
            self.y - self.size // 2,
            self.size,
            self.size
        )
        self.heal_amount = 2
        self.clicks = 0
        self.max_clicks = 10
        self.is_active = True
        self.pulse_timer = 0
        self.pulse_speed = 2.0
        self.scale = 1.0
        
        # Movimento
        self.speed = random.uniform(30, 50)
        angle = random.uniform(0, 2 * math.pi)
        self.velocity_x = math.cos(angle) * self.speed
        self.velocity_y = math.sin(angle) * self.speed
        
        # Borda de margem para quicar
        self.margin = 20
        
    def update(self, dt):
        if not self.is_active:
            return
        
        # Atualizar posição
        self.x += self.velocity_x * dt
        self.y += self.velocity_y * dt
        
        # Quicar nas bordas da tela
        if self.x - self.size // 2 <= self.margin or self.x + self.size // 2 >= SCREEN_WIDTH - self.margin:
            self.velocity_x = -self.velocity_x
            self.x = max(self.margin + self.size // 2, min(SCREEN_WIDTH - self.margin - self.size // 2, self.x))
        
        if self.y - self.size // 2 <= self.margin or self.y + self.size // 2 >= SCREEN_HEIGHT - self.margin:
            self.velocity_y = -self.velocity_y
            self.y = max(self.margin + self.size // 2, min(SCREEN_HEIGHT - self.margin - self.size // 2, self.y))
        
        # Animação de pulso
        self.pulse_timer += dt * self.pulse_speed
        self.scale = 1.0 + 0.1 * math.sin(self.pulse_timer)
        
        # Atualizar rect
        self.rect = pygame.Rect(
            self.x - (self.size * self.scale) // 2,
            self.y - (self.size * self.scale) // 2,
            self.size * self.scale,
            self.size * self.scale
        )
    
    def check_click(self, mouse_pos):
        if not self.is_active:
            return False
        
        if self.rect.collidepoint(mouse_pos):
            self.clicks += 1
            if self.clicks >= self.max_clicks:
                self.is_active = False
            return True
        return False
    
    def get_heal_amount(self):
        return self.heal_amount * self.clicks
    
    def draw(self, screen):
        if not self.is_active:
            return
        
        if self.sprite:
            scaled_size = int(self.size * self.scale)
            scaled_sprite = pygame.transform.scale(self.sprite, (scaled_size, scaled_size))
            sprite_rect = scaled_sprite.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(scaled_sprite, sprite_rect)
            
            # Desenhar círculo de destaque
            pygame.draw.circle(screen, (100, 255, 100), (int(self.x), int(self.y)), int(scaled_size // 2 + 5), 3)
            
            # Desenhar contador de cliques
            if self.clicks < self.max_clicks:
                font = pygame.font.Font(None, 24)
                clicks_text = font.render(f"{self.clicks}/{self.max_clicks}", True, (255, 255, 255))
                text_rect = clicks_text.get_rect(center=(int(self.x), int(self.y) - scaled_size // 2 - 15))
                screen.blit(clicks_text, text_rect)
        else:
            color = (100, 255, 100)
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), int(self.size * self.scale // 2))

