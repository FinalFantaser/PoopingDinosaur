from math import floor
from pygame import Rect as PygameRect
from pygame.time import get_ticks
import core.video
from .direction import Direction
from .rect import Rect
from .layer import Layer
from .object import Object
from .poo import Poo


class ExplosivePoo(Poo):
    __slots__ = (
		*Poo.__slots__,
        # Your slots here ...
    )

    