from random import choice
from math import floor
from pygame import Rect as PygameRect
from pygame.time import get_ticks
import core.video
from .direction import Direction
from .rect import Rect
from .layer import Layer
from .object import Object
from .dinosaur import Dinosaur


class Edmontosaurus(Dinosaur):
    HANDLER_NAME: str = "EdmontosaurusHandler"
    ID_STUB: str = "edmontosaurus_%d"
    WIDTH: float = 35
    HEIGHT: float = 16
    SIZE: tuple[float, float] = WIDTH, HEIGHT
    TEXTURE_NAME: str = "edmontosaurus.png"
    ANIM_INTERVAL: int = 250
    TOTAL_FRAMES: int = 2
    DRAW_AREA: PygameRect = PygameRect(0, 0, *SIZE)
    FOV_SIZE: tuple[float, float] = core.video.get_screen_rect().width / 2, core.video.get_screen_rect().height / 4
    VEL_X_MIN: float = 75
    VEL_X_MAX: float = VEL_X_MIN * 2.5
    VEL_X_MAX_IN: float = 1.75  # Seconds to reach maximum speed
    INVINCIBILITY_DURATION = 1000
    WEIGHT: float = 3500.0
    WEIGHT_FACTOR: float = 1.0
    JUMP_ACCEL: float = -(WEIGHT * 0.08)
    HEALTH_MAX: int = 1

    _total: int = 0

    def __init__(self, pos: tuple[float, float] = (0, 0), direction: Direction|None = None) -> None:
        super().__init__(pos=pos, flippable=True)
        self.direction = direction if direction is not None else choice((Direction.LEFT, Direction.RIGHT))