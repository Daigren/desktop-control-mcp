import os
from .core.models import Rect


def check_point(monitors: list[Rect], x: int, y: int) -> None:
    if not any(rect.contains(x, y) for rect in monitors):
        raise ValueError("Point outside display surfaces")


def emergency_listener(hotkey: str):
    from pynput.keyboard import GlobalHotKeys
    listener = GlobalHotKeys({hotkey: lambda: os._exit(1)})
    listener.start()
    listener.wait()
    return listener