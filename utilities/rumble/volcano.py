import core.input


class Volcano:
    LOW_FREQ: float = 1.0
    HI_FREQ: float = 1.0

    @classmethod
    def play(cls, duration: int) -> None:
        core.input.rumble(cls.LOW_FREQ, cls.HI_FREQ, cls.duration)