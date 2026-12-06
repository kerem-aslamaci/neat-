WIDTH, HEIGHT = 960, 540
FPS = 60
DT = 1 / 60  # fizik için sabit zaman adımı (saniye)
TITLE = "Flappy NEAT Benchmark"
# Kuş Fiziği Sabitleri (Kişi 2)
BIRD_X = 180
BIRD_START_Y = HEIGHT / 2
GRAVITY = 1400.0         # piksel / sn^2
FLAP_VELOCITY = -450.0   # piksel / sn
MAX_FALL_SPEED = 650.0   # piksel / sn
# Engel / Boru Sabitleri (Kişi 3)
PIPE_WIDTH = 70
PIPE_GAP = 150
PIPE_SPEED = 240.0
PIPE_SPAWN_INTERVAL = 1.6
PIPE_MIN_MARGIN = 60
BIRD_RADIUS = 16
# Çarpışma / Sınır Sabitleri (Kişi 4)
CEILING_Y = 0
GROUND_HEIGHT = 0