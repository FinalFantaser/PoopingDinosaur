from math import ceil
from random import randint, choice
import objects
from objects import (
    Camera,
    Ground,
    Obstacle,
    Mountains,
    CaveBones,
    Tumbleweed,
    Tornado,

    Austroraptor,
    Velociraptor,
    Pterodactyl,
    Stegosaurus,
)
from data_containers import objects as obj_container
from .biome_generator import BiomeGenerator


class DesertGenerator(BiomeGenerator):
    BACKGROUND_2_INTERVAL: tuple[int, int] = 30, 45

    NPC_RATE: dict[type[Austroraptor|Velociraptor], int] = {
        Austroraptor: 30,
        Velociraptor: 25,
        Pterodactyl: 25,
        Stegosaurus: 25,
    }

    NPC_INTERVAL: dict[type[Austroraptor|Velociraptor], tuple[int, int]] = {
        Austroraptor: (8, 10),
        Velociraptor: (8, 10),
        Pterodactyl: (8, 10),
        Stegosaurus: (8, 10)
    }

    NPC: dict[type[Austroraptor|Velociraptor], ...] = tuple(NPC_RATE.keys())

    OBSTACLE_RATE: dict[Obstacle.Type, int] = {
        Obstacle.Type.CACTUS: 60,
        Obstacle.Type.STONE: 25,
        Obstacle.Type.THORNS: 40,
    }

    OBSTACLE_INTERVAL: dict[Obstacle.Type, tuple[int, int]] = {
        Obstacle.Type.CACTUS: (1, 10),
        Obstacle.Type.STONE: (10, 25),
        Obstacle.Type.THORNS: (10, 25),
    }

    OBSTACLES: tuple[Obstacle.Type, ...] = (
        Obstacle.Type.CACTUS,
        Obstacle.Type.STONE,
        Obstacle.Type.THORNS,
    )

    OBJECT_RATE: dict[type[Tumbleweed|Tornado], int] = {
        Tumbleweed: 25,
        Tornado: 15,
    }

    OBJECT_INTERVAL: dict[type[Tumbleweed|Tornado], tuple[int, int]] = {
        Tumbleweed: (15, 25),
        Tornado: (20, 30)
    }

    OBJECTS: tuple[type[Tumbleweed|Tornado ], ...] = tuple(OBJECT_RATE.keys())

    def __init__(self, total_tiles: int) -> None:
        super().__init__(total_tiles)

        self.mountains: Mountains = Mountains(ceil(total_tiles * Ground.BLOCK_W /Mountains.BLOCK_W))
        obj_container.add(self.mountains)

    def foreground_2(self) -> None:
        parallax_camera = obj_container.get_camera().rect.with_parallax(CaveBones.PARALLAX_FACTOR)

        if self.last_fg2_pos[0] + CaveBones.WIDTH >= parallax_camera.x:
            return

        if next(
                (obj for obj in obj_container.visible().values() if isinstance(obj, CaveBones)),
                None
        ) is not None:
            return

        new_pos = ceil(parallax_camera.right + CaveBones.WIDTH * 1.5), CaveBones.POS_Y
        self.last_fg2_pos = new_pos[0] + randint(*self.FOREGROUND_2_INTERVAL) * Ground.BLOCK_W, self.last_fg2_pos[1]

        new_bones: CaveBones = CaveBones(new_pos)
        obj_container.queue_add(new_bones)

    def obstacles(self) -> None:
        edge: float = self.camera.right + Ground.BLOCK_W
        draw_x: float = max(self.last_obstacle_pos[0], self.camera.left - Austroraptor.SIZE[0])

        while draw_x < edge:
            obstacle_type: Obstacle.Type = choice(self.OBSTACLES)

            if randint(1, 100) <= self.OBSTACLE_RATE[obstacle_type]:
                new_obstacle: Obstacle = Obstacle(obstacle_type, (draw_x, 0))
                new_obstacle.rect.bottom = self.ground.touch_level
                obj_container.queue_add(new_obstacle)

            draw_x += Ground.BLOCK_W * randint(*self.OBSTACLE_INTERVAL[obstacle_type])
            self.last_obstacle_pos = draw_x, self.ground.touch_level

