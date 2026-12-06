import pygame
from settings import WIDTH, HEIGHT, FPS, DT, TITLE


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False

    def update(self, dt):
        pass  # fizik (yerçekimi/zıplama) buraya bağlanacak

    def draw(self):
        self.screen.fill((30, 30, 40))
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