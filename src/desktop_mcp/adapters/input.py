import time
import ctypes

import pyautogui as pg
import pyperclip
import pythoncom
from ..config import settings
from ..safety import check_point

pg.FAILSAFE = True


class Input:
    def __init__(self, screen):
        self.screen = screen

    def point(self, x, y):
        if (x is None) != (y is None):
            raise ValueError("Supply both coordinates")
        if x is None:
            x, y = pg.position()
        check_point(self.screen.monitors(), x, y)
        return x, y

    def move(self, x, y, duration):
        pg.moveTo(*self.point(x, y), duration=duration)

    def click(self, x, y, button, clicks, interval):
        pg.click(*self.point(x, y), clicks=clicks, interval=interval, button=button)

    def drag(self, start_x, start_y, end_x, end_y, button, duration):
        end = self.point(end_x, end_y)
        pg.moveTo(*self.point(start_x, start_y))
        pg.dragTo(*end, duration=duration, button=button)

    def scroll(self, clicks, x, y, horizontal):
        (pg.hscroll if horizontal else pg.scroll)(clicks, *self.point(x, y))

    def type(self, text, interval, press_enter):
        if text.isascii() and text.isprintable():
            pg.write(text, interval)
        else:
            pythoncom.OleInitialize()
            try:
                original = pythoncom.OleGetClipboard() if ctypes.windll.user32.CountClipboardFormats() else None
                pyperclip.copy(text)
                stamp = ctypes.windll.user32.GetClipboardSequenceNumber()
                try:
                    pg.hotkey("ctrl", "v")
                    time.sleep(settings.paste_delay)
                finally:
                    if stamp == ctypes.windll.user32.GetClipboardSequenceNumber():
                        pythoncom.OleSetClipboard(original)
                        if original is not None:
                            pythoncom.OleFlushClipboard()
            finally:
                ctypes.windll.ole32.OleUninitialize()
        if press_enter:
            pg.press("enter")

    def press(self, key, presses, interval):
        self.validate([key])
        pg.press(key.lower(), presses=presses, interval=interval)

    def hotkey(self, keys):
        self.validate(keys)
        pg.hotkey(*(k.lower() for k in keys))

    @staticmethod
    def validate(keys):
        if not keys or any(k.lower() not in pg.KEYBOARD_KEYS for k in keys):
            raise ValueError("Unknown or missing key")

    def clipboard(self):
        return dict(text=pyperclip.paste())

    def set_clipboard(self, text):
        pyperclip.copy(text)