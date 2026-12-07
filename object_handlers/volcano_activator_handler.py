from pygame.time import get_ticks
from objects import Rect, Layer, Direction, Object, Ground, Camera, Volcano, VolcanoActivator
from .object_handler import ObjectHandler
from data_containers import objects as obj_container, game_data


class VolcanoActivatorHandler(ObjectHandler):
    @classmethod
    def update(cls, obj: VolcanoActivator):
        time_delta = obj.update_delta

        volcano = obj_container.get(Volcano.ID)
        if volcano is None:
            return



        obj.last_update = get_ticks()

