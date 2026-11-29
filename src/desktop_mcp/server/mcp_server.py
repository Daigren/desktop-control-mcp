import base64
import json
from time import sleep

from mcp.server.fastmcp import FastMCP
from mcp.types import ImageContent, TextContent
from ..core.interfaces import (Button, Clicks, Count, Delay, Depth, Grid, InputPort, Literal,
                               Pause, Quality, Rect, ScreenPort, Scroll, UIPort, Width, WindowPort)
from ..config import settings
from ..core.models import Error


def build(screen: ScreenPort, input: InputPort, windows: WindowPort, ui: UIPort):
    server = FastMCP("Windows Desktop")

    def invoke(method, *args):
        try:
            result = method(*args)
            return result if result is not None else {"status": "ok"}
        except Exception as exc:
            message = "FailsafeTriggered" if type(exc).__name__ == "FailSafeException" else str(exc)
            return Error(error=message or type(exc).__name__).model_dump()

    @server.tool()
    def get_screen_info() -> dict:
        """List displays in physical pixels and report the cursor position."""
        return invoke(screen.info)

    @server.tool(structured_output=False)
    def take_screenshot(monitor: int = 1, region: Rect | None = None, draw_grid: bool = False, grid_step: Grid = 100, max_width: Width = settings.max_width, quality: Quality = settings.quality) -> list[ImageContent | TextContent] | dict:
        """Capture a monitor or absolute region. Convert image coordinates to desktop pixels by dividing by scale and adding the region origin."""
        result = invoke(screen.capture, monitor, region, draw_grid, grid_step, max_width, quality)
        if isinstance(result, dict):
            return result
        data, metadata = result
        return [TextContent(type="text", text=json.dumps(metadata)),
                ImageContent(type="image", mimeType="image/jpeg", data=base64.b64encode(data).decode("ascii"))]

    @server.tool()
    def mouse_move(x: int, y: int, duration: Delay = 0.15) -> dict:
        """Move the pointer to absolute desktop coordinates."""
        return invoke(input.move, x, y, duration)

    @server.tool()
    def mouse_click(x: int | None = None, y: int | None = None, button: Button = "left", clicks: Clicks = 1, interval: Delay = 0.1) -> dict:
        """Click a display point or the current pointer position."""
        return invoke(input.click, x, y, button, clicks, interval)

    @server.tool()
    def mouse_drag(start_x: int, start_y: int, end_x: int, end_y: int, button: Literal["left", "right"] = "left", duration: Delay = 0.3) -> dict:
        """Drag between two absolute display points."""
        return invoke(input.drag, start_x, start_y, end_x, end_y, button, duration)

    @server.tool()
    def mouse_scroll(clicks: Scroll, x: int | None = None, y: int | None = None, horizontal: bool = False) -> dict:
        """Scroll vertically or horizontally at a desktop point."""
        return invoke(input.scroll, clicks, x, y, horizontal)

    @server.tool()
    def keyboard_type(text: str, interval: Delay = 0.02, press_enter: bool = False) -> dict:
        """Type text into the focused control, optionally followed by Enter."""
        return invoke(input.type, text, interval, press_enter)

    @server.tool()
    def keyboard_press(key: str, presses: Count = 1, interval: Delay = 0.05) -> dict:
        """Press a named key one or more times."""
        return invoke(input.press, key, presses, interval)

    @server.tool()
    def keyboard_hotkey(keys: list[str]) -> dict:
        """Press a chord in the supplied order and release it."""
        return invoke(input.hotkey, keys)

    @server.tool()
    def list_windows(only_visible: bool = True) -> dict:
        """List top-level windows and their geometry and state."""
        return invoke(windows.list, only_visible)

    @server.tool()
    def focus_window(title_substring: str) -> dict:
        """Activate a uniquely matching window, restoring it if minimized."""
        return invoke(windows.focus, title_substring)

    @server.tool()
    def window_action(title_substring: str, action: Literal["minimize", "maximize", "restore", "close"]) -> dict:
        """Apply an action to a uniquely matching window."""
        return invoke(windows.action, title_substring, action)

    @server.tool()
    def get_active_window_ui_tree(max_depth: Depth = 4, only_interactive: bool = True) -> dict:
        """Inspect accessibility elements of the foreground window."""
        return invoke(ui.tree, max_depth, only_interactive)

    @server.tool()
    def get_clipboard() -> dict:
        """Read clipboard text."""
        return invoke(input.clipboard)

    @server.tool()
    def set_clipboard(text: str) -> dict:
        """Replace clipboard contents with text."""
        return invoke(input.set_clipboard, text)

    @server.tool()
    def wait(seconds: Pause) -> dict:
        """Wait up to thirty seconds."""
        return invoke(sleep, seconds)

    return server
