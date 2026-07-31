"""Train a small PPO agent to navigate menu / guarded challenge binaries."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from abva.rl.env import BinaryIOEnv

logger = logging.getLogger(__name__)


def train_menu_agent(
    binary_path: str | Path,
    total_timesteps: int = 5_000,
    model_dir: str | Path = "models",
    seed: int = 42,
    seeds: list[int] | None = None,
) -> Path:
    """Train PPO on BinaryIOEnv and save the model + metrics JSON."""
    from stable_baselines3 import PPO

    binary_path = Path(binary_path).resolve()
    model_dir = Path(model_dir)
    model_dir.mkdir(parents=True, exist_ok=True)

    seed_list = seeds or [seed]
    metrics: dict = {"seeds": [], "timesteps": total_timesteps, "binary": str(binary_path)}

    last_out = model_dir / f"ppo_{binary_path.parent.name}.zip"
    for s in seed_list:
        env = BinaryIOEnv(
            binary_path,
            log_episodes=True,
            log_path=model_dir / f"episodes_{binary_path.parent.name}_s{s}.json",
        )
        logger.info(
            "Training PPO on %s (seed=%s, timesteps=%d)",
            binary_path,
            s,
            total_timesteps,
        )
        model = PPO(
            "MlpPolicy",
            env,
            verbose=0,
            seed=s,
            n_steps=256,
            batch_size=64,
            learning_rate=3e-4,
        )
        model.learn(total_timesteps=total_timesteps)
        out = model_dir / f"ppo_{binary_path.parent.name}_s{s}.zip"
        model.save(str(out.with_suffix("")))
        env.close()
        metrics["seeds"].append({"seed": s, "model": str(out)})
        last_out = out

    # Canonical alias without seed suffix for pipeline
    canonical = model_dir / f"ppo_{binary_path.parent.name}.zip"
    if last_out != canonical and last_out.exists():
        canonical.write_bytes(last_out.read_bytes())

    metrics_path = model_dir / f"metrics_{binary_path.parent.name}.json"
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    logger.info("Saved RL model to %s", last_out)
    return canonical if canonical.exists() else last_out


def rollout_policy(
    binary_path: str | Path,
    model_path: str | Path,
    max_steps: int = 16,
) -> bytes:
    """Run a trained policy and return the concatenated stdin transcript."""
    from stable_baselines3 import PPO

    env = BinaryIOEnv(binary_path, max_steps=max_steps)
    model = PPO.load(str(model_path))
    obs, _ = env.reset()
    transcript = bytearray()
    for _ in range(max_steps):
        action, _ = model.predict(obs, deterministic=False)
        token = env.vocab[int(action) % len(env.vocab)].encode()
        transcript.extend(token)
        obs, _, terminated, truncated, _ = env.step(int(action))
        if terminated or truncated:
            break
    env.close()
    return bytes(transcript)
