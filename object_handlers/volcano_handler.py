from pygame.time import get_ticks
from objects import Volcano, Lava
from utilities import rumble
from .object_handler import ObjectHandler
from data_containers import objects as obj_container, game_data


class VolcanoHandler(ObjectHandler):
    @classmethod
    def update(cls, obj: Volcano):
        curr_ticks = get_ticks()

        if obj.is_erupting:
            obj_container.get_camera().shake()
            if curr_ticks >= obj.started_erupting_at + obj.ERUPTION_DURATION:
                obj.stop_erupting()
        else:
            obj_container.get_camera().stop_shaking()
            if obj.looped and curr_ticks >= obj.next_eruption_at:
                obj.erupt()
                obj_container.queue_add(
                    Lava((
                        obj_container.get_camera().x - Lava.WIDTH,
                        obj_container.get_ground().touch_level - Lava.HEIGHT,
                    ))
                )

                rumble.Volcano.play(obj.ERUPTION_DURATION)

        obj.last_update = get_ticks()

