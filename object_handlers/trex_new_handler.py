from typing import Callable
import random
from pygame.time import get_ticks
from pygame.mask import Mask

import core.input, core.audio
from objects import *
from data_containers import objects as obj_container, game_data
from utilities import rumble
from .object_handler import ObjectHandler
from .dinosaur_handler import DinosaurHandler

class TRexNewHandler(ObjectHandler, DinosaurHandler):
    EDIBLE_DINOSAURS: tuple[type[Dinosaur], ...] = (
        # Forest
        Velociraptor,
        Austroraptor,
        Pterodactyl,

        # Caves
        Snek,
        Zephyrosaurus,

        # Human Base
        Human,

        # Desert
        Stegosaurus,

        # Meadows
        Edmontosaurus,
    )

    EDIBLE_OBJECTS: tuple[type[FireBerries], ...] = (
        FireBerries,
    )

    REACTIONS_OBSTACLE_SEE: dict[Obstacle.Type, str | None] = {
        Obstacle.Type.CACTUS: None,
        Obstacle.Type.THORNS: None,
        Obstacle.Type.STONE: None,
        Obstacle.Type.TREE: None,
        Obstacle.Type.FERN: None,
        # ... spicy berries
    }

    REACTION_OBJECTS_TOUCH: dict[str, str] = {
        **DinosaurHandler.REACTIONS_OBSTACLE_TOUCH,
        Skyscraper.__name__: "skyscraper_touch",
    }

    @classmethod
    def update(cls, obj: TRexNew) -> None:
        if cls.game_is_over(obj):
            return

        cls.physics(obj)
        cls.read_input(obj)

        update_delta: int = obj.update_delta

        trex_fov: Rect = obj.fov_ahead
        trex_hitbox: Rect = obj.hitbox
        trex_hitbox_bite: Rect = obj.hitbox_bite

        # Accelerating / Slowing down with no external impact
        if obj.vel_x < obj.VEL_X_MIN:
            if trex_hitbox.bottom >= obj_container.get_ground().touch_level:
                accel_x: float = obj.ACCEL_X_PER_MICROSECOND * update_delta
                obj.vel_x = min(obj.vel_x + accel_x, obj.VEL_X_MIN)
        elif obj.vel_x >= obj.VEL_X_MAX:
            accel_x: float = obj.ACCEL_X_PER_MICROSECOND * update_delta
            obj.vel_x = max(obj.vel_x - accel_x, obj.VEL_X_MAX)

        # Blink if invincible
        if obj.invincibility > 0:
            obj.invincibility = max(0, obj.invincibility - update_delta)
            if get_ticks() - obj.last_blink >= obj.BLINK_INTERVAL:
                obj.last_blink = get_ticks()
                obj.visible = not obj.visible
        else:
            obj.visible = True

        # Stop biting
        obj.stop_biting()

        # Reacting to environment
        for other_obj in obj_container.visible().values():
            # Skipping non-MAIN layer, oneself, ground
            if other_obj.LAYER != Layer.MAIN or other_obj is obj or isinstance(other_obj, Ground):
                continue

            # Seeing edible dinosaurs
            if (
                    obj.state != obj.State.BITING
                    and len(obj.poos) < obj.MAX_POOS
                    and trex_fov.overlaps(other_obj.rect)
                    and isinstance(other_obj, cls.EDIBLE_DINOSAURS)
            ):
                obj.start_biting()

            # Seeing edible objects
            if (
                    obj.state != obj.State.BITING
                    and len(obj.poos) < obj.MAX_POOS
                    and trex_fov.overlaps(other_obj.rect)
                    and isinstance(other_obj, cls.EDIBLE_OBJECTS)
            ):
                if isinstance(other_obj, FireBerries):
                    if other_obj.eaten != 1:
                        obj.start_biting()
                else:
                    obj.start_biting()

            # Biting edible dinosaurs
            if (
                obj.is_biting()
                and len(obj.poos) < obj.MAX_POOS
                and isinstance(other_obj, cls.EDIBLE_DINOSAURS)
                and other_obj.invincibility < 1
                and trex_hitbox_bite.overlaps(other_obj.hitbox)
            ):
                other_obj.invincibility = other_obj.INVINCIBILITY_DURATION
                other_obj.health -= 1
                obj.heal(1)

                # Other dinosaur dies if hp below zero (yeah no shit) and restores T-Rex's health & poos
                if other_obj.health <= 0:
                    obj_container.queue_delete(other_obj)

                    # Heavier dinosaurs leave a skeleton
                    if other_obj.weight >= game_data.HEAVY_DINOSAUR_WEIGHT:
                        die_explosion: Explosion = Explosion(
                            spawn=Skeleton.instead_of(other_obj)
                        ).instead_of(other_obj)

                        obj_container.queue_add(die_explosion)

                    if isinstance(other_obj, Stegosaurus):
                        obj.poos.append(game_data.PooType.SPIKY)
                    else:
                        obj.poos.append(game_data.PooType.VANILLA)

                # Other dinosaur bounces forward if not killed
                else:
                    other_obj.vel_x = min(other_obj.VEL_X_MAX * 2, other_obj.vel_x * 2)

                    if other_obj.hitbox.bottom >= obj_container.get_ground().touch_level:
                        other_obj.vel_y = obj.JUMP_ACCEL

            # Biting edible objects
            if (
                    obj.is_biting()
                    and len(obj.poos) < obj.MAX_POOS
                    and isinstance(other_obj, cls.EDIBLE_OBJECTS)
                    and trex_hitbox_bite.overlaps(getattr(other_obj, "hitbox", other_obj.rect))
            ):
                if isinstance(other_obj, FireBerries):
                    if other_obj.eaten != 1:
                        other_obj.eaten = 1
                        obj.poos.append(game_data.PooType.EXPLOSIVE)

            # Skipping obstacles and NPCs if invincible
            if obj.invincibility > 0:
                continue

            if trex_hitbox.overlaps(getattr(other_obj, 'hitbox', other_obj.rect)):
                if cls.are_touching(obj, other_obj):
                    continue
                else:
                    cls.mark_as_touching(obj, other_obj)
            else:
                cls.mark_as_not_touching(obj,other_obj)
                continue

            # Collision with dinosaurs
            if isinstance(other_obj, Dinosaur|Human):
                cls.touch_dinosaur(obj, other_obj)

            # Obstacles
            elif isinstance(other_obj, Obstacle):
                cls.react_to_objects(obj, other_obj)

            # Objects
            elif other_obj.__class__.__name__ in cls.REACTION_OBJECTS_TOUCH:
                cls.react_to_objects(obj, other_obj)

        obj.last_update = get_ticks()

    @classmethod
    def game_is_over(cls, obj: TRexNew) -> bool:
        """
        Check health and play death animation.
        :param obj: T-Rex himself
        :return: ``True`` if T-Rex is dead and the animation is finished, ``False`` otherwise.
        """

        if obj.health > 0:
            return False

        if obj.state != obj.State.DEAD:
            obj.die()
            if obj.vel_y != 0:
                obj.vel_y = obj.JUMP_ACCEL * 2

            return False

        return obj.y >= core.video.get_screen_rect().height

    @classmethod
    def physics(cls, obj: TRexNew) -> None:
        cls.gravity(obj)

        if obj.state == obj.State.DEAD:
            obj.vel_x = 0
            return

        # Horizontal movement
        vel_x_modifier = obj.vel_x_modifier

        if vel_x_modifier >= obj.VEL_X_MODIFIER_MIN and obj.vel_x >= obj.VEL_X_MAX:
            vel_x_modifier = 0

        total_vel_x: float = obj.total_vel_x + vel_x_modifier

        obj.x += total_vel_x / 1000 * obj.update_delta * obj.direction.value[0]

    @classmethod
    def gravity(cls, obj: TRexNew) -> None:
        """
        Small addition to basic gravity method: don't check ground collision if T-Rex is dead
        :param obj:
        :return:
        """

        if obj.state == obj.State.DEAD:
            update_delta: int = obj.update_delta
            fall_accel: float = game_data.GRAVITY_PIXELS * obj.WEIGHT_FACTOR
            obj.vel_y += fall_accel / 1000 * update_delta
            obj.y += obj.vel_y / 1000 * update_delta
        else:
            super().gravity(obj)

    @classmethod
    def react_to_objects(cls, dinosaur: TRexNew, obstacle: Object) -> None:
        if isinstance(obstacle, Obstacle):
            method_list = cls.REACTIONS_OBSTACLE_TOUCH
        else:
            method_list = cls.REACTION_OBJECTS_TOUCH

        method_key: Obstacle.Type | str = obstacle.ob_type if isinstance(obstacle,
                                                                         Obstacle) else obstacle.__class__.__name__
        hitbox = dinosaur.hitbox

        if hitbox.overlaps(obstacle.rect):
            method_name: str = method_list.get(method_key)
            if method_name is None:
                return

            method: Callable | None = getattr(cls, method_name)

            if method is None:
                raise NotImplementedError(f"{cls.__name__}.{method_name}")

            method(dinosaur, obstacle)

    @classmethod
    def read_input(cls, obj: TRexNew) -> None:
        if obj.state == obj.State.DEAD:
            return

        ground: Ground = obj_container.get_ground()
        update_delta: int = obj.update_delta
        accel_x: float = obj.ACCEL_X_MODIFIER_PER_MICROSECOND * update_delta


        if core.input.held("left"):
            if obj.hitbox.bottom >= ground.touch_level:
                obj.vel_x_modifier = max(obj.vel_x_modifier - accel_x, obj.VEL_X_MODIFIER_MIN)
        elif core.input.held("right"):
            if obj.hitbox.bottom >= ground.touch_level:
                obj.vel_x_modifier = min(obj.vel_x_modifier + accel_x, obj.VEL_X_MODIFIER_MAX)
        else:
            if obj.vel_x_modifier > 0:
                obj.vel_x_modifier = max(obj.vel_x_modifier - accel_x, obj.VEL_X_MODIFIER_DEFAULT)
            else:
                obj.vel_x_modifier = min(obj.vel_x_modifier + accel_x, obj.VEL_X_MODIFIER_DEFAULT)


        if core.input.pressed("jump") and obj.rect.bottom >= ground.touch_level:
            obj.vel_y = obj.jump_impulse

        if (
            core.input.pressed("poop")
            and len(obj.poos) > 0
            and get_ticks() - obj.last_pooped_at >= obj.POOP_INTERVAL
        ):
            poo_type = obj.poos.pop()
            obj.last_pooped_at = get_ticks()

            if poo_type == game_data.PooType.EXPLOSIVE:
                new_poo_class = ExplosivePoo
            elif poo_type == game_data.PooType.SPIKY:
                if obj.invincibility < 1:
                    obj.health -= 1
                    obj.invincibility = obj.INVINCIBILITY_DURATION

                new_poo_class = SpikyPoo
            else:
                new_poo_class = Poo

            obj_container.queue_add(
                new_poo_class((obj.hitbox.left, obj.y), TRexNew.POO_WEIGHT)
            )

            # Kick up
            if obj.rect.bottom >= ground.touch_level and obj.vel_y == 0.0:
                obj.vel_y = obj.JUMP_ACCEL/3 / obj.weight_factor - obj.vel_x_modifier
            elif obj.vel_y >= 0:
                obj.vel_y = obj.JUMP_ACCEL/2 / obj.weight_factor - obj.vel_x_modifier

            sound_key: str = random.choice(tuple(f"fart_{idx}" for idx in range(1, 3)))
            core.audio.sound_play(sound_key)

            rumble.Poop.play()

    @classmethod
    def touch_dinosaur(cls, trex: TRexNew, dinosaur: Dinosaur|Human) -> None:
        # Hurt when falling on a stegosaurus:
        if isinstance(dinosaur, Stegosaurus) and trex.vel_y > 0 and trex.hitbox.bottom <= obj_container.get_ground().touch_level:
            trex.health -= 1
            trex.invincibility = trex.INVINCIBILITY_DURATION
            rumble.Damage.play()

        # If a dinosaur is smol, Super Mario Brothers the sucker
        if dinosaur.weight < game_data.HEAVY_DINOSAUR_WEIGHT:
            flatten_hitbox = trex.hitbox_flatten
            dinosaur_hitbox = dinosaur.hitbox

            if (
                    trex.vel_y > 0
                    and flatten_hitbox.overlaps(dinosaur_hitbox)
                    and flatten_hitbox.bottom >= dinosaur_hitbox.top - dinosaur_hitbox.height / 3
                    and dinosaur.rect.bottom >= obj_container.get_ground().touch_level
            ):
                obj_container.queue_delete(dinosaur)
                obj_container.queue_add(FlattenedObject.instead_of(dinosaur))
        # Otherwise, bounce
        else:
            cls.bounce(
                trex,
                dinosaur,
                dinosaur.rect.center_x > trex.hitbox.center_x,
                trex.vel_x * 1.25,
                trex.jump_impulse if trex.vel_y > 0 else None
            )

    @classmethod
    def cactus_touch(cls, dinosaur: TRexNew, cactus: Obstacle) -> None:
        # Hurt
        dinosaur.health -= 1
        dinosaur.invincibility = dinosaur.INVINCIBILITY_DURATION
        rumble.Damage.play()

        # If jumping on the cactus, boost
        cls.bounce(
            dinosaur,
            cactus,
            cactus.rect.center_x > dinosaur.hitbox.center_x,
            dinosaur.vel_x * 1.25,
            dinosaur.jump_impulse if dinosaur.vel_y > 0 else None
        )

    @classmethod
    def thorns_touch(cls, dinosaur: TRexNew, thorns: Obstacle) -> None:
        # Slow down
        cls.fern_touch(dinosaur, thorns)

        # Hurt
        dinosaur.health -= 1
        dinosaur.invincibility = dinosaur.INVINCIBILITY_DURATION
        rumble.Damage.play()

        # Jump in pain
        if dinosaur.vel_y >= 0:
            dinosaur.vel_y = dinosaur.jump_impulse * 0.5

    @classmethod
    def stone_touch(cls, dinosaur: TRexNew, stone: Obstacle) -> None:
        # TRex can go past stones safely if threading slowly (also, ignore when thrown bock)
        vel_x_modifier = dinosaur.vel_x_modifier

        if vel_x_modifier >= dinosaur.VEL_X_MODIFIER_MIN and dinosaur.vel_x >= dinosaur.VEL_X_MAX:
            vel_x_modifier = 0

        total_vel_x = dinosaur.total_vel_x + vel_x_modifier

        if total_vel_x <= dinosaur.VEL_X_MIN:
            return

        vel_x = dinosaur.vel_x

        if dinosaur.hitbox.bottom >= obj_container.get_ground().touch_level:
            vel_y = dinosaur.JUMP_ACCEL * 0.3
        else:
            vel_y = dinosaur.JUMP_ACCEL * 0.5

        vel_x *= 1.2

        cls.bounce(dinosaur, stone, False, vel_x, vel_y)


    @classmethod
    def tree_touch(cls, dinosaur: TRexNew, tree: Obstacle) -> None:
        cls.bounce(
            dinosaur,
            tree,
            tree.rect.center_x > dinosaur.hitbox.center_x,
            dinosaur.vel_x * 1.2,
            dinosaur.jump_impulse if dinosaur.vel_y >= 0 else dinosaur.vel_y,
        )

        dinosaur.vel_x_modifier = dinosaur.VEL_X_MODIFIER_MIN


    @classmethod
    def fern_touch(cls, dinosaur: TRexNew, fern: Obstacle) -> None:
        dinosaur.vel_x = min(dinosaur.vel_x, dinosaur.VEL_X_MIN/2)

    @classmethod
    def skeleton_touch(cls, dinosaur: TRexNew, skeleton: Skeleton) -> None:
        if skeleton.is_invincible():
            return

        trex_hitbox = dinosaur.hitbox
        skeleton_hitbox = skeleton.rect

        # If falling from above, boost (always go forward)
        if (
                dinosaur.vel_y >= 0
                and trex_hitbox.bottom < obj_container.get_ground().touch_level
                and trex_hitbox.bottom <= skeleton_hitbox.top
        ):
            vel_x = dinosaur.vel_x * 1.25
            vel_y = dinosaur.jump_impulse / 2

            cls.bounce(dinosaur, skeleton, False, vel_x, vel_y)
        else: # Bounce back
            cls.bounce_back(dinosaur, skeleton, dinosaur.vel_x * 1.25, dinosaur.jump_impulse)


        # Destroy the skeleton
        explosion = Explosion().instead_of(skeleton)
        obj_container.queue_delete(skeleton)
        obj_container.queue_add(explosion)

    @classmethod
    def geyser_touch(cls, dinosaur: TRexNew, geyser: Geyser) -> None:
        if not geyser.erupting:
            return

        dinosaur.health -= 1
        dinosaur.invincibility = dinosaur.INVINCIBILITY_DURATION
        rumble.Damage.play()

        cls.bounce(
            dinosaur,
            geyser,
            geyser.rect.center_x > dinosaur.hitbox.center_x,
            dinosaur.vel_x * 1.15,
            dinosaur.jump_impulse if dinosaur.vel_y >= 0 else dinosaur.vel_y,
        )

    @classmethod
    def skyscraper_touch(cls, dinosaur: TRexNew, skyscraper: Skyscraper) -> None:
        if skyscraper.invincibility > 0 or skyscraper.health <= 0:
            return

        dinosaur_mask = Mask(TRexNew.SIZE, True)

        offset = (
            skyscraper.x - dinosaur.x,
            skyscraper.y - dinosaur.y
        )

        coll = dinosaur_mask.overlap(skyscraper.bit_mask, offset)
        if coll is not None:
            skyscraper.health -= 1
            skyscraper.invincibility = Skyscraper.MAX_INVINCIBILITY
            cls.bounce_back(dinosaur, skyscraper, dinosaur.VEL_X_MIN * 1.5, dinosaur.JUMP_ACCEL/2)
        else:
            cls.mark_as_not_touching(dinosaur, skyscraper)

    @classmethod
    def bounce(
            cls,
            dinosaur: TRexNew,
            obstacle: Object,
            opposite_dir: bool,
            override_vel_x: float | None = None,
            override_jump: float | None = None,
    ) -> None:
        vel_x = override_vel_x if override_vel_x is not None else dinosaur.total_vel_x / 5
        vel_y = override_jump

        if vel_y is None:
            jump_impulse = dinosaur.JUMP_ACCEL * dinosaur.weight_factor - dinosaur.vel_x_modifier
            poo_penalty = len(dinosaur.poos) * dinosaur.POO_WEIGHT
            vel_y = (jump_impulse + poo_penalty) / 4

        cur_vel_modifier = 1 if vel_x >= 0 else -1
        limited_vel = min(dinosaur.VEL_X_MAX * 1.65, abs(vel_x)) * cur_vel_modifier


        dinosaur.vel_x = limited_vel * (-1 if opposite_dir else 1)
        dinosaur.vel_y = vel_y

        rumble.Bounce.play()


    @classmethod
    def bounce_back(
            cls,
            dinosaur: TRexNew,
            obstacle: Object,
            override_vel_x: float | None = None,
            override_jump: float | None = None,
    ) -> None:
        cls.bounce(dinosaur, obstacle, True, override_vel_x, override_jump)