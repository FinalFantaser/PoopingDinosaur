from math import ceil
from objects import Obstacle, Ground, Austroraptor, Pterodactyl, Velociraptor, Stegosaurus, Edmontosaurus, BackgroundCycads
from data_containers import objects as obj_container
from .biome_generator import BiomeGenerator


class MeadowGenerator(BiomeGenerator):
    NPC_RATE: dict[
        type[Austroraptor|Pterodactyl|Velociraptor|Stegosaurus|Edmontosaurus],
        int
    ] = {
        Austroraptor: 25,
        Pterodactyl: 25,
        Velociraptor: 25,
        Stegosaurus: 25,
        Edmontosaurus: 25,
    }

    NPC_INTERVAL: dict[
        type[Austroraptor | Pterodactyl | Velociraptor | Stegosaurus | Edmontosaurus],
        tuple[int, int]
    ] = {
        Austroraptor: (10, 15),
        Pterodactyl: (10, 15),
        Velociraptor: (10, 15),
        Stegosaurus: (10, 15),
        Edmontosaurus: (10, 15),
    }

    NPC: tuple[type[Austroraptor|Pterodactyl|Velociraptor|Stegosaurus|Edmontosaurus], ...] = tuple(NPC_RATE.keys())

    OBSTACLE_RATE: dict[Obstacle.Type, tuple[int, int]] = {
        Obstacle.Type.TREE: 25,
        Obstacle.Type.STONE: 25,
        Obstacle.Type.FERN: 25,
    }

    OBSTACLE_INTERVAL: dict[Obstacle.Type, tuple[int, int]] = {
        Obstacle.Type.TREE: (10, 15),
        Obstacle.Type.STONE: (10, 15),
        Obstacle.Type.FERN: (10, 15),
    }

    OBSTACLES: tuple[Obstacle.Type, ...] = tuple(OBSTACLE_RATE.keys())

    def __init__(self, total_tiles: int) -> None:
        super().__init__(total_tiles)

        self.cycads: BackgroundCycads = BackgroundCycads(ceil(total_tiles * Ground.BLOCK_W / BackgroundCycads.BLOCK_W))
        obj_container.add(self.cycads)