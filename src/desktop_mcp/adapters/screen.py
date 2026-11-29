import io

import mss
import pyautogui
from PIL import Image, ImageDraw

from ..core.models import Point, Rect


def displays(session):
    return [Rect(**{key: r[key] for key in Rect.model_fields}) for r in session.monitors[1:]]


class Screen:
    def monitors(self):
        with mss.mss() as session:
            return displays(session)

    def info(self):
        rects = self.monitors()
        x, y = pyautogui.position()
        return dict(monitors=[dict(index=i, **r.model_dump()) for i, r in enumerate(rects, 1)],
                    primary=next(i for i, r in enumerate(rects, 1) if r.contains(0, 0)),
                    cursor=Point(x=x, y=y).model_dump())

    def capture(self, monitor, region, draw_grid, grid_step, max_width, quality):
        with mss.mss() as session:
            monitors = displays(session)
            if not 1 <= monitor <= len(monitors):
                raise ValueError("Unknown monitor")
            display = monitors[monitor - 1]
            r = region or display
            if not (display.contains(r.left, r.top) and
                    display.contains(r.left+r.width-1, r.top+r.height-1)):
                raise ValueError("Region outside selected monitor")
            shot = session.grab(r.model_dump())
        img = Image.frombytes("RGB", shot.size, shot.rgb)
        if draw_grid:
            draw = ImageDraw.Draw(img, "RGBA")
            for x in range((-r.left) % grid_step, r.width, grid_step):
                draw.line((x, 0, x, r.height), fill=(255, 100, 40, 155))
                draw.text((x+2, 2), str(r.left+x), fill="white", stroke_width=1, stroke_fill="black")
            for y in range((-r.top) % grid_step, r.height, grid_step):
                draw.line((0, y, r.width, y), fill=(255, 100, 40, 155))
                draw.text((2, y+2), str(r.top+y), fill="white", stroke_width=1, stroke_fill="black")
        if img.width > max_width:
            img = img.resize((max_width, max(1, round(img.height*max_width/img.width))), Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        img.save(buffer, "JPEG", quality=quality)
        return buffer.getvalue(), dict(region=r.model_dump(), monitor=display.model_dump(),
                                       scale_x=img.width/r.width, scale_y=img.height/r.height)