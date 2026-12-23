"""Explicit trade requests with synthetic HelixIO valuations."""

from importlib import import_module
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .core import ToolError, definitions, execute, replay
    from .requests import request
    from .session import follow

__all__ = ["ToolError", "definitions", "execute", "follow", "replay", "request"]

_SOURCES = {
    "ToolError": "core",
    "definitions": "core",
    "execute": "core",
    "replay": "core",
    "request": "requests",
    "follow": "session",
}


def __getattr__(name):
    # Load the engine on first use so that doctor and skills run when it is broken.
    if name in _SOURCES:
        return getattr(import_module(f".{_SOURCES[name]}", __name__), name)
    if name in _SOURCES.values():
        return import_module(f".{name}", __name__)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
