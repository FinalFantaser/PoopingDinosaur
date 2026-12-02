from math import floor
from random import randint, choice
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
        "next_x",
        "next_turn",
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
    WALK_RANGE: tuple[int, int] = WIDTH * 4, WIDTH * 6
    STAND_RANGE: tuple[int, int] = 1000, 2000

    _total: int = 0

    def __init__(
            self,
            pos: tuple[float, float] = (0, 0),
            direction: Direction|None = Direction.LEFT
    ) -> None:
        super().__init__(pos=pos, flippable=False)
        self.direction: Direction = direction if direction is not None else choice((Direction.LEFT, Direction.RIGHT))

        self.next_x: float = 0
        self.next_turn: int = get_ticks()

        self.calc_next_turn()
        self.calc_next_x()

    def animate(self) -> None:
        if self.state == self.State.RUNNING:
            curr_ticks = get_ticks()
            if curr_ticks - self.last_frame_change >= self.anim_interval:
                self.curr_frame = (self.curr_frame + 1) % self.total_frames
                self.last_frame_change = curr_ticks

    def draw(self, viewpoint: Rect) -> None:
        if not viewpoint.overlaps(self.rect):
            return

        self.DRAW_AREA.x = int(self.curr_frame * self.width)

        y_mod_state = 1 if self.state == self.State.DEAD else 0
        y_mod_dir = 0 if self.direction == Direction.LEFT else 1

        self.DRAW_AREA.y = int(y_mod_state * self.height + y_mod_dir * self.height)

        core.video.texture_blit(
            self.texture_name,
            (
                floor(self.x - viewpoint.x),
                floor(self.y - viewpoint.y),
            ),
            self.DRAW_AREA
        )

    def calc_next_x(self) -> None:
        self.next_x = self.x + randint(*self.WALK_RANGE) * self.direction.value[0]

    def calc_next_turn(self) -> None:
        self.next_turn = get_ticks() + randint(*self.STAND_RANGE)