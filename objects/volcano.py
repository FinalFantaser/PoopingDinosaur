from random import randint
from math import floor
from pygame import Rect as PygameRect
from pygame.time import get_ticks
import core.video
from .rect import Rect
from .layer import Layer
from .object import Object



class Volcano(Object):
    __slots__ = (
		*Object.__slots__,
        "looped",
        "is_erupting",
        "started_erupting_at",
        "next_eruption_at",
    )

    LAYER: Layer = Layer.BACKGROUND_2
    HANDLER_NAME: str = "VolcanoHandler"
    ID: str = "volcano"
    TEXTURE_NAME: str = "volcano.png"
    WIDTH: float = 256
    HEIGHT: float = 147
    SIZE: tuple[float, float] = WIDTH, HEIGHT
    POS_X: int = int(core.video.get_screen_rect().centerx - WIDTH/2)
    POS_Y: int = 0
    POS: tuple[int, int] = POS_X, POS_Y
    TOTAL_FRAMES: int = 3
    ANIM_INTERVAL: int = 250
    ERUPTION_INTERVAL_RANGE: tuple[int, int] = 3000, 7500
    ERUPTION_DURATION: int = 2000
    DRAW_RECT: PygameRect = PygameRect(0, 0, *SIZE)

    def __init__(self, looped: bool = False) -> None:
        super().__init__(
            id=self.ID,
            pos=self.POS,
            size=self.SIZE,
            texture_name=self.TEXTURE_NAME,
            total_frames=self.TOTAL_FRAMES,
            anim_interval=self.ANIM_INTERVAL
        )

        self.looped: bool = looped
        self.is_erupting: bool = False
        self.started_erupting_at: int = get_ticks()
        self.next_eruption_at: int = get_ticks() + randint(*self.ERUPTION_INTERVAL_RANGE)


    def animate(self) -> None:
        if not self.is_erupting:
            return

        curr_ticks = get_ticks()
        if curr_ticks - self.last_frame_change >= self.anim_interval:
            self.curr_frame = (self.curr_frame + 1) % self.total_frames
            self.last_frame_change = curr_ticks


    def draw(self, viewpoint: Rect) -> None:
        self.DRAW_RECT.x = int(self.curr_frame * self.width)
        self.DRAW_RECT.y = int(int(self.is_erupting) * self.height)

        core.video.texture_blit(
            self.texture_name,
            self.pos,
            self.DRAW_RECT,
        )

    def erupt(self) -> None:
        curr_ticks = get_ticks()
        self.is_erupting = True
        self.started_erupting_at = curr_ticks
        self.next_eruption_at = curr_ticks + self.ERUPTION_DURATION + randint(*self.ERUPTION_INTERVAL_RANGE)

    def stop_erupting(self) -> None:
        self.is_erupting = False
        self.curr_frame = 0