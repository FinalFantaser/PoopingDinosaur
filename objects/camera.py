from random import randint
from typing import Self
import core.video
from objects.object import Object, Rect


class Camera(Object):
    __slots__ = *Object.__slots__, "is_shaking"

    ID: str = 'camera'
    VISIBLE: bool = False
    HANDLER_NAME: str|None = 'CameraHandler'
    SHAKE_RANGE: tuple[float, float] = -4, 4

    def __init__(self, pos: tuple[int|float, int|float] = (0,0)):
        super().__init__(
            id=self.ID,
            pos=pos,
            size=core.video.get_screen_rect().size
        )

        self.is_shaking: bool = False

    def within_viewpoint(self, other_obj: Object) -> bool:
        return self.rect.overlaps(other_obj.rect)

    def get_copy_with_parallax(self, parallax_factor: float) -> Self:
        return Camera((
            self.x * parallax_factor,
            self.y * parallax_factor,
        ))

    @property
    def viewpoint(self) -> Rect:
        return self.rect

    @property
    def left(self) -> float:
        return self.rect.left

    @left.setter
    def left(self, new_left: float) -> None:
        self.rect.left = new_left

    @property
    def right(self) -> float:
        return self.rect.right

    @right.setter
    def right(self, new_right: float) -> None:
        self.rect.right = new_right

    @property
    def top(self) -> float:
        return self.rect.top

    @top.setter
    def top(self, new_top: float) -> None:
        self.rect.top = new_top

    @property
    def bottom(self) -> float:
        return self.rect.bottom

    @bottom.setter
    def bottom(self, new_bottom: float) -> None:
        self.rect.bottom = new_bottom

    def shake(self) -> None:
        self.is_shaking = True

    def stop_shaking(self) -> None:
        self.is_shaking = False