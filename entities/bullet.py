import pygame
import math
from utils.constants import BULLET_SIZE, BULLET_SPEED, BULLET_DAMAGE

class Bullet:
    def __init__(self, x, y, target_x, target_y, color=None):
        self.x = float(x)
        self.y = float(y)
        self.damage = BULLET_DAMAGE
        self.size = BULLET_SIZE
        self.speed = float(BULLET_SPEED)
        self.target_x = target_x
        self.target_y = target_y
        self.color = color if color else (255, 255, 0)
        self.inner_color = tuple(max(0, min(255, c - 50)) for c in self.color)
        
        self._calculate_velocity()
        
        self.rect = pygame.Rect(
            self.x - self.size // 2,
            self.y - self.size // 2,
            self.size,
            self.size
        )
    
    def _calculate_velocity(self):
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance > 0:
            self.velocity_x = (dx / distance) * self.speed
            self.velocity_y = (dy / distance) * self.speed
        else:
            self.velocity_x = 0
            self.velocity_y = 0
    
    def update(self, dt):
        self.x += self.velocity_x * dt * 60
        self.y += self.velocity_y * dt * 60
        self.rect.center = (int(self.x), int(self.y))
    
    def is_off_screen(self, screen_width, screen_height):
        return (self.x < -self.size or self.x > screen_width + self.size or
                self.y < -self.size or self.y > screen_height + self.size)
    
    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size // 2)
        pygame.draw.circle(screen, self.inner_color, (int(self.x), int(self.y)), self.size // 3)

