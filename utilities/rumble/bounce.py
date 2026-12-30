from .base_rumble import BaseRumble


class Bounce(BaseRumble):
    LOW_FREQ: float = 0.7
    HI_FREQ: float = 0.7
    DURATION: float = 100