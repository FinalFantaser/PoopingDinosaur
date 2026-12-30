from pygame.time import get_ticks
from objects import Tornado
from data_containers import objects as obj_container
from utilities.rumble import Bounce as BounceRumble
from .object_handler import ObjectHandler


class TornadoHandler(ObjectHandler):
    @classmethod
    def update(cls, obj: Tornado):
        if cls.delete_if_passed_camera(obj):
            return

        time_delta = obj.update_delta
        obj.x += obj.VEL_X/1000 * time_delta
        ground = obj_container.get_ground()

        suction_area = obj.suction_area

        for dinosaur in obj_container.dinosaurs().values():
            if not suction_area.overlaps(dinosaur.hitbox):
                continue

            if dinosaur.hitbox.x > obj.suction_area.right:
                continue

            if dinosaur.invincibility > 0:
                continue

            dinosaur.vel_x = max(dinosaur.VEL_X_MAX * 1.5, dinosaur.vel_y + obj.SUCTION_FORCE_X)
            dinosaur.vel_y = dinosaur.JUMP_ACCEL
            BounceRumble.play()

        obj.last_update = get_ticks()

