import ctypes
import logging
import sys


def main():
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
    sys.coinit_flags = 2
    logging.basicConfig(stream=sys.stderr, level=logging.INFO)
    from .adapters.input import Input
    from .adapters.screen import Screen
    from .adapters.windows import Windows
    from .adapters.ui_tree import UI
    from .config import settings
    from .safety import emergency_listener
    from .server.mcp_server import build

    screen = Screen()
    server = build(screen, Input(screen), Windows(), UI())
    listener = emergency_listener(settings.stop_hotkey)
    try:
        server.run(transport="stdio")
    finally:
        listener.stop()


if __name__ == "__main__":
    main()