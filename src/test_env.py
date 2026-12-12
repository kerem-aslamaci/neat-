"""FlapEnv arayüz testi. Repo kökünden çalıştırın:  python -m src.test_env"""
import math
import random
import sys

from src.flap_env import FlapEnv

KEYS = {"bird_y", "bird_vy", "dist_to_pipe_x", "dist_to_gap_y"}


def check_obs(obs):
    assert set(obs) == KEYS, f"Anahtarlar hatalı: {obs}"
    for k, v in obs.items():
        assert isinstance(v, float), f"{k} float değil: {v!r}"
        assert math.isfinite(v), f"{k} NaN/sonsuz: {v!r}"
    assert obs["dist_to_pipe_x"] >= 0, f"Negatif yatay mesafe: {obs}"


def run_episodes(env, episodes, agent_seed):
    agent = random.Random(agent_seed)  # ajanın rastgeleliği ortamınkinden ayrı
    results = []
    for _ in range(episodes):
        obs = env.reset()
        check_obs(obs)
        assert env.step_count == 0 and env.score == 0, "reset() durumu temizlemedi"
        done = False
        while not done:
            obs, done, info = env.step(agent.choice([0, 1]))
            check_obs(obs)
            assert isinstance(done, bool)
            assert set(info) == {"score", "step_count"}
        results.append((info["score"], info["step_count"]))
    return results


def test_headless():
    env = FlapEnv(render=False, seed=0)
    res = run_episodes(env, 300, agent_seed=1)
    scores = [s for s, _ in res]
    steps = [n for _, n in res]
    print(f"[hızlı mod] 300 bölüm OK | ort. skor={sum(scores)/300:.2f} "
          f"max skor={max(scores)} | ort. adım={sum(steps)/300:.1f}")


def test_reproducible():
    a = run_episodes(FlapEnv(seed=42), 20, agent_seed=7)
    b = run_episodes(FlapEnv(seed=42), 20, agent_seed=7)
    assert a == b, "Aynı seed farklı sonuç verdi!"
    print("[seed] aynı seed -> birebir aynı sonuçlar OK")


def test_target_pipe_on_crash():
    """Kuş bir boruya çarptıysa, gözlemdeki hedef boru o boru olmalı."""
    from src.collision import check_pipe_collision

    env = FlapEnv(seed=1)
    for ep in range(300):
        obs = env.reset()
        agent = random.Random(ep)
        done = False
        while not done:
            a = 1 if (obs["dist_to_gap_y"] > agent.uniform(-20, 40) and obs["bird_vy"] > 0) else 0
            obs, done, info = env.step(a)
        target = env._next_pipe()
        others = [p for p in env.pipe_manager.pipes if p is not target]
        assert not check_pipe_collision(env.bird.x, env.bird.y, others), \
            f"Bölüm {ep}: kuş, gözlemin göstermediği bir boruya çarptı"
    print("[hedef boru] çarpılan boru her zaman gözlemdeki boru OK")


def test_invalid_actions():
    env = FlapEnv(seed=0)
    try:
        env.step(0)
        raise AssertionError("reset() olmadan step() kabul edildi")
    except RuntimeError:
        pass
    env.reset()
    for bad in [2, -1, "1", "zıpla", None, 0.5, [1]]:
        try:
            env.step(bad)
            raise AssertionError(f"Geçersiz eylem kabul edildi: {bad!r}")
        except ValueError:
            pass
    env.step(True)  # bool True == 1, kabul edilir
    print("[eylem] geçersiz eylemler reddedildi OK")


def test_render(episodes=2):
    env = FlapEnv(render=True, seed=0)
    res = run_episodes(env, episodes, agent_seed=1)
    env.close()
    print(f"[görsel mod] {episodes} bölüm OK | sonuçlar={res}")


if __name__ == "__main__":
    test_invalid_actions()
    test_reproducible()
    test_headless()
    test_target_pipe_on_crash()
    if "--no-render" not in sys.argv:
        test_render()
    print("TÜM TESTLER GEÇTİ")
