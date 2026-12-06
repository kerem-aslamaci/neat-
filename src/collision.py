import pygame

try:
    from settings import HEIGHT, BIRD_RADIUS, CEILING_Y, GROUND_HEIGHT
except ImportError:
    from src.settings import HEIGHT, BIRD_RADIUS, CEILING_Y, GROUND_HEIGHT


def check_boundary_collision(
    bird_y: float,
    radius: float = BIRD_RADIUS,
    screen_height: int = HEIGHT,
    ground_height: int = GROUND_HEIGHT,
    ceiling_y: int = CEILING_Y,
) -> bool:
    """Kuşun tavan veya zeminle çarpışıp çarpışmadığını kontrol eder."""
    hit_ceiling = (bird_y - radius) <= ceiling_y
    hit_ground = (bird_y + radius) >= (screen_height - ground_height)
    return hit_ceiling or hit_ground


def _circle_intersects_rect(
    cx: float, cy: float, radius: float, rect: pygame.Rect
) -> bool:
    """Daire (kuş) ile dikdörtgen (boru) arasında hassas çarpışma kontrolü."""
    closest_x = max(rect.left, min(cx, rect.right))
    closest_y = max(rect.top, min(cy, rect.bottom))
    dx = cx - closest_x
    dy = cy - closest_y
    return (dx * dx + dy * dy) <= (radius * radius)


def check_pipe_collision(
    bird_x: float,
    bird_y: float,
    pipes: list,
    radius: float = BIRD_RADIUS,
) -> bool:
    """Kuşun aktif borulardan herhangi biriyle çarpışıp çarpışmadığını kontrol eder."""
    for pipe in pipes:
        top_rect, bottom_rect = pipe.get_rects()
        if _circle_intersects_rect(bird_x, bird_y, radius, top_rect) or _circle_intersects_rect(
            bird_x, bird_y, radius, bottom_rect
        ):
            return True
    return False


def check_collision(
    bird_x: float,
    bird_y: float,
    pipes: list,
    radius: float = BIRD_RADIUS,
) -> bool:
    """Tüm çarpışma kontrollerini (tavan, zemin ve borular) tek noktada birleştirir."""
    return check_boundary_collision(bird_y, radius) or check_pipe_collision(
        bird_x, bird_y, pipes, radius
    )