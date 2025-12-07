import pygame
import os

class AudioManager:
    def __init__(self):
        self.sounds = {}
        self.volume = 0.7
        self.assets_dir = "assets"
        self._load_sounds()
    
    def _load_sounds(self):
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            
            sound_files = {
                "enemy_death": "enemy_death.mp3",
                "game_over": "game_over.mp3",
                "fast_gun": "fast_gun.mp3",
                "heavy_gun": "heavy_gun.mp3",
                "sniper": "sniper.mp3",
                "normal_gun": "normal_gun.mp3"
            }
            
            for sound_name, filename in sound_files.items():
                sound_path = os.path.join(self.assets_dir, filename)
                if os.path.exists(sound_path):
                    try:
                        self.sounds[sound_name] = pygame.mixer.Sound(sound_path)
                        self.sounds[sound_name].set_volume(self.volume)
                    except Exception as e:
                        print(f"Erro ao carregar som {sound_name}: {e}")
        except Exception as e:
            print(f"Erro ao inicializar mixer: {e}")
    
    def set_volume(self, volume):
        self.volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            sound.set_volume(self.volume)
    
    def play_sound(self, sound_name):
        if sound_name in self.sounds:
            try:
                self.sounds[sound_name].play()
            except Exception as e:
                pass
    
    def get_volume(self):
        return self.volume
    
    def stop_all(self):
        pygame.mixer.stop()

