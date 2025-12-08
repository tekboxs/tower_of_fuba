import random
import math
from utils.constants import SCREEN_WIDTH, SCREEN_HEIGHT

class BonusRoundManager:
    def __init__(self, asset_loader):
        self.asset_loader = asset_loader
        self.is_active = False
        self.avatars = []
        self.avatar_count = 2
        self.spawn_distance = 150
        self.chance_to_trigger = 0.05  # 5% de chance após cada onda
        self.time_limit = 2.5  # 5 segundos
        self.timer = 0.0
        
    def should_trigger(self):
        return random.random() < self.chance_to_trigger
    
    def start_bonus_round(self):
        self.is_active = True
        self.avatars = []
        self.timer = 0.0
        
        # Carregar sprites dos avatares
        avatar_sprites = []
        for i in range(1, 5):
            avatar = self.asset_loader.get_asset(f"avatar{i}")
            if avatar:
                avatar_sprites.append(avatar)
        
        if not avatar_sprites:
            self.is_active = False
            return
        
        # Spawnar avatares em posições aleatórias, mas não muito perto do centro
        center_x, center_y = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        min_distance_from_center = 200
        
        for _ in range(self.avatar_count):
            attempts = 0
            while attempts < 50:
                angle = random.uniform(0, 2 * math.pi)
                distance = random.uniform(min_distance_from_center, min(SCREEN_WIDTH, SCREEN_HEIGHT) // 2 - 50)
                x = center_x + distance * math.cos(angle)
                y = center_y + distance * math.sin(angle)
                
                # Garantir que está dentro da tela
                x = max(50, min(SCREEN_WIDTH - 50, x))
                y = max(50, min(SCREEN_HEIGHT - 50, y))
                
                # Verificar se não está muito perto de outros avatares
                too_close = False
                for existing_avatar in self.avatars:
                    dx = x - existing_avatar.x
                    dy = y - existing_avatar.y
                    if math.sqrt(dx * dx + dy * dy) < self.spawn_distance:
                        too_close = True
                        break
                
                if not too_close:
                    sprite = random.choice(avatar_sprites)
                    from entities.bonus_avatar import BonusAvatar
                    avatar = BonusAvatar(x, y, sprite, self.asset_loader)
                    self.avatars.append(avatar)
                    break
                
                attempts += 1
    
    def update(self, dt):
        if not self.is_active:
            return
        
        # Atualizar timer
        self.timer += dt
        
        # Se o tempo limite foi atingido, termina o round bônus
        if self.timer >= self.time_limit:
            self.is_active = False
            return
        
        for avatar in self.avatars[:]:
            avatar.update(dt)
            if not avatar.is_active:
                self.avatars.remove(avatar)
        
        # Se todos os avatares foram coletados, termina o round bônus
        if len(self.avatars) == 0:
            self.is_active = False
    
    def handle_click(self, mouse_pos):
        if not self.is_active:
            return 0
        
        total_heal = 0
        for avatar in self.avatars:
            if avatar.check_click(mouse_pos):
                total_heal += avatar.get_heal_amount()
        
        return total_heal
    
    def is_round_complete(self):
        return self.is_active and len(self.avatars) == 0
    
    def get_remaining_time(self):
        """Retorna o tempo restante em segundos"""
        return max(0.0, self.time_limit - self.timer)
    
    def end_bonus_round(self):
        self.is_active = False
        self.avatars = []
        self.timer = 0.0

