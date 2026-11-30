from math import floor
from pygame import Rect as PygameRect
from pygame.time import get_ticks
import core.video
from .direction import Direction
from .rect import Rect
from .layer import Layer
from .object import Object


class Tornado(Object):
    __slots__ = (
		*Object.__slots__,
        "draw_rect",
    )

    HANDLER_NAME: str = "TornadoHandler"
    ID_STUB: str = "tornado_%d"
    TEXTURE_NAME: str = "tornado.png"
    WIDTH: float = 16
    HEIGHT: float = 32
    SIZE: tuple[float, float] = WIDTH, HEIGHT
    TOTAL_FRAMES: int = 2
    ANIM_INTERVAL: int = 250
    VEL_X: float = -75
    SUCTION_FORCE_X: float = 50
    SUCTION_FORCE_Y: float = 100
    SUCTION_AREA_SIZE: tuple[float, float] = WIDTH * 5, HEIGHT * 0.75

    _total: int = 0

    def __init__(self, pos: tuple[float, float] = (0, 0)) -> None:
        Tornado._total += 1

        super().__init__(
            id=self.ID_STUB % self._total,
            pos=pos,
            size=self.SIZE,
            texture_name=self.TEXTURE_NAME,
            total_frames=self.TOTAL_FRAMES,
            anim_interval=self.ANIM_INTERVAL
        )

        self.draw_rect: PygameRect = PygameRect(0, 0, *self.size)

    @property
    def suction_area(self) -> Rect:
        return Rect(
            self.x - self.SUCTION_AREA_SIZE[0]/2,
            self.rect.bottom - self.SUCTION_AREA_SIZE[1],
            *self.SUCTION_AREA_SIZE
        )

    def animate(self) -> None:
        curr_ticks = get_ticks()

        if curr_ticks - self.last_frame_change >= self.anim_interval:
            self.curr_frame = (self.curr_frame + 1) % self.total_frames
            self.last_frame_change = curr_ticks

    def draw(self, viewpoint: Rect) -> None:
        if not viewpoint.overlaps(self.rect):
            return

        self.draw_rect.x = int(self.curr_frame * self.width)

        core.video.texture_blit(
            self.texture_name,
            (
                floor(self.x - viewpoint.x),
                floor(self.y - viewpoint.y),
            ),
            self.draw_rect
        )