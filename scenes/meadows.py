from objects import Camera
from data_containers import objects as obj_container
from utilities.generators import MeadowGenerator
from .level_contract import LevelContract


class Meadows(LevelContract):
    def __init__(self):
        obj_container.add(Camera())
        super().__init__(MeadowGenerator(1000))