from math import floor
import core.video

from pygame import Rect as PygameRect
from pygame.time import get_ticks

from .rect import Rect
from .separate_head_dinosaur import SeparateHeadDinosaur, Direction


class TRexNew(SeparateHeadDinosaur):
    """
    INVINCIBILITY_DURATION: default duration of invincibility state (ms).
    vel_x_modifier: acceleration/slowdown for the basic velocity depending on which direction key is pressed.
    """

    __slots__ = SeparateHeadDinosaur.__slots__ + (
        'vel_x_modifier',
        'last_blink',
        'visible',
        'poos',
        'last_pooped_at',
    )

    HANDLER_NAME: str = "TRexNewHandler"
    ID: str = "player"
    SIZE: tuple[float, float] = 53, 16
    SIZE_BODY: tuple[float, float] = 44, 16
    SIZE_HEAD: tuple[float, float] = 15, 14
    TEXTURE_NAME: str = "trex_new.png"
    ANIM_INTERVAL: int = 250
    ANIM_INTERVAL_HEAD: int = 250
    TOTAL_FRAMES: int = 2
    TOTAL_FRAMES_HEAD: int = 3
    VEL_X_MIN: float = 175
    VEL_X_MAX: float = VEL_X_MIN * 1.5
    VEL_X_MIN_IN: float = 0.5 # Seconds to reach minimum velocity
    VEL_X_MODIFIER_MIN = 0
    VEL_X_MODIFIER_MAX = VEL_X_MAX - VEL_X_MIN
    VEL_X_MODIFIER_DEFAULT = VEL_X_MODIFIER_MAX * 0.25
    VEL_X_MODIFIER_MAX_IN = 0.25 # Seconds to reach minimum velocity modifier
    ACCEL_X_PER_MICROSECOND: float = VEL_X_MODIFIER_MAX / VEL_X_MODIFIER_MAX_IN / 1000
    ACCEL_X_MODIFIER_PER_MICROSECOND: float = VEL_X_MODIFIER_MAX / VEL_X_MIN_IN / 1000
    INVINCIBILITY_DURATION: int = 3000
    BLINK_INTERVAL: int = 100
    WEIGHT: float = 5000.0
    WEIGHT_FACTOR: float = 0.8
    JUMP_ACCEL: float = -(WEIGHT * 0.05)
    HEALTH_MAX: int = 3
    HEAD_POS: tuple[float, float] = -6, 0
    DRAW_AREA: PygameRect = PygameRect(0, 0, *SIZE_BODY)
    DRAW_AREA_HEAD: PygameRect = PygameRect(0, 32, *SIZE_HEAD)
    DRAW_AREA_HEAD_DEAD: PygameRect = PygameRect(0, 60, *SIZE_HEAD)
    FOV_SIZE: tuple[float, float] = SIZE[0] + SIZE_HEAD[0] * 2, SIZE[1]
    HITBOX: Rect = Rect(20, 0, 26, 16)
    HITBOX_FLATTEN: tuple[float, float, float, float] = 20, 0, 16, 16
    MAX_POOS: int = 4
    POO_WEIGHT: float = abs(JUMP_ACCEL) * 0.25 / MAX_POOS
    POO_VELOCITY_PENALTY: float = VEL_X_MIN / 4 / MAX_POOS
    POOP_INTERVAL: int = 1000

    def __init__(self, pos: tuple[float, float], poos: int = MAX_POOS) -> None:
        super().__init__(pos)

        self.id = self.ID
        self.direction = Direction.RIGHT
        self.state = self.State.RUNNING
        self.invincibility: int = 0
        self.last_blink: int = get_ticks()
        self.visible: bool = True
        self.poos: list[int] = [1 for _ in range(self.MAX_POOS)]
        self.last_pooped_at: int = get_ticks()
        self.vel_x_modifier: float = 0

    def draw_head(self, viewpoint: Rect) -> None:
        if self.state == self.State.DEAD:
            texture_offset_y = max(0, self.direction.value[0]) * self.SIZE_HEAD[1]

            head_rect = self.rect_head

            dest_x = floor(head_rect.x - viewpoint.x)
            dest_y = floor(head_rect.y - viewpoint.y)

            draw_area_x = int(self.curr_frame_head * self.SIZE_HEAD[0])
            draw_area_y = int(self.DRAW_AREA_HEAD_DEAD[1] + texture_offset_y)

            core.video.texture_blit(
                self.TEXTURE_NAME,
                (dest_x, dest_y),
                (draw_area_x, draw_area_y, self.DRAW_AREA_HEAD_DEAD.width, self.DRAW_AREA_HEAD_DEAD.height),
            )
        else:
            super().draw_head(viewpoint)

    @property
    def weight(self) -> float:
        return self.WEIGHT + len(self.poos) * self.POO_WEIGHT

    @property
    def weight_factor(self) -> float:
        return self.weight / self.WEIGHT

    def calc_anim_interval(self, init_interval: int) -> int:
        speed = self.vel_x + self.vel_x_modifier
        speed_ratio = min(speed / self.VEL_X_MAX, 1.0)
        return max(50, int(init_interval * (1.0 - 0.5 * speed_ratio)))

    @property
    def hitbox(self) -> Rect:
        main_rect = self.rect
        return Rect(main_rect.x + self.HITBOX.x, main_rect.y + self.HITBOX.y, *self.HITBOX.size)

    @property
    def hitbox_flatten(self) -> Rect:
        main_rect = self.rect

        return Rect(
            main_rect.x + self.HITBOX_FLATTEN[0],
            main_rect.y + self.HITBOX_FLATTEN[1],
            self.HITBOX_FLATTEN[2],
            self.HITBOX_FLATTEN[3],
        )

    @property
    def jump_impulse(self) -> float:
        """
        Calculate jump impulse.
        :return: total jump impulse with consideration for current speed, weight and poos.
        """
        jump_impulse = self.JUMP_ACCEL * self.weight_factor - self.vel_x_modifier
        poo_penalty = len(self.poos) * self.POO_WEIGHT

        return jump_impulse + poo_penalty

    @property
    def poo_vel_penalty(self) -> float:
        """
        Calculate penalty of poo weight on speed.
        :return: total velocity penalty by current poo stock.
        """
        return len(self.poos) * self.POO_VELOCITY_PENALTY

    @property
    def total_vel_x(self) -> float:
        """
        Calculate total velocity with consideration for poo weight penalty.
        :return:
        """
        return self.vel_x + self.poo_vel_penalty * (-1 if self.vel_x > 0 else 1)
    
    def draw(self, viewpoint: Rect) -> None:
        if not self.visible: # Blink
            return
        
        super().draw(viewpoint)
