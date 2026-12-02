from pygame.time import get_ticks
from objects import TRexNew, Lava, Explosion
from .object_handler import ObjectHandler
from data_containers import objects as obj_container


class LavaHandler(ObjectHandler):
    @classmethod
    def update(cls, obj: Lava):
        if cls.delete_if_passed_camera(obj):
            return

        cls.physics(obj)

        for other_obj in obj_container.main_layer().values():
            if other_obj is obj:
                continue

            if not getattr(other_obj, "hitbox", other_obj.rect).overlaps(obj.rect):
                continue

            if isinstance(other_obj, TRexNew):
                if other_obj.invincibility < 1:
                    other_obj.health -= 1
                    other_obj.invincibility = other_obj.INVINCIBILITY_DURATION
                    other_obj.vel_y = other_obj.JUMP_ACCEL * 0.75
            else:
                obj_container.queue_delete(other_obj)
                obj_container.queue_add(Explosion().instead_of(other_obj))

        obj.last_update = get_ticks()

    @classmethod
    def delete_if_passed_camera(cls, obj: Lava) -> bool:
        if obj.x > obj_container.get_camera().x:
            obj_container.queue_delete(obj)
            return True

        return False