from .poo import Poo


class SpikyPoo(Poo):
    TEXTURE_NAME: str = "poo_spiky.png"
    TOTAL_FRAMES: int = 1
    ANIM_INTERVAL: int = 0

    def animate(self):
        pass