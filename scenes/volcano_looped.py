from objects import Camera
from data_containers import objects as obj_container
from utilities.generators import VolcanoLoopedGenerator
from .level_contract import LevelContract


class VolcanoLooped(LevelContract):
    def __init__(self):
        obj_container.add(Camera())
        super().__init__(VolcanoLoopedGenerator(1000))