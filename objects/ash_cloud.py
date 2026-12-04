from math import floor
from pygame import Rect as PygameRect
from pygame.time import get_ticks
import core.video
from .direction import Direction
from .rect import Rect
from .layer import Layer
from .object import Object



class AshCloud(Object):
    __slots__ = (
		*Object.__slots__,
        # Your slots here ...
    )

    HANDLER_NAME: str = "AshCloudHandler"