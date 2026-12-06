from src.settings import (
    HEIGHT,
    BIRD_X,
    BIRD_START_Y,
    GRAVITY,
    FLAP_VELOCITY,
    MAX_FALL_SPEED,
)


class Bird:
    def __init__(self, x: float = BIRD_X, y: float = BIRD_START_Y):
        self.x = float(x)
        self.y = float(y)
        self.vy = 0.0

    def flap(self) -> None:
        self.vy = FLAP_VELOCITY

    def act(self, action: int) -> None:
        """
        Ayrık eylem tepkisi:
        0 -> düşüşe devam et
        1 -> zıpla
        """
        if action == 1:
            self.flap()

    def update(self, dt: float) -> None:
        self.vy += GRAVITY * dt
        if self.vy > MAX_FALL_SPEED:
            self.vy = MAX_FALL_SPEED
        self.y += self.vy * dt

    def get_state(self) -> tuple[float, float]:
        """
        NEAT ajanı için [0.0, 1.0] aralığında normalize edilmiş
        (dikey_konum, dikey_hız) döndürür.
        """
        norm_y = max(0.0, min(1.0, self.y / HEIGHT))
        norm_vy = (self.vy - FLAP_VELOCITY) / (MAX_FALL_SPEED - FLAP_VELOCITY)
        norm_vy = max(0.0, min(1.0, norm_vy))
        return (norm_y, norm_vy)
