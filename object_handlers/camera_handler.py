from random import randint
from objects import Camera, Ground, TRex
from data_containers import objects as obj_container
from object_handlers.object_handler import ObjectHandler


class CameraHandler(ObjectHandler):
    @classmethod
    def update(cls, obj: Camera) -> None:
        ground: Ground = obj_container.get(Ground.ID)
        allosaurus: TRex = obj_container.get(TRex.ID)

        obj.rect.center_x = allosaurus.rect.center_x + obj.rect.width/4

        if obj.rect.left < ground.rect.left:
            obj.rect.left = ground.rect.left
        elif obj.rect.right > ground.rect.right:
            obj.rect.right = ground.rect.right

        obj.y = 0

        if obj.is_shaking:
            obj.x += randint(*obj.SHAKE_RANGE)
            obj.y += randint(*obj.SHAKE_RANGE)