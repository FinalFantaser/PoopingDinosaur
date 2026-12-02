from pygame.time import get_ticks
from objects import Rect, Layer, Direction, Object, Ground, Camera, Stegosaurus
from .object_handler import ObjectHandler
from data_containers import objects as obj_container, game_data
from .dinosaur_handler import DinosaurHandler

class StegosaurusHandler(ObjectHandler, DinosaurHandler):
    @classmethod
    def update(cls, obj: Stegosaurus):
        if cls.delete_if_passed_camera(obj):
            return

        cls.physics(obj)

        if obj.state == obj.State.DEAD:
            return

        curr_time = get_ticks()

        if obj.state == obj.State.IDLE:
            if curr_time >= obj.next_turn:
                obj.direction = obj.direction.opposite()
                obj.state = obj.state.RUNNING
                obj.vel_x = obj.VEL_X_MIN * obj.direction.value[0]
                obj.calc_next_x()
        elif obj.state == obj.State.RUNNING:
            if obj.rect.left <= obj.next_x if obj.direction == Direction.LEFT else obj.rect.right >= obj.next_x:
                obj.state = obj.State.IDLE
                obj.vel_x = 0
                obj.curr_frame = 0
                obj.calc_next_turn()

        obj.last_update = get_ticks()

