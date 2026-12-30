from pygame.time import get_ticks
from objects import Camera, TRexNew, Skeleton, Tornado, Lava, Explosion, Dinosaur, VolcanoActivator
from .object_handler import ObjectHandler
from data_containers import objects as obj_container, game_data
from utilities import BallBusterSelector, rumble


class LavaHandler(ObjectHandler):
    INDESTRUCTIBLE: tuple[
        type[
            Camera
            |Explosion
            |Skeleton
            |VolcanoActivator
            |Tornado
        ],
        ...
    ] = (
            Camera,
            Explosion,
            Skeleton,
            VolcanoActivator,
    )

    @classmethod
    def update(cls, obj: Lava):
        if cls.delete_if_passed_camera(obj):
            return

        cls.physics(obj)

        for other_obj in obj_container.main_layer().values():
            if isinstance(other_obj, cls.INDESTRUCTIBLE):
                continue

            if other_obj is obj:
                continue

            if not getattr(other_obj, "hitbox", other_obj.rect).overlaps(obj.rect):
                continue

            if getattr(other_obj, "invincibility", 0) > 0:
                continue

            if isinstance(other_obj, TRexNew):
                other_obj.health -= 1
                other_obj.invincibility = other_obj.INVINCIBILITY_DURATION
                other_obj.vel_y = other_obj.JUMP_ACCEL * 0.75

                rumble.Damage.play()

                if other_obj.health <= 0:
                    BallBusterSelector.by_object(obj)
            else:
                obj_container.queue_delete(other_obj)
                if isinstance(other_obj, Dinosaur) and other_obj.weight >= game_data.HEAVY_DINOSAUR_WEIGHT:
                    spawn = Skeleton.instead_of(other_obj)
                else:
                    spawn = None

                explosion = Explosion(spawn=spawn).instead_of(other_obj)

                obj_container.queue_add(explosion)

        obj.last_update = get_ticks()

    @classmethod
    def delete_if_passed_camera(cls, obj: Lava) -> bool:
        if obj.x > obj_container.get_camera().right:
            obj_container.queue_delete(obj)
            return True

        return False