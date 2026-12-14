from enum import IntEnum, auto

class GameData:
    """
    Attributes:
        HEAVY_DINOSAUR_WEIGHT: minimum weight (kg) of a dinosaur to be considered heavy.
    """

    GRAVITY: float = 9.8
    PIXELS_PER_METER: float = 100.0
    GRAVITY_PIXELS: float = GRAVITY * PIXELS_PER_METER

    HEAVY_DINOSAUR_WEIGHT: int = 1500

    class PooType(IntEnum):
        VANILLA = auto(),
        SPIKY = auto(),
        EXPLOSIVE = auto(),

    def __init__(self):
        self.score: int = 0
        self.pause: bool = False
        self.quit: bool = False
        self.game_over_screen: None|str = None
        self.game_over_ball_buster: None|str = None


game_data: GameData = GameData()