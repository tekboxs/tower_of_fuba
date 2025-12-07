import pygame
import random
from utils.constants import ENEMY_SIZE

class DeadBody:
    def __init__(self, x, y, monster_column, asset_loader, death_row=None):
        self.x = float(x)
        self.y = float(y)
        self.monster_column = monster_column
        self.asset_loader = asset_loader
        self.size = ENEMY_SIZE
        self.death_sprite = None
        self.death_row = death_row if death_row is not None else random.randint(0, 2)
        self._load_death_sprite()
    
    def _load_death_sprite(self):
        if self.asset_loader:
            self.death_sprite = self.asset_loader.get_monster_sprite(
                self.monster_column,
                0,
                is_dead=True,
                death_row=self.death_row
            )
    
    def draw(self, screen):
        if self.death_sprite:
            sprite_rect = self.death_sprite.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(self.death_sprite, sprite_rect)
        else:
            pygame.draw.ellipse(screen, (80, 80, 80), 
                              (int(self.x - self.size // 2), 
                               int(self.y - self.size // 3),
                               self.size, self.size // 2))

