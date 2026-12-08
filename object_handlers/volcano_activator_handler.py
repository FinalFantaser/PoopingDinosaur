from pygame.time import get_ticks
from objects import Rect, Layer, Direction, Object, Ground, Camera, Volcano, VolcanoActivator, Poo, ExplosivePoo, Explosion, Lava
from .object_handler import ObjectHandler
from data_containers import objects as obj_container, game_data
from data_containers.objects import Filter as ObjectFilter

class VolcanoActivatorHandler(ObjectHandler):
    @classmethod
    def update(cls, obj: VolcanoActivator):
        volcano = obj_container.get(Volcano.ID)
        if volcano is None or volcano.looped:
            return


        poo: Poo|ExplosivePoo|None = obj_container.find(ObjectFilter(obj_type=Poo, rect=obj.rect))

        if poo is None:
            return

        print(poo)

        obj_container.queue_delete(poo)
        obj_container.queue_add(Explosion().instead_of(poo))

        if isinstance(poo, ExplosivePoo) and not volcano.is_erupting:
            volcano.erupt()
            obj_container.queue_add(
                Lava((
                    obj_container.get_camera().x - Lava.WIDTH,
                    obj_container.get_ground().touch_level - Lava.HEIGHT,
                ))
            )

        obj.last_update = get_ticks()

