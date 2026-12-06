import pygame
from settings import WIDTH, HEIGHT, FPS, DT, TITLE
from settings import BIRD_RADIUS
from bird import Bird
from pipe import PipeManager

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.font = pygame.font.SysFont("Arial", 28, bold=True)
        self.bird = Bird()
        self.pipe_manager = PipeManager()
        self.pipe_manager.reset()
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    self.bird.act(1)

    def update(self, dt):
        self.bird.update(dt)
        self.pipe_manager.update(dt, self.bird.x)
        if self.pipe_manager.check_collision(self.bird.x, self.bird.y):
            self.bird = Bird()
            self.pipe_manager.reset()

    def draw(self):
        self.screen.fill((30, 30, 40))
        self.pipe_manager.draw(self.screen)
        pygame.draw.circle(self.screen, (241, 196, 15), (int(self.bird.x), int(self.bird.y)), BIRD_RADIUS)
        score_surface = self.font.render(f"Skor: {self.pipe_manager.score}", True, (255, 255, 255))
        self.screen.blit(score_surface, (20, 20))
        pygame.display.flip()

    def run(self):
        accumulator = 0.0
        while self.running:
            frame_time = self.clock.tick(FPS) / 1000
            accumulator += min(frame_time, 0.25)  # takılmada döngü şişmesin

            self.handle_events()
            while accumulator >= DT:
                self.update(DT)
                accumulator -= DT
            self.draw()
        pygame.quit()