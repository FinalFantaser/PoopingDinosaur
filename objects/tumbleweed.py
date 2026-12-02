from math import floor
from pygame.transform import rotate
import core.video
from .rect import Rect
from .object_with_physics import ObjectWithPhysics


class Tumbleweed(ObjectWithPhysics):
    __slots__ = (
		*ObjectWithPhysics.__slots__,
        "angle",
    )

    HANDLER_NAME: str = "TumbleweedHandler"
    ID_STUB: str = "tumbleweed_%d"
    TEXTURE_NAME: str = "tumbleweed.png"
    WIDTH: float = 32
    HEIGHT: float = 32
    SIZE: tuple[float, float] = WIDTH, HEIGHT
    TOTAL_FRAMES: int = 1
    ANIM_INTERVAL: int = 0
    VEL_X: float = -75
    JUMP_ACCEL: float = -50
    WEIGHT_FACTOR: float = 0.2
    ROTATION_SPEED: float = 360 / 2000  # Degree per ms
    _cached: bool = False
    _total: int = 0

    def __init__(self, pos: tuple[float, float] = (0, 0), angle: float = 0) -> None:
        Tumbleweed._total += 1

        super().__init__(
            id=self.ID_STUB % self._total,
            pos=pos,
            size=self.SIZE,
            texture_name=self.TEXTURE_NAME,
            total_frames=self.TOTAL_FRAMES,
            anim_interval=self.ANIM_INTERVAL,
        )
        self.vel_x = self.VEL_X
        self.angle: float = angle

        if not Tumbleweed._cached:
            self._cache_textures()

    @property
    def hitbox(self) -> Rect:
        return self.rect

    def draw(self, viewpoint: Rect) -> None:
        curr_texture_size = core.video.texture_get(
            self._build_texture_key(self.angle),
            True
        ).get_size()

        sd_x = (self.width - curr_texture_size[0]) / 2
        sd_y = (self.height - curr_texture_size[1]) / 2

        core.video.texture_blit(
            self._build_texture_key(self.angle),
            (
                floor(self.x + sd_x - viewpoint.x),
                floor(self.y + sd_y - viewpoint.y),
            )
        )

    def rotate(self) -> None:
        self.angle += self.ROTATION_SPEED * self.update_delta
        if self.angle > 360:
            self.angle = 0

    @classmethod
    def _cache_textures(cls) -> None:
        src_texture = core.video.texture_get(cls.TEXTURE_NAME)

        for angle in range(361):
            rotated_texture = rotate(src_texture, angle)

            core.video.texture_add(
                rotated_texture,
                cls._build_texture_key(angle)
            )

        cls._cached = True

    @classmethod
    def _build_texture_key(cls, angle: float) -> str:
        return f"{Tumbleweed.TEXTURE_NAME}_{int(angle)}"
