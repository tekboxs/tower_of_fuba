import pygame
import os

class AssetLoader:
    def __init__(self):
        self.assets = {}
        self.assets_dir = "assets"
        self._load_assets()
    
    def _load_assets(self):
        self._load_images()
    
    def _load_images(self):
    
        cake_path = os.path.join(self.assets_dir, "cake.png")
        monster_path = os.path.join(self.assets_dir, "monster.png")
        glock_path = os.path.join(self.assets_dir, "Glock.png")
        dojo_path = os.path.join(self.assets_dir, "Monastery Dojo.jpg")
        
        from utils.constants import SCREEN_WIDTH, SCREEN_HEIGHT, CAKE_SIZE, ENEMY_SIZE
        
        self.assets["cake"] = pygame.transform.scale(
            pygame.image.load(cake_path).convert_alpha(),
            (CAKE_SIZE, CAKE_SIZE)
        )
        
        self.assets["monster"] = pygame.image.load(monster_path).convert_alpha()
        
        glock_img = pygame.image.load(glock_path).convert_alpha()
        glock_width = int(glock_img.get_width() * 0.3)
        glock_height = int(glock_img.get_height() * 0.3)
        self.assets["glock"] = pygame.transform.scale(glock_img, (glock_width, glock_height))
        
        self.assets["dojo"] = pygame.transform.scale(
            pygame.image.load(dojo_path).convert(),
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )
        
        # Carregar avatares para round bônus
        for i in range(1, 5):
            avatar_path = os.path.join(self.assets_dir, f"avatar{i}.png")
            if os.path.exists(avatar_path):
                try:
                    avatar_img = pygame.image.load(avatar_path).convert_alpha()
                    self.assets[f"avatar{i}"] = avatar_img
                except Exception as e:
                    print(f"Erro ao carregar avatar{i}: {e}")
    
    def get_asset(self, name):
        return self.assets.get(name)
    
    def get_monster_sprite(self, monster_column, animation_frame, is_dead=False, death_row=None):
        from utils.constants import MONSTER_COLUMNS, MONSTER_ROWS, ENEMY_SIZE
        import random
        
        sprite_sheet = self.assets.get("monster")
        if not sprite_sheet:
            return None
        
        sheet_width = sprite_sheet.get_width()
        sheet_height = sprite_sheet.get_height()
        
        sprite_width = sheet_width // MONSTER_COLUMNS
        sprite_height = sheet_height // MONSTER_ROWS
        
        col = max(0, min(monster_column - 1, MONSTER_COLUMNS - 1))
        
        if is_dead:
            if death_row is None:
                death_row = random.randint(0, 2)
            row = 3 + death_row
            row = min(row, MONSTER_ROWS - 1)
        else:
            row = 0
            animation_frame = animation_frame % 3
        
        x = col * sprite_width
        y = row * sprite_height
        
        try:
            sprite = sprite_sheet.subsurface((x, y, sprite_width, sprite_height))
            return pygame.transform.scale(sprite, (ENEMY_SIZE, ENEMY_SIZE))
        except Exception as e:
            return None

