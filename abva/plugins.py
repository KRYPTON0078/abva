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
