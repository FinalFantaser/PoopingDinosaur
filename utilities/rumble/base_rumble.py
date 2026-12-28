import core.input


class BaseRumble:
    LOW_FREQ: float = 1.0
    HI_FREQ: float = 1.0
    DURATION: int = 1000

    @classmethod
    def play(cls) -> None:
            core.input.rumble(cls.LOW_FREQ, cls.HI_FREQ, cls.DURATION)