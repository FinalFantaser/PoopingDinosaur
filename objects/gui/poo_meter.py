from pygame import Rect as PygameRect
import core.paths
import core.video
from objects.object import Rect, Object, Layer


class PooMeter(Object):
    __slots__ = *Object.__slots__, "stock"

    LAYER: Layer = Layer.GUI
    HANDLER_NAME: str | None = "PooMeterHandler"
    ID: str = "gui_poo_meter"
    SIZE_POO: tuple[float, float] = 16, 16
    SIZE_METER: tuple[float, float] = SIZE_POO[0] * 5, 16
    POS: tuple[float, float] = SIZE_POO[0]/2, core.video.get_screen_rect().bottom - SIZE_METER[1] * 1.5
    TEXTURES: dict[int, str] = {
        1: "poo.png",
        2: "poo_spiky.png",
        # 3: "poo_explosive.png"
    }
    POO_DRAW_RECT: PygameRect = PygameRect((0, 0), SIZE_POO)

    def __init__(self, stock: list[int]) -> None:
        super().__init__(
            id=self.ID,
            pos=self.POS,
            size=self.SIZE_METER,
        )

        for texture_name in self.TEXTURES.values():
            core.video.texture_load(core.paths.TEXTURES / texture_name, texture_name)

        self.stock: list[int] = stock


    def draw(self, viewpoint: Rect) -> None:
        if len(self.stock) < 1:
            return

        draw_x: float = self.POS[0]
        for poo_type in self.stock:
            core.video.texture_blit(
                self.TEXTURES[poo_type],
                (draw_x, self.POS[1]),
                self.POO_DRAW_RECT
            )
            draw_x += self.SIZE_POO[0] * 1.5