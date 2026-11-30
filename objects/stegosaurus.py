from math import floor
from pygame import Rect as PygameRect
from pygame.time import get_ticks
import core.video
from .direction import Direction
from .rect import Rect
from .layer import Layer
from .object import Object
from .dinosaur import Dinosaur


class Stegosaurus(Dinosaur):
    __slots__ = (
		*Dinosaur.__slots__,
        "last_state_change",
    )

    HANDLER_NAME: str = "StegosaurusHandler"

    ID_STUB: str = "stegosaurus_%d"
    WIDTH: float = 32
    HEIGHT: float = 24
    SIZE: tuple[float, float] = WIDTH, HEIGHT
    TEXTURE_NAME: str = "stegosaurus.png"
    ANIM_INTERVAL: int = 250
    TOTAL_FRAMES: int = 2
    DRAW_AREA: PygameRect = PygameRect(0, 0, *SIZE)
    VEL_X_MIN: float = 50
    VEL_X_MAX: float = VEL_X_MIN
    VEL_X_MAX_IN: float = 1
    WEIGHT: float = 1600.0
    WEIGHT_FACTOR: float = 1
    JUMP_ACCEL: float = 100
    HEALTH_MAX: int = 1

    _total: int = 0

    def __init__(
            self,
            pos: tuple[float, float] = (0, 0),
            direction: Direction = Direction.LEFT
    ) -> None:
        super().__init__(pos=pos, flippable=False)
        self.last_state_change = get_ticks()

    def animate(self) -> None:
        if self.state == self.State.RUNNING:
            curr_ticks = get_ticks()
            if curr_ticks - self.last_frame_change >= self.anim_interval:
                self.curr_frame = (self.curr_frame + 1) % self.total_frames
                self.last_frame_change = curr_ticks
