from pygame.time import get_ticks
from objects import TRexNew, Poo, Edmontosaurus, Obstacle
from data_containers import objects as obj_container, game_data
from .object_handler import ObjectHandler
from .dinosaur_handler import DinosaurHandler

class EdmontosaurusHandler(ObjectHandler, DinosaurHandler):
    @classmethod
    def update(cls, obj: Edmontosaurus):
        if cls.delete_if_passed_camera(obj):
            return

        cls.physics(obj)
        cls.clear_unexistent_touches(obj)

        if obj.state == obj.State.RUNNING:
            cls.accelerate(obj)

        # React to environment
        for other_obj in obj_container.visible().values():
            if cls.skip_irrelevant_object(
                    obj,
                    other_obj,
                    (
                        not obj.fov_around.overlaps(other_obj.rect),
                        not isinstance(other_obj, (TRexNew, Poo, Obstacle))
                    )
            ):
                continue

            if isinstance(other_obj, TRexNew):
                cls.react_to_hunter(obj, other_obj)
            else:
                cls.react_to_objects(obj, other_obj)

        obj.last_update = get_ticks()

    @classmethod
    def fern_see(cls, dinosaur: Edmontosaurus, fern: Obstacle) -> None:
        pass

    @classmethod
    def fern_touch(cls, dinosaur: Edmontosaurus, fern: Obstacle) -> None:
        pass

    @classmethod
    def stone_see(cls, dinosaur: Edmontosaurus, stone: Obstacle) -> None:
        pass

    @classmethod
    def stone_touch(cls, dinosaur: Edmontosaurus, stone: Obstacle) -> None:
        pass