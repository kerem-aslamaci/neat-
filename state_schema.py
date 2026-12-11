from typing import TypedDict


class RawObservation(TypedDict):
    bird_y: float
    bird_vy: float
    dist_to_pipe_x: float
    dist_to_gap_y: float


class StepInfo(TypedDict):
    score: int
    step_count: int


def create_raw_observation(
    bird_y: float,
    bird_vy: float,
    dist_to_pipe_x: float,
    dist_to_gap_y: float,
) -> RawObservation:
    """4 temel veriyi standart sözlük formatına çevirir."""
    return {
        "bird_y": float(bird_y),
        "bird_vy": float(bird_vy),
        "dist_to_pipe_x": float(dist_to_pipe_x),
        "dist_to_gap_y": float(dist_to_gap_y),
    }
