import core.video
import core.gui
import core.localization
from objects.object import Layer, Rect, Object


class Label(Object):
    __slots__ = Object.__slots__ + (
        "key",
        "color",
    )

    LAYER: Layer = Layer.GUI
    ID_STUB: str = "label_%s"

    def __init__(
            self,
            key: str,
            pos: tuple[float, float] = (0, 0),
            color: str = core.gui.COLOR_TEXT,
    ) -> None:
        id = self.ID_STUB % key
        if not core.video.texture_has(id):
            core.video.texture_add(
                surface=core.gui.text_render(
                    core.localization.translate(key),
                    color
                ),
                key=id
            )

        super().__init__(
            id=id,
            pos=pos,
            size=core.video.texture_get(id).get_size(),
            texture_name=id
        )

        self.key: str = key
        self.color: str = color

    def draw(self, viewpoint: Rect|None = None) -> None:
        core.video.texture_blit(self.id, self.pos)