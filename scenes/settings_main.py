from pygame.time import get_ticks
import core.input
from .scene import Scene
from objects.gui import Menu
from objects import Rect

class SettingsMain(Scene):
    def __init__(self) -> None:
        super().__init__()

        self.menu = Menu(
            title="menu_settings",
            entries=[
                "menu_settings_video",
                "menu_settings_audio",
                "menu_settings_controls",
                "menu_back",
            ]
        )

        self.viewpoint = Rect(0,0,1,1)

        self.scenes: dict[str, str] = {
            "menu_settings_video": "SettingsVideo",
            "menu_settings_audio": "SettingsAudio",
            "menu_settings_controls": "SettingsControls",
            "menu_back": "MainMenu",
        }

    def draw_gui(self) -> None:
        self.menu.draw(self.viewpoint)

    def read_input(self) -> None:
        curr_ticks = get_ticks()

        if curr_ticks - self.menu.last_update >= self.menu.INPUT_READ_INTERVAL:
            self.menu.last_update = curr_ticks

            if core.input.held("down"):
                self.menu.next()
            elif core.input.held("up"):
                self.menu.prev()


        if core.input.pressed("back"):
            self.done = True
            self.next_scene = "MainMenu"
        elif core.input.pressed("confirm") or core.input.pressed("poop"):
            self.done = True
            self.next_scene = self.scenes[self.menu.value]