"""Screen-safe placement in Qt logical pixels (including negative monitor origins)."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Rect:
    x: int
    y: int
    width: int
    height: int


def clamp_position(x: int, y: int, width: int, height: int, work: Rect) -> tuple[int, int]:
    return (
        max(work.x, min(x, work.x + max(0, work.width - width))),
        max(work.y, min(y, work.y + max(0, work.height - height))),
    )


def home_position(width: int, height: int, work: Rect, margin: int = 20) -> tuple[int, int]:
    return clamp_position(work.x + work.width - width - margin,
                          work.y + work.height - height - margin, width, height, work)
