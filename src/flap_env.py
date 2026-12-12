"""Ajan ve test kodlarının simülasyonla konuştuğu tek arayüz: reset() / step(action).

Kullanım (repo kökünden):
    from src.flap_env import FlapEnv
    env = FlapEnv(render=False, seed=0)
    obs = env.reset()
    obs, done, info = env.step(1)   # 0 = düşüşe devam, 1 = zıpla
"""
import random

from src.settings import WIDTH, HEIGHT, FPS, DT, TITLE, BIRD_RADIUS
from src.bird import Bird
from src.pipe import PipeManager
from src.state_schema import create_raw_observation, RawObservation, StepInfo

ACTION_NOOP = 0  # düşüşe devam et
ACTION_FLAP = 1  # zıpla
VALID_ACTIONS = (ACTION_NOOP, ACTION_FLAP)
MAX_SCORE = 500  # bölüm başına engel üst sınırı (proje tasarımı)


class FlapEnv:
    def __init__(self, render: bool = False, seed=None):
        self.render_mode = bool(render)
        self.rng = random.Random(seed)
        self.done = True  # reset() çağrılmadan step() yapılamaz
        self.screen = None
        self.clock = None
        self.font = None
        if self.render_mode:
            import pygame

            pygame.init()
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
            pygame.display.set_caption(TITLE)
            self.clock = pygame.time.Clock()
            self.font = pygame.font.SysFont("Arial", 28, bold=True)

    # ------------------------------------------------------------------ arayüz
    def reset(self, seed=None) -> RawObservation:
        """Bölümü temiz başlangıç durumuna getirir ve ilk ham gözlemi döndürür."""
        if seed is not None:
            self.rng.seed(seed)
        self.bird = Bird()  # BIRD_X, BIRD_START_Y, vy = 0
        self.pipe_manager = PipeManager(rng=self.rng)
        self.pipe_manager.reset()
        self.score = 0
        self.step_count = 0
        self.done = False
        if self.render_mode:
            self.render()
        return self._get_obs()

    def step(self, action):
        """Eylemi uygular, fiziği bir DT ilerletir. Döner: (obs, done, info)."""
        if self.done:
            raise RuntimeError("Bölüm bitti ya da başlamadı: önce reset() çağırın.")
        action = self._validate_action(action)

        # Sıra game.py ile aynı: eylem -> kuş fiziği -> borular/skor -> çarpışma
        self.bird.act(action)
        self.bird.update(DT)
        self.pipe_manager.update(DT, self.bird.x)
        self.score = self.pipe_manager.score
        self.step_count += 1

        crashed = self.pipe_manager.check_collision(self.bird.x, self.bird.y)
        self.done = bool(crashed or self.score >= MAX_SCORE)

        if self.render_mode:
            self.render()

        info: StepInfo = {"score": int(self.score), "step_count": int(self.step_count)}
        return self._get_obs(), self.done, info

    def close(self) -> None:
        if self.render_mode:
            import pygame

            pygame.quit()

    # ------------------------------------------------------------- yardımcılar
    @staticmethod
    def _validate_action(action) -> int:
        """Sadece 0 ve 1 kabul edilir (numpy tamsayıları dahil). Diğerleri ValueError."""
        try:
            a = int(action)
        except (TypeError, ValueError):
            raise ValueError(f"Geçersiz eylem: {action!r}. 0 veya 1 olmalı.") from None
        if a not in VALID_ACTIONS or a != action:
            raise ValueError(f"Geçersiz eylem: {action!r}. 0 veya 1 olmalı.")
        return a

    def _next_pipe(self):
        """Sıradaki engel: kuşun gövdesinin (yarıçap dahil) henüz tamamen terk etmediği ilk boru.

        GEÇİCİ: Kişi 3 bu hafta kendi fonksiyonunu yazınca bu metod onu çağıracak.
        Not: Skor, kuşun MERKEZİ borunun sağ kenarını geçince artar; ama kuşun arka yarısı
        hâlâ borunun üstünde olabilir ve çarpabilir. Bu yüzden hedef, kuş boruyu
        tamamen terk edene kadar değişmez.
        """
        for pipe in self.pipe_manager.pipes:
            if (pipe.x + pipe.width) + BIRD_RADIUS >= self.bird.x:
                return pipe
        return None

    def _get_obs(self) -> RawObservation:
        pipe = self._next_pipe()
        if pipe is None:  # güvenlik: normalde reset ilk boruyu hemen üretir
            dist_x, gap_center_y = float(WIDTH), HEIGHT / 2
        else:
            # kuşun boruyu tamamen terk etmesine kalan yatay mesafe (>= 0)
            dist_x = (pipe.x + pipe.width + BIRD_RADIUS) - self.bird.x
            gap_center_y = (pipe.gap_top + pipe.gap_bottom) / 2
        return create_raw_observation(
            bird_y=self.bird.y,
            bird_vy=self.bird.vy,
            dist_to_pipe_x=dist_x,
            dist_to_gap_y=self.bird.y - gap_center_y,  # şema: bird_y - gap_center_y
        )

    def render(self) -> None:
        import pygame

        for event in pygame.event.get():  # pencere "yanıt vermiyor" olmasın
            if event.type == pygame.QUIT:
                self.close()
                raise SystemExit("Pencere kapatıldı.")
        self.screen.fill((30, 30, 40))
        self.pipe_manager.draw(self.screen)
        pygame.draw.circle(
            self.screen, (241, 196, 15), (int(self.bird.x), int(self.bird.y)), BIRD_RADIUS
        )
        text = self.font.render(f"Skor: {self.score}", True, (255, 255, 255))
        self.screen.blit(text, (20, 20))
        pygame.display.flip()
        self.clock.tick(FPS)  # sadece görsel modda gerçek zamana yavaşlat
