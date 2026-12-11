from math import floor
from pygame import Rect as PygameRect
from pygame.time import get_ticks
import core.video
from .direction import Direction
from .rect import Rect
from .layer import Layer
from .object import Object
from .tiled_background import TiledBackground


class BackgroundCycads(TiledBackground):
    LAYER = Layer.BACKGROUND_2
    ID: str = 'bg_cycads'
    TEXTURE_NAME: str = 'bg_cycads.png'
    BLOCK_VAR_RANGE: int = 3
    BLOCK_W: int = 64
    BLOCK_H: int = 64
    BLOCK_SIZE: tuple[float, float] = BLOCK_W, BLOCK_H
    TOTAL_FRAMES: int = 1
    ANIM_INTERVAL: int = 0
    POS: tuple[float, float] = 0, core.video.get_screen_rect().height / 2 - BLOCK_H
    DRAW_AREA: PygameRect = PygameRect(0, 0, BLOCK_W, BLOCK_H)
    PARALLAX_FACTOR: float = 0.4