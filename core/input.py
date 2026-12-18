"""
Tools for reading input:
    - Keyboard
    - ... that's enough for my lazy ass
"""

from typing import Any, Self
import pygame.key
import pygame.time
import pygame.joystick
from pygame.joystick import JoystickType, Joystick
from pygame.event import Event


ACTIONS: tuple[str, ...] = ("up", "down", "left", "right", "confirm", "back", "pause", "jump", "poop")
"""List of action names to address to when checking bindings."""

class JoystickBinding:
    """
    Action binding for a joystick control element (dpad, sticks, triggers, buttons).

    Attributes:
        sys_id (int|None): current joystick index in the system.
        joystick (JoystickType|None): actual pygame joystick data.
        guid (str): Joystick's GUID.
        dpad (int|None): Index of a dpad. ``None`` if not used.
        axis_x (int|None): Index of an X axis. ``None`` if not used.
        dead_zone_x (float): Dead zone for the X axis. ``None`` if not required.
        axis_y (int|None): Index of a Y axis. ``None`` if not used.
        dead_zone_y (float): Dead zone for the Y axis. ``None`` if not required.
        rumble (bool): Rumbling feature on/off.
        up (int|None): Button index for up/jump.
        down (int|None): Button index for down.
        left (int|None): Button index for left.
        right (int|None): Button index for right.
        confirm (int|None): Button index for confirm.
        back (int|None): Button index for back.
        pause (int|None): Button index for pause.
        jump (int|None): Button index for jump.
        poop (int|None): Button index for poop.
    """

    def __init__(
            self,
            sys_id: int|None,
            joystick: JoystickType|None,
            guid: str,
            dpad: int|None,
            axis_x: int|None,
            dead_zone_x: float,
            axis_y: int|None,
            dead_zone_y: float,
            rumble: bool,
            up: int|None,
            down: int|None,
            left: int|None,
            right: int|None,
            confirm: int|None,
            back: int|None,
            pause: int|None,
            jump: int|None,
            poop: int|None,
    ) -> None:
        self.sys_id: int|None = sys_id
        self.joystick: JoystickType|None = joystick
        self.guid: str = guid
        self.dpad: int | None = dpad
        self.axis_x: int | None = axis_x
        self.dead_zone_x: float = dead_zone_x
        self.axis_y: int | None = axis_y
        self.dead_zone_y: float = dead_zone_y
        self.rumble: bool = rumble
        self.up: int | None = up
        self.down: int | None = down
        self.left: int | None = left
        self.right: int | None = right
        self.confirm: int | None = confirm
        self.back: int | None = back
        self.pause: int | None = pause
        self.jump: int | None = jump
        self.poop: int | None = poop


    def connect(self, joystick: JoystickType) -> Self:
        """
        Apply the config to an actual joystick.
        :param joystick: An actual pygame joystick instance.
        :return: Copy of current instance with a pygame joystick applied.
        """
        return JoystickBinding(
            sys_id=joystick.get_id(),
            joystick=joystick,
            guid=self.guid,
            dpad=self.dpad,
            axis_x=self.axis_x,
            dead_zone_x=self.dead_zone_x,
            axis_y=self.axis_y,
            dead_zone_y=self.dead_zone_y,
            rumble=self.rumble,
            up=self.up,
            down=self.down,
            left=self.left,
            right=self.right,
            confirm=self.confirm,
            back=self.back,
            pause=self.pause,
            jump=self.jump,
            poop=self.poop,
        )


_joystick_last_used: str|None = None
"""GUID of the last used joystick. ``None`` if keyboard was used"""

_joysticks: dict[str, JoystickType] = {}
"""Currently active joysticks"""

_bindings: dict[str, int] = {}
"""Bindings for actions: action name -> key code."""

_joystick_guid_cache: dict[str, int] = {}
"""GUIDs and current system IDs of the currently connected joysticks"""

_joystick_bindings_config_cache: dict[str, JoystickBinding] = {}
"""Cached joystick bindings read from config.yml. All data saved into config.yaml will be taken from here"""

_joystick_bindings: dict[str, JoystickBinding] = {}
"""Joystick bindings currently used by the game"""

_events: list[Event] = []
"""list of polled pygame events."""

_events_keys: dict[str, list[Event]] = {}
"""polled pygame events filtered by type ``KEYDOWN`` or ``KEYUP`` (to avoid repeated filtering)."""

_events_joysticks: dict[str, list[Event]] = {}
"""
polled pygame events filtered by type to avoid repeated filtering:

- ``JOYAXISMOTION``
- ``JOYBALLMOTION``
- ``JOYBUTTONDOWN``
- ``JOYBUTTONUP``
- ``JOYDEVICEADDED``
- ``JOYDEVICEREMOVED``
- ``JOYHATMOTION``
"""


_pressed_keys: dict[int, bool] = {}
"""List if keys pressed last time the events were polled."""

_last_pressed_at: int = 0
"""Time (in ticks) when a binding was last triggered."""


def init(config_data: dict[str, Any]) -> None:
    """
    Prepare the module for work.
    :param config_data: Data from the "input" section of the config file.
    """
    global _bindings, _last_pressed_at
    global _joystick_last_used, _joystick_rumble, _joysticks, _joystick_bindings, _joystick_bindings_config_cache, _events_joysticks

    _bindings = {
        action: pygame.key.key_code(key) for action, key in config_data.items()
    }

    _last_pressed_at = pygame.time.get_ticks()

    pygame.joystick.init()

    # Caching joystick data from config (not using yet)
    if "joysticks" in config_data:
        for joy_data in config_data["joysticks"]:
            guid = str(joy_data["guid"])

            _joystick_bindings_config_cache[guid] = JoystickBinding(
                sys_id=None,
                joystick=None,
                guid = joy_data["guid"],
                dpad = joy_data["dpad"],
                axis_x = joy_data["axis_x"],
                dead_zone_x = joy_data["dead_zone_x"],
                axis_y = joy_data["axis_y"],
                dead_zone_y = joy_data["dead_zone_y"],
                rumble = joy_data["rumble"],
                up = joy_data["up"],
                down = joy_data["down"],
                left = joy_data["left"],
                right = joy_data["right"],
                confirm = joy_data["confirm"],
                back = joy_data["back"],
                pause = joy_data["pause"],
                jump = joy_data["jump"],
                poop = joy_data["poop"],
            )

    # Caching actual joysticks
    refresh_joystick_guid_cache()

    # Attempting to connect actual joysticks
    for jb_guid, jb in _joystick_bindings_config_cache.items():
        if jb_guid in _joystick_guid_cache:
            if jb_guid in _joystick_bindings:
                continue

            joystick = Joystick(_joystick_guid_cache[jb_guid])
            _joystick_bindings[jb_guid] = jb.connect(joystick)

def refresh_joystick_guid_cache() -> dict[str, int]:
    global _joystick_guid_cache
    _joystick_guid_cache = {}

    for joy_index in range(pygame.joystick.get_count()):
        joystick = Joystick(joy_index)
        _joystick_guid_cache[joystick.get_guid()] = joystick.get_id()

        if joystick.get_guid() not in _joystick_bindings:
            joystick.quit()

    return _joystick_guid_cache

def update() -> None:
    """Poll events, refresh key states."""
    global _pressed_keys, _events_keys

    _events.clear()
    _events.extend(pygame.event.get())
    _events_keys = {
        "up": [],
        "down": [],
    }

    for event in _events:
        if event.type == pygame.KEYDOWN:
            _events_keys["down"].append(event)
        elif event.type == pygame.KEYUP:
            _events_keys["up"].append(event)

    _pressed_keys = pygame.key.get_pressed()


def events() -> list[Event]:
    """
    Get all polled events.

    **NOTE**: the function returns **copies** of the events, not references.

    :raises KeyError: if 'action' is not in ACTIONS.
    :return: list of events polled last time.
    """
    return _events.copy()

def pressed(action: str) -> bool:
    """
    Check if a key bound to a specific action is pressed.

    Returns ``True`` only once the button is pressed. If the key is being held down, returns ``False``.

    If ``True``, updates the `last_pressed_at` time.

    :raises KeyError: if 'action' is not in ACTIONS.
    :param action: Name of the action to check.
    :return: ``True`` if the key was just pressed.
    """

    binding: int = _bindings[action]
    return next(
        (True for event in _events_keys['down'] if event.key == binding),
        False
    )

def released(action: str) -> bool:
    """
    Check if a key bound to a specific action is released.

    Returns ``True`` only once the button was released. Afterwards, returns ``False``.

    If ``True``, updates the `last_pressed_at` time.

    :raises KeyError: if 'action' is not in ACTIONS.
    :param action: Name of the action to check.
    :return: ``True`` if the key was just released.
    """

    binding: int = _bindings[action]
    return next(
        (True for event in _events_keys['up'] if event.key == binding),
        False
    )

def held(action: str) -> bool:
    """
    Check if a key bound to a specific action is held down.

    Returns ``True`` if the key is currently pressed with no credit for whether if was pressed just now or earlier.

    If ``True``, updates the `last_pressed_at` time.

    :raises KeyError: if 'action' is not in ACTIONS.
    :param action: Name of the action to check.
    :return: ``True`` if the key is held down.
    """
    global _last_pressed_at
    key_code: int = _bindings[action]
    is_pressed: bool = _pressed_keys[key_code]

    if is_pressed:
        _last_pressed_at = pygame.time.get_ticks()

    return is_pressed


def last_pressed_at() -> int:
    """
    Get the time when a last action had been triggered, i.e. returned ``True`` when checked with
    pressed(), released() or held().

    :return: Time (ticks) when a last action had been triggered.
    """
    return _last_pressed_at