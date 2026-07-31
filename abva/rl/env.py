"""Gymnasium environment wrapping a challenge binary's stdin/stdout.

The agent learns to send menu choices / short tokens to reach a vulnerable
state. Rewards crash or marker strings — never builds exploit payloads.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from abva.rl.curriculum import reward_for_transcript, stages_for

BASE_VOCAB = [
    "0\n",
    "1\n",
    "2\n",
    "3\n",
    "4\n",
    "5\n",
    "OPEN\n",
    "SESAME\n",
    "A" * 16 + "\n",
    "B" * 64 + "\n",
    "C" * 80 + "\n",
    "M" * 64 + "\n",
    "H" * 64 + "\n",
    "%x\n",
    "quit\n",
    "\n",
]


def build_vocab(binary_path: str | Path) -> list[str]:
    vocab = list(BASE_VOCAB)
    for stage in stages_for(binary_path):
        for token in stage.vocab_extra:
            if token not in vocab:
                vocab.append(token)
    return vocab


# Back-compat alias
ACTION_VOCAB = BASE_VOCAB


class BinaryIOEnv(gym.Env):
    """Send vocabulary tokens to a binary; observe stdout hash features."""

    metadata = {"render_modes": []}

    def __init__(
        self,
        binary_path: str | Path,
        max_steps: int = 16,
        timeout_sec: float = 1.0,
        crash_reward: float = 10.0,
        marker: bytes = b"VULN",
        log_episodes: bool = False,
        log_path: str | Path | None = None,
    ) -> None:
        super().__init__()
        self.binary_path = Path(binary_path).resolve()
        self.max_steps = max_steps
        self.timeout_sec = timeout_sec
        self.crash_reward = crash_reward
        self.marker = marker
        self.log_episodes = log_episodes
        self.log_path = Path(log_path) if log_path else None
        self.vocab = build_vocab(self.binary_path)

        self.action_space = spaces.Discrete(len(self.vocab))
        self.observation_space = spaces.Box(
            low=0.0, high=1.0, shape=(5,), dtype=np.float32
        )

        self._proc: subprocess.Popen[bytes] | None = None
        self._step_count = 0
        self._transcript = bytearray()
        self._last_rc = 0.0
        self._episode_log: list[dict[str, Any]] = []

    def _terminate_proc(self) -> None:
        if self._proc and self._proc.poll() is None:
            self._proc.kill()
            try:
                self._proc.wait(timeout=1)
            except subprocess.TimeoutExpired:
                pass
        self._proc = None

    def _obs(self, stdout_chunk: bytes = b"") -> np.ndarray:
        self._transcript.extend(stdout_chunk)
        marker_seen = 1.0 if self.marker in self._transcript else 0.0
        length = min(len(self._transcript), 4096) / 4096.0
        if self._transcript:
            arr = np.frombuffer(bytes(self._transcript[-512:]), dtype=np.uint8)
            probs = np.bincount(arr, minlength=256).astype(np.float64)
            probs = probs / probs.sum()
            ent = float(-(probs[probs > 0] * np.log2(probs[probs > 0])).sum() / 8.0)
        else:
            ent = 0.0
        return np.array(
            [
                self._step_count / max(self.max_steps, 1),
                length,
                marker_seen,
                self._last_rc,
                ent,
            ],
            dtype=np.float32,
        )

    def reset(
        self, *, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> tuple[np.ndarray, dict[str, Any]]:
        super().reset(seed=seed)
        self._terminate_proc()
        self._step_count = 0
        self._transcript = bytearray()
        self._last_rc = 0.0

        try:
            self._proc = subprocess.Popen(
                [str(self.binary_path)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                cwd=str(self.binary_path.parent),
            )
        except OSError as exc:
            return self._obs(), {"error": str(exc)}

        return self._obs(), {}

    def step(self, action: int) -> tuple[np.ndarray, float, bool, bool, dict[str, Any]]:
        self._step_count += 1
        token = self.vocab[int(action) % len(self.vocab)].encode()
        reward = -0.05
        terminated = False
        truncated = False
        info: dict[str, Any] = {"token": token.decode(errors="replace")}
        chunk = b""

        if self._proc is None or self._proc.stdin is None:
            truncated = True
            return self._obs(), -1.0, True, False, {"error": "no process"}

        try:
            self._proc.stdin.write(token)
            self._proc.stdin.flush()
            self._proc.wait(timeout=0.05)
        except subprocess.TimeoutExpired:
            pass
        except BrokenPipeError:
            terminated = True

        if self._proc.stdout and self._proc.poll() is not None:
            chunk = self._proc.stdout.read() or b""
        elif self._proc.stdout:
            try:
                import select

                r, _, _ = select.select([self._proc.stdout], [], [], 0.05)
                if r:
                    chunk = self._proc.stdout.read(1024) or b""
            except Exception:  # noqa: BLE001
                chunk = b""

        reward += reward_for_transcript(
            self.binary_path, bytes(self._transcript) + chunk
        ) * 0.1

        if self.marker in chunk or self.marker in self._transcript:
            reward += 1.0
            info["marker"] = True

        rc = self._proc.poll()
        if rc is not None:
            terminated = True
            self._last_rc = min(abs(rc), 128) / 128.0
            if rc < 0 or rc > 128:
                reward += self.crash_reward
                info["crashed"] = True
            elif rc != 0:
                reward += 0.5
                info["nonzero_exit"] = rc

        if self._step_count >= self.max_steps:
            truncated = True

        if terminated or truncated:
            if self.log_episodes:
                self._episode_log.append(
                    {
                        "steps": self._step_count,
                        "reward_hint": reward,
                        "transcript_hex": bytes(self._transcript).hex()[:512],
                        "info": info,
                    }
                )
                if self.log_path:
                    self.log_path.parent.mkdir(parents=True, exist_ok=True)
                    self.log_path.write_text(
                        json.dumps(self._episode_log, indent=2), encoding="utf-8"
                    )
            self._terminate_proc()

        return self._obs(chunk), float(reward), terminated, truncated, info

    def close(self) -> None:
        self._terminate_proc()
