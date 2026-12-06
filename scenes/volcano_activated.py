from objects import Camera
from data_containers import objects as obj_container
from utilities.generators import VolcanoActivatedGenerator
from .level_contract import LevelContract


class VolcanoActivated(LevelContract):
    def __init__(self):
        obj_container.add(Camera())
        super().__init__(VolcanoActivatedGenerator(1000))