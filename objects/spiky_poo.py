from math import floor
from pygame import Rect as PygameRect
from pygame.time import get_ticks
import core.video
from .direction import Direction
from .rect import Rect
from .layer import Layer
from .object import Object
from .poo import Poo


class SpikyPoo(Poo):
    TEXTURE_NAME: str = "poo_spiky.png"
    TOTAL_FRAMES: int = 1
    ANIM_INTERVAL: int = 0

    def animate(self):
        pass