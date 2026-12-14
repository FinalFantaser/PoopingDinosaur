from objects import *

from data_containers.game_data import game_data


class BallBuster:
    _PIC_DEFAULT: str = "game_over_placeholder.png"
    _TEXT_DEFAULT: str = "ball_buster_default"

    def __init__(
            self,
            picture: str = _PIC_DEFAULT,
            text: str = _TEXT_DEFAULT,
    ) -> None:
        self.picture: str = picture
        self.text: str = text


class BallBusterSelector:
    IMAGE_WIDTH: float = 64
    IMAGE_HEIGHT: float = 64
    IMAGE_SIZE: tuple[float, float] = IMAGE_WIDTH, IMAGE_HEIGHT

    _DEFAULT: BallBuster = BallBuster()

    _OBSTACLES: dict[Obstacle.Type, BallBuster] = {
        Obstacle.Type.CACTUS: BallBuster("game_over_cactus.png", "ball_buster_cactus"),
        # ...
    }

    _OBJECTS: dict[
        type[Lava],
        str
    ] = {
        Lava: BallBuster("game_over_lava.png", "ball_buster_lava"),
        # ...
    }

    _NPC: dict[
        type[Dinosaur|Triceratops|Snek],
        str
    ] = {
        # ...
    }

    @classmethod
    def get(cls, cause: Object) -> None:
        if isinstance(cause, Obstacle):
            cls.by_obstacle(cause)
        elif isinstance(cause, tuple(cls._NPC.keys())):
            cls.by_npc(cause)
        elif isinstance(cause, tuple(cls._OBJECTS.keys())):
            cls.by_object(cause)

    @classmethod
    def by_obstacle(cls, obstacle: Obstacle) -> None:
        game_data.game_over_screen = cls._OBSTACLES.get(obstacle.ob_type, cls._DEFAULT).picture
        game_data.game_over_ball_buster = cls._OBSTACLES.get(obstacle.ob_type, cls._DEFAULT).text

    @classmethod
    def by_object(cls, obj: Lava) -> None:
        game_data.game_over_screen = cls._OBJECTS.get(obj.__class__, cls._DEFAULT).picture
        game_data.game_over_ball_buster = cls._OBJECTS.get(obj.__class__, cls._DEFAULT).text

    @classmethod
    def by_npc(cls, npc: Dinosaur|Triceratops|Snek) -> None:
        game_data.game_over_screen = cls._NPC.get(npc.__class__, cls._DEFAULT).picture
        game_data.game_over_ball_buster = cls._NPC.get(npc.__class__, cls._DEFAULT).text