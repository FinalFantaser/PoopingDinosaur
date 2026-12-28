from .base_rumble import BaseRumble


class Damage(BaseRumble):
    LOW_FREQ: float = 0.75
    HI_FREQ: float = 0.75
    DURATION: float = 100