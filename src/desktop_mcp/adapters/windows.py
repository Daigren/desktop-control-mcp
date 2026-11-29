import pygetwindow as gw
import win32gui
from ..core.models import WindowInfo


class Windows:
    def all(self, visible=True):
        handles = []
        win32gui.EnumWindows(lambda h, _: handles.append(h), None)
        return [gw.Win32Window(h) for h in handles if not visible or win32gui.IsWindowVisible(h)]

    def list(self, only_visible):
        records = []
        active = win32gui.GetForegroundWindow()
        for w in self.all(only_visible):
            try:
                left, top, right, bottom = win32gui.GetWindowRect(w._hWnd)
                if right > left and bottom > top:
                    records.append(WindowInfo(title=w.title, left=left, top=top, width=right-left,
                                              height=bottom-top, is_active=w._hWnd == active,
                                              is_minimized=w.isMinimized, is_maximized=w.isMaximized).model_dump())
            except OSError:
                continue
        return dict(windows=records)

    def match(self, title):
        if not title.strip():
            raise ValueError("Empty title")
        matches = [w for w in self.all() if title.casefold() in w.title.casefold()]
        if len(matches) != 1:
            raise ValueError(f"Expected one window, found {len(matches)}")
        return matches[0]

    def focus(self, title_substring):
        w = self.match(title_substring)
        if w.isMinimized:
            w.restore()
        w.activate()
        if win32gui.GetForegroundWindow() != w._hWnd:
            raise RuntimeError("Windows denied foreground activation")

    def action(self, title_substring, action):
        getattr(self.match(title_substring), action)()