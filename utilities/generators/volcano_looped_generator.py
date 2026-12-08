from objects import Mountains, Volcano, Object
from data_containers import objects as obj_container
from .desert_generator import DesertGenerator


class VolcanoLoopedGenerator(DesertGenerator):
    def __init__(self, total_tiles: int) -> None:
        super().__init__(total_tiles)
        obj_container.delete(obj_container.get(Mountains.ID))
        obj_container.add(Volcano(True))