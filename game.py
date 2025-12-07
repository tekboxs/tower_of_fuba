import pygame
import sys
from utils.constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, CAKE_POSITION
from utils.asset_loader import AssetLoader
from entities.cake import Cake
from entities.enemy import Enemy
from entities.bullet import Bullet
from entities.weapon import Weapon
from entities.dead_body import DeadBody
from systems.wave_manager import WaveManager
from systems.upgrade_system import UpgradeSystem
from systems.click_system import ClickSystem
from systems.audio_manager import AudioManager
from systems.bonus_round_manager import BonusRoundManager

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Tower of Fuba")
        
        # Carregar e definir o ícone da janela
        try:
            icon_path = "assets/icon.png"
            icon = pygame.image.load(icon_path)
            pygame.display.set_icon(icon)
        except Exception as e:
            print(f"Erro ao carregar ícone: {e}")
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.asset_loader = AssetLoader()
        self.audio_manager = AudioManager()
        self.cake = Cake(self.asset_loader)
        self.weapons = [Weapon(CAKE_POSITION[0], CAKE_POSITION[1], "rapid")]
        self.enemies = []
        self.bullets = []
        self.dead_bodies = []
        self.wave_manager = WaveManager(self.asset_loader)
        self.upgrade_system = UpgradeSystem()
        self.click_system = ClickSystem()
        self.bonus_round_manager = BonusRoundManager(self.asset_loader)
        self.mouse_pos = None
        self.show_volume_control = False
        self.heal_feedback_timer = 0
        self.heal_feedback_text = None
        
        self.game_state = "menu"
        self.selected_upgrade = None
        self.upgrade_options = []
        
        self._init_pixel_fonts()
        
        self.score = 0
        from utils.database import Database
        self.database = Database()
        self.high_score = self.database.get_high_score()
    
    def _init_pixel_fonts(self):
        try:
            self.font = pygame.font.Font(None, 32)
            self.small_font = pygame.font.Font(None, 24)
            self.title_font = pygame.font.Font(None, 48)
            self.big_font = pygame.font.Font(None, 64)
        except:
            self.font = pygame.font.Font(None, 36)
            self.small_font = pygame.font.Font(None, 24)
            self.title_font = pygame.font.Font(None, 48)
            self.big_font = pygame.font.Font(None, 64)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.show_volume_control:
                        self.show_volume_control = False
                    else:
                        self.running = False
                
                if event.key == pygame.K_v:
                    self.show_volume_control = not self.show_volume_control
                
                if self.game_state == "upgrade_menu":
                    if event.key == pygame.K_1 and len(self.upgrade_options) > 0:
                        self._apply_upgrade(0)
                    elif event.key == pygame.K_2 and len(self.upgrade_options) > 1:
                        self._apply_upgrade(1)
                    elif event.key == pygame.K_3 and len(self.upgrade_options) > 2:
                        self._apply_upgrade(2)
                
                if self.show_volume_control:
                    if event.key == pygame.K_UP or event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                        new_volume = min(1.0, self.audio_manager.volume + 0.1)
                        self.audio_manager.set_volume(new_volume)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_MINUS:
                        new_volume = max(0.0, self.audio_manager.volume - 0.1)
                        self.audio_manager.set_volume(new_volume)
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.game_state == "upgrade_menu":
                    mouse_pos = pygame.mouse.get_pos()
                    self._handle_upgrade_click(mouse_pos)
                elif self.game_state == "playing":
                    mouse_pos = pygame.mouse.get_pos()
                    current_time = pygame.time.get_ticks() / 1000.0
                    hit_enemy = self.click_system.click(mouse_pos, self.enemies, current_time)
                    if hit_enemy and hit_enemy.hp <= 0:
                        self.score += 10 * hit_enemy.monster_column
                elif self.game_state == "bonus_round":
                    mouse_pos = pygame.mouse.get_pos()
                    heal_amount = self.bonus_round_manager.handle_click(mouse_pos)
                    if heal_amount > 0:
                        self.cake.heal(heal_amount)
                        self.heal_feedback_timer = 1.0
                        self.heal_feedback_text = f"+{heal_amount} HP"
    
    def _apply_upgrade(self, index):
        if 0 <= index < len(self.upgrade_options):
            upgrade = self.upgrade_options[index]
            self.upgrade_system.apply_upgrade(upgrade["type"], self.weapons, self.cake, self.click_system)
            self.dead_bodies.clear()
            self.game_state = "playing"
            self.wave_manager.start_wave()
    
    def _handle_upgrade_click(self, mouse_pos):
        menu_y = SCREEN_HEIGHT // 2 - 100
        for i, upgrade in enumerate(self.upgrade_options):
            option_y = menu_y + i * 80
            option_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, option_y, 400, 60)
            if option_rect.collidepoint(mouse_pos):
                self._apply_upgrade(i)
                break
    
    def update(self, dt):
        if self.game_state == "playing":
            self._update_gameplay(dt)
        elif self.game_state == "bonus_round":
            self._update_bonus_round(dt)
        elif self.game_state == "upgrade_menu":
            pass
    
    def _update_gameplay(self, dt):
        current_time = pygame.time.get_ticks() / 1000.0
        
        new_enemies = self.wave_manager.update(dt, self.enemies)
        self.enemies.extend(new_enemies)
        
        for weapon in self.weapons:
            bullets = weapon.shoot(current_time, self.enemies, self.audio_manager)
            if bullets:
                if isinstance(bullets, list):
                    self.bullets.extend(bullets)
                else:
                    self.bullets.append(bullets)
        
        for enemy in self.enemies[:]:
            if enemy.is_alive():
                enemy.update(dt, current_time, self.cake)
                if enemy.is_dying and not enemy.death_sound_played:
                    self.audio_manager.play_sound("enemy_death")
                    enemy.death_sound_played = True
            else:
                if enemy.is_dying and enemy.death_timer >= enemy.death_animation_duration and not enemy.dead_body_created:
                    dead_body = DeadBody(enemy.x, enemy.y, enemy.monster_column, self.asset_loader, enemy.death_row)
                    self.dead_bodies.append(dead_body)
                    enemy.dead_body_created = True
                    self.score += 10 * enemy.monster_column
                if enemy.death_timer >= enemy.death_animation_duration:
                    self.enemies.remove(enemy)
        
        for bullet in self.bullets[:]:
            bullet.update(dt)
            if bullet.is_off_screen(SCREEN_WIDTH, SCREEN_HEIGHT):
                self.bullets.remove(bullet)
        
        self._check_collisions()
        self.cake.update(dt)
        
        # Atualizar feedback de cura
        if self.heal_feedback_timer > 0:
            self.heal_feedback_timer -= dt
        
        if self.wave_manager.is_wave_complete():
            wave_num = self.wave_manager.get_current_wave()
            # Verificar se deve iniciar round bônus
            if not self.bonus_round_manager.is_active and self.bonus_round_manager.should_trigger():
                self.bonus_round_manager.start_bonus_round()
                self.game_state = "bonus_round"
            else:
                self.upgrade_options = self.upgrade_system.get_upgrade_options(3, wave_num)
                self.game_state = "upgrade_menu"
    
    def _update_bonus_round(self, dt):
        """Atualiza o estado do round bônus"""
        # Atualizar round bônus
        if self.bonus_round_manager.is_active:
            self.bonus_round_manager.update(dt)
            if not self.bonus_round_manager.is_active or self.bonus_round_manager.is_round_complete():
                self.bonus_round_manager.end_bonus_round()
                wave_num = self.wave_manager.get_current_wave()
                self.upgrade_options = self.upgrade_system.get_upgrade_options(3, wave_num)
                self.game_state = "upgrade_menu"
        
        # Atualizar feedback de cura
        if self.heal_feedback_timer > 0:
            self.heal_feedback_timer -= dt
        
        if not self.cake.is_alive():
            wave_num = self.wave_manager.get_current_wave()
            self.database.save_score(self.score, wave_num)
            if self.score > self.high_score:
                self.high_score = self.score
            self.audio_manager.play_sound("game_over")
            self.game_state = "game_over"
    
    def _check_collisions(self):
        for bullet in self.bullets[:]:
            for enemy in self.enemies:
                if enemy.is_alive() and not enemy.is_dying and bullet.rect.colliderect(enemy.rect):
                    was_alive = enemy.hp > 0
                    enemy.take_damage(bullet.damage)
                    if enemy.hp <= 0 and was_alive:
                        self.score += 10 * enemy.monster_column
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    break
        
        self.mouse_pos = pygame.mouse.get_pos()
        
        for enemy in self.enemies:
            if enemy.is_alive() and not enemy.is_dying and enemy.rect.colliderect(self.cake.rect):
                damage = max(1, enemy.monster_column // 2)
                self.cake.take_damage(damage)
                enemy.take_damage(enemy.hp)
                break
    
    def draw(self):
        self.screen.fill((0, 0, 0))
        
        background = self.asset_loader.get_asset("dojo")
        if background:
            self.screen.blit(background, (0, 0))
        
        if self.game_state == "playing" or self.game_state == "upgrade_menu" or self.game_state == "bonus_round":
            self.cake.draw(self.screen)
            
            for dead_body in self.dead_bodies:
                dead_body.draw(self.screen)
            
            for enemy in self.enemies:
                if enemy.is_alive() or enemy.is_dying:
                    enemy.draw(self.screen)
            
            for bullet in self.bullets:
                bullet.draw(self.screen)
            
            if self.mouse_pos and self.game_state == "playing":
                self.click_system.draw_range(self.screen, self.mouse_pos)
            
            for weapon in self.weapons:
                weapon.draw(self.screen, show_range=False)
            
            # Desenhar avatares do round bônus
            if self.game_state == "bonus_round" and self.bonus_round_manager.is_active:
                for avatar in self.bonus_round_manager.avatars:
                    avatar.draw(self.screen)
                
                # Desenhar mensagem de round bônus
                bonus_text = self.font.render("ROUND BÔNUS - Clique nos avatares para recuperar vida!", True, (255, 215, 0))
                bonus_rect = bonus_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
                self.screen.blit(bonus_text, bonus_rect)
                
                # Desenhar timer
                remaining_time = self.bonus_round_manager.get_remaining_time()
                time_text = self.font.render(f"Tempo: {remaining_time:.1f}s", True, (255, 100, 100))
                time_rect = time_text.get_rect(center=(SCREEN_WIDTH // 2, 90))
                self.screen.blit(time_text, time_rect)
            
            # Desenhar feedback de cura
            if self.heal_feedback_timer > 0 and self.heal_feedback_text:
                feedback_text = self.font.render(self.heal_feedback_text, True, (100, 255, 100))
                feedback_rect = feedback_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
                self.screen.blit(feedback_text, feedback_rect)
            
            wave_text = self.font.render(f"Onda: {self.wave_manager.get_current_wave()}", True, (255, 255, 255))
            self.screen.blit(wave_text, (10, 10))
            
            score_text = self.font.render(f"Pontos: {self.score}", True, (255, 255, 255))
            self.screen.blit(score_text, (10, 45))
            
            high_score_text = self.small_font.render(f"Recorde: {self.high_score}", True, (255, 215, 0))
            self.screen.blit(high_score_text, (10, 80))
            
            volume_hint = self.small_font.render("Pressione V para volume", True, (150, 150, 150))
            self.screen.blit(volume_hint, (10, 110))
            
            self._draw_status_footer()
            
            if self.show_volume_control:
                self._draw_volume_control()
        
        if self.game_state == "upgrade_menu":
            self._draw_upgrade_menu()
        
        if self.game_state == "game_over":
            self._draw_game_over()
        
        if self.game_state == "menu":
            self._draw_menu()
        
        pygame.display.flip()
    
    def _draw_upgrade_menu(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        wave_num = self.wave_manager.get_current_wave()
        is_golden = (wave_num % 5 == 0) and wave_num > 0
        
        if is_golden:
            title = self.title_font.render("CARTA DOURADA!", True, (255, 215, 0))
        else:
            title = self.title_font.render("Escolha um Upgrade", True, (255, 255, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 150))
        self.screen.blit(title, title_rect)
        
        menu_y = SCREEN_HEIGHT // 2 - 100
        for i, upgrade in enumerate(self.upgrade_options):
            option_y = menu_y + i * 80
            option_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, option_y, 400, 60)
            
            if upgrade.get('is_golden', False):
                color = (139, 115, 0)
                border_color = (255, 215, 0)
                border_width = 3
            else:
                upgrade_color = upgrade.get('color', None)
                if upgrade_color:
                    color = tuple(max(0, min(255, c - 80)) for c in upgrade_color)
                    border_color = tuple(max(0, min(255, c + 30)) for c in upgrade_color)
                else:
                    color = (100, 100, 100) if i % 2 == 0 else (80, 80, 80)
                    border_color = (255, 255, 255)
                border_width = 2
            
            pygame.draw.rect(self.screen, color, option_rect)
            pygame.draw.rect(self.screen, border_color, option_rect, border_width)
            
            if upgrade.get('is_golden', False):
                star_text = self.small_font.render("★", True, (255, 215, 0))
                self.screen.blit(star_text, (option_rect.x + 5, option_rect.y + 5))
            
            name_text = self.small_font.render(f"{i+1}. {upgrade['name']}", True, (255, 255, 255))
            desc_text = self.small_font.render(upgrade['description'], True, (200, 200, 200))
            
            name_x = option_rect.x + 25 if upgrade.get('is_golden', False) else option_rect.x + 10
            self.screen.blit(name_text, (name_x, option_rect.y + 5))
            self.screen.blit(desc_text, (option_rect.x + 10, option_rect.y + 30))
        
        hint_text = self.small_font.render("Pressione 1, 2 ou 3 para selecionar, ou clique em uma opção", True, (150, 150, 150))
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 150))
        self.screen.blit(hint_text, hint_rect)
    
    def _draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.big_font.render("FIM DE JOGO", True, (255, 0, 0))
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(game_over_text, game_over_rect)
        
        score_text = self.title_font.render(f"Pontuação Final: {self.score}", True, (255, 255, 255))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
        self.screen.blit(score_text, score_rect)
        
        if self.score >= self.high_score and self.high_score > 0:
            new_record_text = self.font.render("NOVO RECORDE!", True, (255, 215, 0))
            record_rect = new_record_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
            self.screen.blit(new_record_text, record_rect)
        
        wave_text = self.font.render(f"Ondas Sobrevividas: {self.wave_manager.get_current_wave() - 1}", True, (255, 255, 255))
        wave_rect = wave_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(wave_text, wave_rect)
        
        high_score_text = self.font.render(f"Recorde Pessoal: {self.high_score}", True, (255, 215, 0))
        high_rect = high_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(high_score_text, high_rect)
        
        restart_text = self.small_font.render("Pressione ESC para sair", True, (150, 150, 150))
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 140))
        self.screen.blit(restart_text, restart_rect)
    
    def _draw_menu(self):
        title_text = self.title_font.render("TOWER OF FUBA", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title_text, title_rect)
        
        y_start = 150
        line_spacing = 25
        current_y = y_start
        
        instructions_title = self.font.render("INSTRUÇÕES", True, (255, 215, 0))
        title_rect = instructions_title.get_rect(center=(SCREEN_WIDTH // 2, current_y))
        self.screen.blit(instructions_title, title_rect)
        current_y += line_spacing + 10
        
        instructions = [
            "• CLIQUE nos inimigos para causar dano",
            "• As armas atiram automaticamente nos inimigos",
            "• Após cada onda, escolha um upgrade (1, 2 ou 3)",
            "• A cada 5 ondas, aparecem cartas douradas especiais",
            "",
            "CONTROLES:",
            "• ESPAÇO - Iniciar jogo",
            "• 1/2/3 - Escolher upgrade",
            "• V - Abrir/fechar controle de volume",
            "• ↑/↓ ou +/- - Ajustar volume",
            "• ESC - Sair do jogo",
            "",
            f"Recorde Atual: {self.high_score} pontos"
        ]
        
        # Calcular altura total do texto para criar o fundo
        total_lines = len([i for i in instructions if i])  # Conta apenas linhas não vazias
        background_height = total_lines * line_spacing + 40
        background_y = y_start - 10
        background_rect = pygame.Rect(SCREEN_WIDTH // 2 - 400, background_y, 800, background_height)
        
        # Desenhar fundo preto semi-transparente
        overlay = pygame.Surface((background_rect.width, background_rect.height))
        overlay.set_alpha(220)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, background_rect)
        
        # Desenhar borda
        pygame.draw.rect(self.screen, (100, 100, 100), background_rect, 2)
        
        # Resetar current_y para desenhar o texto
        current_y = y_start + line_spacing + 10
        
        for instruction in instructions:
            if instruction.startswith("CONTROLES:"):
                color = (200, 200, 255)
                font = self.small_font
            elif instruction.startswith("•"):
                color = (200, 255, 200)
                font = self.small_font
            elif instruction.startswith("Recorde"):
                color = (255, 215, 0)
                font = self.small_font
            else:
                color = (150, 150, 150)
                font = self.small_font
            
            if instruction:
                text = font.render(instruction, True, color)
                text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, current_y))
                self.screen.blit(text, text_rect)
            current_y += line_spacing
        
        start_text = self.font.render("Pressione ESPAÇO para começar", True, (100, 255, 100))
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60))
        self.screen.blit(start_text, start_rect)
    
    def _draw_status_footer(self):
        footer_height = 100
        footer_y = SCREEN_HEIGHT - footer_height
        footer_rect = pygame.Rect(0, footer_y, SCREEN_WIDTH, footer_height)
        
        overlay = pygame.Surface((SCREEN_WIDTH, footer_height))
        overlay.set_alpha(240)
        overlay.fill((15, 15, 15))
        self.screen.blit(overlay, (0, footer_y))
        
        pygame.draw.line(self.screen, (70, 70, 70), (0, footer_y), (SCREEN_WIDTH, footer_y), 2)
        
        y_offset = footer_y + 8
        line_height = 18
        x_start = 15
        
        from utils.weapon_types import WEAPON_TYPES
        
        col_width = (SCREEN_WIDTH - 40) // 5
        spacing = 10
        
        col1_x = x_start
        col2_x = col1_x + col_width + spacing
        col3_x = col2_x + col_width + spacing
        col4_x = col3_x + col_width + spacing
        col5_x = col4_x + col_width + spacing
        
        weapon_names = []
        for weapon in self.weapons:
            weapon_data = WEAPON_TYPES.get(weapon.weapon_type, WEAPON_TYPES["rapid"])
            weapon_names.append(weapon_data["name"])
        
        if weapon_names:
            weapons_label = self.small_font.render("ARMAS", True, (150, 150, 150))
            self.screen.blit(weapons_label, (col1_x, y_offset))
            
            weapons_list = ', '.join(weapon_names)
            max_chars = 18
            if len(weapons_list) > max_chars:
                weapons_list = weapons_list[:max_chars-3] + "..."
            weapons_text = self.small_font.render(weapons_list, True, (255, 255, 255))
            self.screen.blit(weapons_text, (col1_x, y_offset + line_height))
            
            if any(w.double_shot for w in self.weapons):
                special_text = self.small_font.render("★ Duplo", True, (255, 215, 0))
                self.screen.blit(special_text, (col1_x, y_offset + line_height * 2))
        
        if self.weapons:
            avg_damage = sum(w.damage for w in self.weapons) / len(self.weapons)
            avg_fire_rate = sum(w.fire_rate for w in self.weapons) / len(self.weapons)
            avg_range = sum(w.range for w in self.weapons) / len(self.weapons)
            
            stats_label = self.small_font.render("ARMA", True, (150, 150, 150))
            self.screen.blit(stats_label, (col2_x, y_offset))
            
            damage_text = self.small_font.render(f"D: {avg_damage:.1f}", True, (255, 180, 180))
            self.screen.blit(damage_text, (col2_x, y_offset + line_height))
            
            fire_rate_text = self.small_font.render(f"V: {avg_fire_rate:.2f}s", True, (180, 255, 180))
            self.screen.blit(fire_rate_text, (col2_x, y_offset + line_height * 2))
            
            range_text = self.small_font.render(f"A: {avg_range:.0f}", True, (180, 180, 255))
            self.screen.blit(range_text, (col2_x, y_offset + line_height * 3))
        
        click_label = self.small_font.render("CLIQUE", True, (150, 150, 150))
        self.screen.blit(click_label, (col3_x, y_offset))
        
        click_dmg_text = self.small_font.render(f"D: {self.click_system.damage}", True, (255, 255, 180))
        self.screen.blit(click_dmg_text, (col3_x, y_offset + line_height))
        
        click_cd_text = self.small_font.render(f"CD: {self.click_system.cooldown:.2f}s", True, (255, 255, 180))
        self.screen.blit(click_cd_text, (col3_x, y_offset + line_height * 2))
        
        click_range_text = self.small_font.render(f"A: {self.click_system.range}px", True, (255, 255, 180))
        self.screen.blit(click_range_text, (col3_x, y_offset + line_height * 3))
        
        hp_label = self.small_font.render("BOLO", True, (150, 150, 150))
        self.screen.blit(hp_label, (col4_x, y_offset))
        
        hp_text = self.small_font.render(f"{self.cake.hp}/{self.cake.max_hp}", True, (180, 255, 180))
        self.screen.blit(hp_text, (col4_x, y_offset + line_height))
        
        hp_percent = int((self.cake.hp / self.cake.max_hp) * 100) if self.cake.max_hp > 0 else 0
        hp_percent_text = self.small_font.render(f"{hp_percent}%", True, (180, 255, 180))
        self.screen.blit(hp_percent_text, (col4_x, y_offset + line_height * 2))
        
        wave_label = self.small_font.render("ONDA", True, (150, 150, 150))
        self.screen.blit(wave_label, (col5_x, y_offset))
        
        wave_text = self.small_font.render(f"{self.wave_manager.get_current_wave()}", True, (255, 255, 255))
        self.screen.blit(wave_text, (col5_x, y_offset + line_height))
        
        score_label = self.small_font.render("PONTOS", True, (150, 150, 150))
        self.screen.blit(score_label, (col5_x, y_offset + line_height * 2))
        
        score_text = self.small_font.render(f"{self.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (col5_x, y_offset + line_height * 3))
        
        volume_label = self.small_font.render("VOLUME", True, (150, 150, 150))
        self.screen.blit(volume_label, (col5_x, y_offset + line_height * 4))
        
        volume_percent = int(self.audio_manager.get_volume() * 100)
        volume_text = self.small_font.render(f"{volume_percent}%", True, (255, 255, 255))
        self.screen.blit(volume_text, (col5_x, y_offset + line_height * 5))
        
        volume_bar_width = 80
        volume_bar_height = 6
        volume_bar_x = col5_x
        volume_bar_y = y_offset + line_height * 6
        volume_fill_width = int(volume_bar_width * self.audio_manager.get_volume())
        
        pygame.draw.rect(self.screen, (50, 50, 50), (volume_bar_x, volume_bar_y, volume_bar_width, volume_bar_height))
        pygame.draw.rect(self.screen, (100, 200, 100), (volume_bar_x, volume_bar_y, volume_fill_width, volume_bar_height))
    
    def _draw_volume_control(self):
        control_width = 300
        control_height = 100
        control_x = SCREEN_WIDTH // 2 - control_width // 2
        control_y = SCREEN_HEIGHT // 2 - control_height // 2
        
        overlay = pygame.Surface((control_width, control_height))
        overlay.set_alpha(240)
        overlay.fill((30, 30, 30))
        self.screen.blit(overlay, (control_x, control_y))
        
        pygame.draw.rect(self.screen, (100, 100, 100), (control_x, control_y, control_width, control_height), 3)
        
        title_text = self.small_font.render("Controle de Volume", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(control_x + control_width // 2, control_y + 15))
        self.screen.blit(title_text, title_rect)
        
        bar_width = 250
        bar_height = 20
        bar_x = control_x + (control_width - bar_width) // 2
        bar_y = control_y + 45
        
        pygame.draw.rect(self.screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(self.screen, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height), 2)
        
        fill_width = int(bar_width * self.audio_manager.volume)
        pygame.draw.rect(self.screen, (100, 200, 255), (bar_x, bar_y, fill_width, bar_height))
        
        volume_text = self.small_font.render(f"{int(self.audio_manager.volume * 100)}%", True, (255, 255, 255))
        volume_rect = volume_text.get_rect(center=(control_x + control_width // 2, bar_y + bar_height + 15))
        self.screen.blit(volume_text, volume_rect)
        
        hint_text = self.small_font.render("↑/↓ ou +/- para ajustar | ESC para fechar", True, (150, 150, 150))
        hint_rect = hint_text.get_rect(center=(control_x + control_width // 2, control_y + control_height - 10))
        self.screen.blit(hint_text, hint_rect)
    
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            
            self.handle_events()
            
            if self.game_state == "menu":
                keys = pygame.key.get_pressed()
                if keys[pygame.K_SPACE]:
                    self.dead_bodies.clear()
                    self.game_state = "playing"
                    self.wave_manager.start_wave()
            
            self.update(dt)
            self.draw()
        
        pygame.quit()
        sys.exit()

