from pydantic import BaseModel, Field


class Settings(BaseModel):
    max_width: int = Field(1280, gt=0)
    quality: int = Field(75, ge=1, le=95)
    paste_delay: float = Field(.05, ge=.05)
    tree_limit: int = Field(150, gt=0)
    stop_hotkey: str = "<ctrl>+<alt>+<shift>+<esc>"


settings = Settings()