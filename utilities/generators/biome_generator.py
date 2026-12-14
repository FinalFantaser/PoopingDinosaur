from random import randint, choice
import core.video
from objects import (
    Object,
    Camera,
    Ground,
    Cloud,
    Obstacle,
    Pterodactyl,
)


from data_containers import objects as obj_container
from data_containers.objects import Filter as ObjectFilter


class BiomeGenerator:
    """
    Basic generator for biomes allowing placing objects, NPCs and decorations.
    These generators are mainly intended to facilitate generation of repeating patterns.

    Attributes:
        CLOUD_INTERVAL: Interval between clouds.
        SKY_CENTER_LINE: Vertical center of the skybox.
        CLOUD_RATE: Determines how frequently clouds are placed.
        NPC_RATE: Determines how frequently NPCs are placed depending on their type.
        NPC_INTERVAL: Determines how frequently NPCs are placed.
        NPC_LIMIT: How many NPCs of specific type may exist on screen.
        NPC: set of NPCs to be randomly picked from.
        OBSTACLE_RATE: Determines how frequently obstacles are placed depending on their type.
        OBSTACLE_INTERVAL: Determines how frequently NPCs are placed.
        OBSTACLES: set of obstacles to be randomly picked from.

        camera: Game camera. Obtained via data_containers.objects.get_camera()
        ground: Ground. Obtained via data_containers.objects.get_ground()
        last_bg3_pos: Position of the last BACKGROUND_3 layer object placed.
        last_bg2_pos: Position of the last BACKGROUND_2 layer object placed.
        last_fg1_pos: Position of the last FOREGROUND_1 layer object placed.
        last_fg2_pos: Position of the last FOREGROUND_2 layer object placed.
        last_cloud_pos: Position of the last cloud placed.
        last_npc_pos: Position of the last NPC placed.
        last_obstacle_pos: Position of the last obstacle placed.

    Args:
        total_tiles: Size of the generated biome in ground tiles.
    """

    CLOUD_INTERVAL: tuple[int, int] = 2, 4
    BACKGROUND_3_INTERVAL: tuple[int, int] = 0, 0
    BACKGROUND_2_INTERVAL: tuple[int, int] = 0, 0
    FOREGROUND_1_INTERVAL: tuple[int, int] = 0, 0
    FOREGROUND_2_INTERVAL: tuple[int, int] = 0, 0

    BACKGROUND_3_RATE: int = 0
    BACKGROUND_2_RATE: int = 0
    FOREGROUND_1_RATE: int = 0
    FOREGROUND_2_RATE: int = 0

    SKY_CENTER_LINE: float = core.video.get_screen_rect().height/4
    CLOUD_RATE: int = 85

    NPC_RATE: dict[type[Object], int] = {}
    NPC_INTERVAL: dict[type[Object], tuple[int ,int]] = {}
    NPC_LIMIT: dict[type[Object], int] = {}
    NPC: tuple[type[Object], ... ] = ()

    OBSTACLE_RATE: dict[Obstacle.Type, int] = {}
    OBSTACLE_INTERVAL: tuple[int, int] = 10, 15
    OBSTACLES: tuple[Obstacle.Type, ...] = ()

    OBJECT_RATE: dict[type[Object], int] = {}
    OBJECT_INTERVAL: dict[type[Object], tuple[int, int]] = {}
    OBJECTS: tuple[type[Object], ...] = tuple()

    def __init__(self, total_tiles: int) -> None:
        self.camera: Camera = obj_container.get_camera()
        self.ground: Ground = Ground(total_tiles)
        obj_container.add(self.ground)

        self.last_bg3_pos: tuple[float, float] = 0, 0
        self.last_bg2_pos: tuple[float, float] = 0, 0
        self.last_fg1_pos: tuple[float, float] = 0, 0
        self.last_fg2_pos: tuple[float, float] = 0, 0

        self.last_cloud_pos: tuple[float, float] = self.camera.x - Cloud.SIZE[0], self.SKY_CENTER_LINE
        self.last_obstacle_pos: tuple[float, float] = 0, 0
        self.last_object_pos: tuple[float, float] = 0, 0
        self.last_npc_pos: tuple[float, float] = 0, 0

    def put_on_ground(self, obj: Object) -> None:
        """Puts object's bottom to generator's ground touch level"""
        obj.rect.bottom = self.ground.touch_level

    def generate(self) -> None:
        """Wrapper calling generating methods for all layers, obstacles and NPCs."""
        self.background_3()
        self.background_2()
        self.foreground_1()
        self.foreground_2()
        self.obstacles()
        self.objects()
        self.npc()

    def clouds(self) -> None:
        """Generate clouds in the sky as the camera moves along."""
        edge: float = self.camera.right + Cloud.SIZE[0]
        draw_x: float = max(self.last_cloud_pos[0], self.camera.left - Cloud.SIZE[0])

        while draw_x < edge:
            if draw_x - self.last_cloud_pos[0] >= randint(*self.CLOUD_INTERVAL) * Cloud.SIZE[0]:
                if randint(0, 100) >= self.CLOUD_RATE:
                    new_cloud: Cloud = Cloud((
                        draw_x,
                        self.SKY_CENTER_LINE + Cloud.SIZE[1] * choice([-1, 1])
                    ))

                    obj_container.queue_add(new_cloud)

                    self.last_cloud_pos = new_cloud.pos
            draw_x += Cloud.SIZE[0]


    def background_3(self):
        """Creates objects at the BACKGROUND_3 layer"""
        self.clouds()

    def background_2(self):
        """Creates objects at the BACKGROUND_2 layer"""
        pass

    def foreground_1(self):
        """Creates objects at the FOREGROUND_1 layer"""
        pass

    def foreground_2(self):
        """Creates objects at the FOREGROUND_2 layer"""
        pass

    def obstacles(self):
        """Creates obstacles within vicinity"""
        if len(self.OBSTACLES) < 1:
            return

        end: float = self.camera.right
        draw_x: float = max(self.last_obstacle_pos[0], self.camera.left)

        while draw_x < end:
            multiplier: int = 1

            ob_type: Obstacle.Type = choice(self.OBSTACLES)

            if randint(0, 100) >= self.OBSTACLE_RATE[ob_type]:
                new_obstacle: Obstacle = Obstacle(
                    ob_type,
                    (draw_x, 0)
                )
                new_obstacle.rect.bottom = self.ground.touch_level

                obj_container.queue_add(new_obstacle)

                self.last_obstacle_pos = new_obstacle.pos

                multiplier = randint(*self.OBSTACLE_INTERVAL)

            draw_x += multiplier * Ground.BLOCK_W
            self.last_obstacle_pos = draw_x, self.last_obstacle_pos[1]

    def objects(self) -> Object|None:
        if len(self.OBJECTS) < 1:
            return None

        obj_class: type[Object] = choice(self.OBJECTS)
        interval = randint(*self.OBJECT_INTERVAL[obj_class]) * self.ground.BLOCK_W
        rate = self.OBJECT_RATE[obj_class]

        if rate > 0:
            create = self.camera.right - self.last_object_pos[0] >= interval and randint(0, 100) <= rate
        else:
            create = False

        if not create:
            return None

        new_object = obj_class(pos=(self.camera.right + 1, 0))
        self.put_on_ground(new_object)
        self.last_object_pos = new_object.pos
        obj_container.queue_add(new_object)

        return new_object

    def npc(self) -> Object|None:
        """Creates NPCs within vicinity"""
        if len(self.NPC) < 1:
            return None

        npc_class: type[Object] = choice(self.NPC)
        interval = randint(*self.NPC_INTERVAL[npc_class]) * self.ground.BLOCK_W
        rate = self.NPC_RATE[npc_class]

        if rate > 0:
            create = self.camera.right - self.last_npc_pos[0] >= interval and randint(0, 100) <= rate
        else:
            create = False

        if npc_class in self.NPC_LIMIT:
            found_npc = obj_container.find(
                ObjectFilter(
                    obj_type=npc_class,
                    return_type=set,
                    limit=self.NPC_LIMIT[npc_class]
                )
            )

            if found_npc is None:
                limit_ok = True
            elif isinstance(found_npc, set):
                limit_ok = len(found_npc) < self.NPC_LIMIT[npc_class]
            else:
                limit_ok = False
        else:
            limit_ok = True

        if create and limit_ok:
            new_npc = npc_class(pos=(
                self.camera.right + 1,
                Pterodactyl.MAX_ALTITUDE if npc_class is Pterodactyl else self.ground.touch_level - npc_class.SIZE[1],
            ))

            self.last_npc_pos = new_npc.pos
            obj_container.queue_add(new_npc)

            return new_npc
        else:
            return None