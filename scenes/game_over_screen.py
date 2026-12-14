import random
import pygame.time
from pygame import Surface
import core
from objects import Rect
from data_containers import game_data
from utilities import BallBuster, BallBusterSelector
from scenes.scene import Scene


class GameOverScreen(Scene):
    INPUT_INTERVAL: int = 125

    def __init__(self):
        super().__init__()
        self.fps = 30

        if game_data.game_over_screen is None or game_data.game_over_ball_buster is None:
            ball_buster = BallBuster()
            game_data.game_over_screen = game_data.game_over_screen or ball_buster.picture
            game_data.game_over_ball_buster = game_data.game_over_ball_buster or ball_buster.text

        self.picture: str = game_data.game_over_screen
        self.pic_rect: Rect = Rect(0, 0, *BallBusterSelector.IMAGE_SIZE)
        self.pic_rect.center = core.video.get_screen_rect().center
        core.video.texture_load(core.paths.TEXTURES / self.picture, self.picture)

        self.labels: dict[str, Surface] = {
            "game_over": core.gui.text_render(core.localization.translate("game_over")),
            "ball_buster": core.gui.text_render(core.localization.translate(game_data.game_over_ball_buster)),
        }

        self.labels_pos: dict[str, tuple[float, float]] = {
            "game_over": (
                    self.pic_rect.center[0] - self.labels["game_over"].get_width()/2,
                    self.pic_rect.top - core.gui.MARGIN[1] - self.labels["game_over"].get_height(),
            ),

            'ball_buster': (
                    self.pic_rect.center[0] - self.labels["ball_buster"].get_width() / 2,
                    self.pic_rect.bottom + core.gui.MARGIN[1],
            )
        }

    def on_finish(self) -> None:
        core.video.texture_remove(self.picture)

    def draw_gui(self) -> None:
        for key, label in self.labels.items():
            core.video.texture_blit(label, self.labels_pos[key])

        frame: Rect = Rect(
            self.pic_rect.x - 1,
            self.pic_rect.y - 1,
            self.pic_rect.width + 2,
            self.pic_rect.height + 2,
        )
        core.video.draw_rect(frame.to_pygame_rect(), core.gui.COLOR_TEXT, 1)

        core.video.texture_blit(self.picture, self.pic_rect.pos)

    def read_input(self) -> None:
        if pygame.time.get_ticks() - core.input.last_pressed_at() < self.INPUT_INTERVAL:
            return

        if core.input.pressed("confirm") or core.input.pressed("poop") or core.input.pressed("back"):
            self.done = True
            self.next_scene = 'SelectGameMode'