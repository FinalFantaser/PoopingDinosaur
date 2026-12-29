from pygame.time import get_ticks
from objects import Tumbleweed
from utilities import rumble
from .object_handler import ObjectHandler
from data_containers import objects as obj_container


class TumbleweedHandler(ObjectHandler):
    @classmethod
    def update(cls, obj: Tumbleweed):

        if cls.delete_if_passed_camera(obj):
            return

        cls.physics(obj)

        if obj.hitbox.bottom >= obj_container.get_ground().touch_level:
            obj.vel_y = obj.JUMP_ACCEL

        obj.rotate()

        player = obj_container.get_player()

        if player.hitbox.overlaps(obj.hitbox):
            if player.invincibility < 1:
                player.health -= 1
                player.invincibility = player.INVINCIBILITY_DURATION
                player.vel_x = -player.VEL_X_MIN
                player.vel_y = player.JUMP_ACCEL
                rumble.Damage.play()

        obj.last_update = get_ticks()

