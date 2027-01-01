from .menu import Menu


class PauseMenu(Menu):
    ID: str = "pause_menu"

    def __init__(self) -> None:
        super().__init__(title="menu_pause", entries=[
            "menu_pause",
            "menu_resume",
            "menu_quit",
        ])