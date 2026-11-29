from pydantic import BaseModel, ConfigDict, PositiveInt


class Rect(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    left: int
    top: int
    width: PositiveInt
    height: PositiveInt

    def contains(self, x: int, y: int) -> bool:
        return self.left <= x < self.left + self.width and self.top <= y < self.top + self.height


class Point(BaseModel):
    x: int
    y: int


class WindowInfo(Rect):
    title: str
    is_active: bool
    is_minimized: bool
    is_maximized: bool


class Element(BaseModel):
    name: str
    control_type: str
    automation_id: str
    center_x: int
    center_y: int
    bounding_rect: Rect


class Error(BaseModel):
    status: str = "error"
    error: str