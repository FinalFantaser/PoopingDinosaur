from objects import (
    Dinosaur,
    Triceratops,
    Snek,

    Obstacle,
    Lava,
)

from data_containers.game_data import game_data

class BallBreakerSelector:
    _DEFAULT: str = "game_over_placeholder.png"

    _OBSTACLES: dict[Obstacle.Type, str] = {
        Obstacle.Type.CACTUS: "game_over_placeholder.png",
        # ...
    }

    _OBJECTS: dict[
        type[Lava],
        str
    ] = {
        # ...
    }

    _NPC: dict[
        type[Dinosaur|Triceratops|Snek],
        str
    ] = {
        # ...
    }

    @classmethod
    def by_obstacle(cls, obstacle: Obstacle) -> None:
        game_data.game_over_screen = cls._OBSTACLES.get(obstacle.ob_type, cls._DEFAULT)

    @classmethod
    def by_object(cls, obj: Lava) -> None:
        game_data.game_over_screen = cls._OBJECTS.get(obj.__class__, cls._DEFAULT)

    @classmethod
    def by_npc(cls, npc: Dinosaur|Triceratops|Snek) -> None:
        game_data.game_over_screen = cls._NPC.get(npc.__class__, cls._DEFAULT)