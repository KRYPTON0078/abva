"""Lightweight plugin hooks for educational pipeline extension."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

logger = logging.getLogger(__name__)

HookFn = Callable[..., Any]

_HOOKS: dict[str, list[HookFn]] = {
    "after_triage": [],
    "after_symbolic": [],
    "after_cfg": [],
    "before_report": [],
}


def register(hook: str, fn: HookFn) -> None:
    if hook not in _HOOKS:
        raise KeyError(f"Unknown hook: {hook}")
    _HOOKS[hook].append(fn)


def clear_hooks() -> None:
    for key in _HOOKS:
        _HOOKS[key].clear()


def run_hook(hook: str, *args: Any, **kwargs: Any) -> list[Any]:
    results: list[Any] = []
    for fn in _HOOKS.get(hook, []):
        try:
            results.append(fn(*args, **kwargs))
        except Exception as exc:  # noqa: BLE001
            logger.warning("plugin hook %s failed: %s", hook, exc)
    return results


def list_hooks() -> dict[str, int]:
    return {k: len(v) for k, v in _HOOKS.items()}
