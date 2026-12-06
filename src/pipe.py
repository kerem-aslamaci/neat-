import random
import pygame

try:
    from settings import (
        WIDTH,
        HEIGHT,
        PIPE_WIDTH,
        PIPE_GAP,
        PIPE_SPEED,
        PIPE_SPAWN_INTERVAL,
        PIPE_MIN_MARGIN,
        BIRD_RADIUS,
    )
except ImportError:
    from src.settings import (
        WIDTH,
        HEIGHT,
        PIPE_WIDTH,
        PIPE_GAP,
        PIPE_SPEED,
        PIPE_SPAWN_INTERVAL,
        PIPE_MIN_MARGIN,
        BIRD_RADIUS,
    )


class Pipe:
    def __init__(
        self,
        x: float,
        gap_size: float = PIPE_GAP,
        width: float = PIPE_WIDTH,
        speed: float = PIPE_SPEED,
    ):
        self.x = float(x)
        self.width = float(width)
        self.gap_size = float(gap_size)
        self.speed = float(speed)
        self.passed = False  # Kuş bu boruyu geçip skor aldı mı?

        # Üst ve alt borunun en az PIPE_MIN_MARGIN kadar görünmesini garantiliyoruz
        min_gap_y = PIPE_MIN_MARGIN
        max_gap_y = HEIGHT - self.gap_size - PIPE_MIN_MARGIN
        self.gap_top = float(random.randint(int(min_gap_y), int(max_gap_y)))
        self.gap_bottom = self.gap_top + self.gap_size

    def update(self, dt: float) -> None:
        """Boruyu sabit zaman adımı (dt) ile sola kaydırır."""
        self.x -= self.speed * dt

    def get_rects(self) -> tuple[pygame.Rect, pygame.Rect]:
        """Çarpışma ve çizim için üst ve alt boru dikdörtgenlerini döndürür."""
        top_rect = pygame.Rect(int(self.x), 0, int(self.width), int(self.gap_top))
        bottom_rect = pygame.Rect(
            int(self.x),
            int(self.gap_bottom),
            int(self.width),
            int(HEIGHT - self.gap_bottom),
        )
        return top_rect, bottom_rect

    def draw(self, screen: pygame.Surface) -> None:
        """Üst ve alt boruyu ekrana çizer."""
        top_rect, bottom_rect = self.get_rects()
        pipe_color = (46, 204, 113)
        border_color = (39, 174, 96)

        pygame.draw.rect(screen, pipe_color, top_rect)
        pygame.draw.rect(screen, border_color, top_rect, 2)

        pygame.draw.rect(screen, pipe_color, bottom_rect)
        pygame.draw.rect(screen, border_color, bottom_rect, 2)

    def is_off_screen(self) -> bool:
        """Boru tamamen ekranın solundan çıktı mı?"""
        return (self.x + self.width) < 0


class PipeManager:
    def __init__(
        self,
        pipe_gap: float = PIPE_GAP,
        pipe_speed: float = PIPE_SPEED,
        spawn_interval: float = PIPE_SPAWN_INTERVAL,
    ):
        self.pipe_gap = float(pipe_gap)
        self.pipe_speed = float(pipe_speed)
        self.spawn_interval = float(spawn_interval)

        self.pipes: list[Pipe] = []
        self.score: int = 0
        self.spawn_timer: float = 0.0

    def reset(self) -> None:
        """Bölüm başında boru listesini, zamanlayıcıyı ve skoru sıfırlar."""
        self.pipes.clear()
        self.score = 0
        self.spawn_timer = 0.0
        # İlk boruyu ekranın sağ kenarından başlatıyoruz
        self.spawn_pipe(WIDTH + 50.0)

    def spawn_pipe(self, x_pos: float = WIDTH) -> None:
        """Belirtilen X konumunda yeni bir engel çifti üretir."""
        new_pipe = Pipe(
            x=x_pos,
            gap_size=self.pipe_gap,
            speed=self.pipe_speed,
        )
        self.pipes.append(new_pipe)

    def update(self, dt: float, bird_x: float) -> None:
        """
        1. Boruları sola kaydırır.
        2. Kuş boruyu geçtiyse skoru 1 artırır.
        3. Süre dolduğunda yeni boru üretir.
        4. Ekran dışına çıkan boruları bellekten temizler.
        """
        for pipe in self.pipes:
            pipe.update(dt)

            # Skor tetikleyicisi: Borunun sağ kenarı kuşun X merkezini geçtiyse
            if not pipe.passed and (pipe.x + pipe.width) < bird_x:
                pipe.passed = True
                self.score += 1

        # Yeni boru üretim zamanlayıcısı (saniye bazlı)
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer -= self.spawn_interval
            self.spawn_pipe(WIDTH)

        # Ekran dışına çıkan engellerin temizlenmesi
        self.pipes = [pipe for pipe in self.pipes if not pipe.is_off_screen()]

    def draw(self, screen: pygame.Surface) -> None:
        """Aktif tüm boruları ekrana çizer."""
        for pipe in self.pipes:
            pipe.draw(screen)

    def check_collision(self, bird_x: float, bird_y: float, radius: float = BIRD_RADIUS) -> bool:
        """
        Bölüm sonu tetikleyicisi:
        Kuş tavana, zemine veya borulardan birine çarptı mı?
        """
        # 1. Tavan ve zemin kontrolü
        if (bird_y - radius) <= 0 or (bird_y + radius) >= HEIGHT:
            return True

        # 2. Kuşun çarpışma kutusu (Bird sınıfı sadece x, y tuttuğu için burada oluşturuyoruz)
        bird_rect = pygame.Rect(
            int(bird_x - radius),
            int(bird_y - radius),
            int(radius * 2),
            int(radius * 2),
        )

        # 3. Borularla çarpışma kontrolü
        for pipe in self.pipes:
            top_rect, bottom_rect = pipe.get_rects()
            if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect):
                return True

        return False