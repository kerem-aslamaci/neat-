from __future__ import annotations

import random
from typing import Optional

from src.bird import Bird
from src.collision import check_collision
from src.pipe import PipeManager
from src.settings import BIRD_RADIUS, BIRD_X, FPS
from src.state_schema import RawObservation, StepInfo, create_raw_observation


class FlapEnv:
    def __init__(self, seed: Optional[int] = None, render: bool = False) -> None:
        self._rng = random.Random(seed)
        self.render_mode = render
        self.bird = Bird()
        self.pipe_manager = PipeManager()
        self.score: int = 0
        self.step_count: int = 0
        self.done: bool = True

    def seed(self, seed: Optional[int] = None) -> None:
        self._rng = random.Random(seed)

    def _next_pipe(self):
        return self.pipe_manager.get_next_pipe(
            bird_x=BIRD_X,
            bird_radius=BIRD_RADIUS,
        )

    def close(self) -> None:
        pass

    def _get_observation(self) -> RawObservation:
        dist_to_pipe_x, dist_to_gap_y, _ = self.pipe_manager.get_target_distances(
            bird_x=BIRD_X,
            bird_y=self.bird.y,
            bird_radius=BIRD_RADIUS,
        )
        return create_raw_observation(
            bird_y=float(self.bird.y),
            bird_vy=float(self.bird.vy),
            dist_to_pipe_x=dist_to_pipe_x,
            dist_to_gap_y=dist_to_gap_y,
        )

    def _build_info(self) -> StepInfo:
        return {"score": self.score, "step_count": self.step_count}

    def reset(self, seed: Optional[int] = None) -> RawObservation:
        if seed is not None:
            self.seed(seed)

        self.bird = Bird()
        self.pipe_manager.reset(spawn_initial=True, rng=self._rng)
        self.score = 0
        self.step_count = 0
        self.done = False
        return self._get_observation()

    def step(self, action: int) -> tuple[RawObservation, bool, StepInfo]:
        if action not in (0, 1):
            raise ValueError(f"Gecersiz eylem: {action}. Sadece 0 veya 1 olabilir.")

        if self.done:
            raise RuntimeError("Oyun bitti. Yeni bolum icin reset() cagrilmalidir.")

        dt = 1.0 / FPS

        if action == 1:
            self.bird.flap()

        self.bird.update(dt)
        passed = self.pipe_manager.update(dt=dt, bird_x=BIRD_X)
        self.step_count += 1

        collided = check_collision(
            bird_x=BIRD_X,
            bird_y=self.bird.y,
            pipes=self.pipe_manager.pipes,
            radius=BIRD_RADIUS,
        )

        if collided:
            self.done = True
        elif passed:
            self.score += 1

        return self._get_observation(), self.done, self._build_info()