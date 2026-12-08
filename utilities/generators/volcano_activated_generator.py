from objects import Mountains, Volcano, Tumbleweed, Tornado, VolcanoActivator, FireBerries, Object
from data_containers import objects as obj_container
from .desert_generator import DesertGenerator


class VolcanoActivatedGenerator(DesertGenerator):
    OBJECT_RATE: dict[
        type[Tumbleweed|Tornado|VolcanoActivator|FireBerries],
        int
    ] = {
        **DesertGenerator.OBJECT_RATE,
        VolcanoActivator: 100,
        FireBerries: 75,
    }

    OBJECT_INTERVAL: dict[type[
        Tumbleweed|Tornado|VolcanoActivator|FireBerries],
        tuple[int, int]
    ] = {
        **DesertGenerator.OBJECT_INTERVAL,
        VolcanoActivator: (10, 25),
        FireBerries: (10, 25),
    }

    OBJECTS: tuple[type[Tumbleweed|Tornado|VolcanoActivator|FireBerries], ...] = tuple(OBJECT_RATE.keys())

    def __init__(self, total_tiles: int) -> None:
        super().__init__(total_tiles)
        obj_container.delete(obj_container.get(Mountains.ID))
        obj_container.add(Volcano(False))

    def objects(self) -> Object|None:
        new_obj = super().objects()
        if isinstance(new_obj, VolcanoActivator):
            new_obj.y = obj_container.get_ground().touch_level