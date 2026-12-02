from pygame.time import get_ticks
from objects import Rect, Layer, Direction, Object, Ground, Camera, Volcano
from .object_handler import ObjectHandler
from data_containers import objects as obj_container, game_data


class VolcanoHandler(ObjectHandler):
    @classmethod
    def update(cls, obj: Volcano):
        curr_ticks = get_ticks()

        if obj.is_erupting:
            if curr_ticks >= obj.started_erupting_at + obj.ERUPTION_DURATION:
                obj.stop_erupting()
        else:
            if obj.looped and curr_ticks >= obj.next_eruption_at:
                obj.erupt()
                # ... Spawn lava

        obj.last_update = get_ticks()

