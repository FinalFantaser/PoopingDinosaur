from math import floor
import core.video
from .rect import Rect
from .object import Object


class AshCloud(Object):
    __slots__ = (
		*Object.__slots__,
        # Your slots here ...
    )

    HANDLER_NAME: str = "AshCloudHandler"
    ID_STUB: str = "ash_cloud_%d"
    TEXTURE_NAME: str = "ash_cloud.png"
    WIDTH: float = 32
    HEIGHT: float = 8
    SIZE: tuple[float, float] = WIDTH, HEIGHT
    TOTAL_FRAMES: int = 1
    ANIM_INTERVAL: int = 0
    Y_MAX: float = HEIGHT * 3
    Y_MIN: float = HEIGHT * 5

    _total: int = 0

    def __init__(self, pos: tuple[float, float] = (0, 0)) -> None:
        AshCloud._total += 1

        super().__init__(
            id=self.ID_STUB % self._total,
            pos=pos,
            size=self.SIZE,
            texture_name=self.TEXTURE_NAME,
            total_frames=self.TOTAL_FRAMES,
            anim_interval=self.ANIM_INTERVAL,
        )

    def draw(self, viewpoint: Rect) -> None:
        if not viewpoint.overlaps(self.rect):
            return

        core.video.texture_blit(
            self.texture_name,
            (
                floor(self.x - viewpoint.x),
                floor(self.y - viewpoint.y),
            )
        )