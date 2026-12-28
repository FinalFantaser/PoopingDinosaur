from .base_rumble import BaseRumble


class Bounce(BaseRumble):
    LOW_FREQ: float = 0.5
    HI_FREQ: float = 0.5
    DURATION: float = 100