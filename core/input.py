"""
Tools for reading input:
    - Keyboard
    - ... that's enough for my lazy ass
"""

from typing import Any
import pygame.key
import pygame.time
from pygame.joystick import JoystickType
from pygame.event import Event


ACTIONS: tuple[str, ...] = ("up", "down", "left", "right", "confirm", "back", "pause", "jump", "poop")
"""List of action names to address to when checking bindings."""


class JoystickButtonBinding:
    """
    Binding for ACTION -> joystick button

    Attributes:
        action (str): Name of the action from `ACTIONS`.
        button (int): Joystick button index.
    """
    def __init__(self, action: str, button: int) -> None:
        self.action: str = action
        self.button: int = button

class JoystickBinding:
    """
    Action binding for a joystick control element (dpad, sticks, triggers, buttons).

    Attributes:
        guid (str): Joystick's GUID.
        action (str): Name of the action from `ACTIONS`.
        dpad (int|None): Index of a dpad. ``None`` if not used.
        axis_x (int|None): Index of an X axis. ``None`` if not used.
        dead_zone_x (float): Dead zone for the X axis. ``None`` if not required.
        axis_y (int|None): Index of a Y axis. ``None`` if not used.
        dead_zone_y (float): Dead zone for the Y axis. ``None`` if not required.
    """

    def __init__(
            self,
            guid: str,
            action: str,
            dpad: int|None,
            axis_x: int|None,
            dead_zone_x: float,
            axis_y: int|None,
            dead_zone_y: float,
    ) -> None:
        self.guid: str = guid
        self.action: str = action
        self.dpad: int | None = dpad
        self.axis_x: int | None = axis_x
        self.dead_zone_x: float = dead_zone_x
        self.axis_y: int | None = axis_y
        self.dead_zone_y: float = dead_zone_y


_joystick_last_used: str|None = None
"""GUID of the last used joystick. ``None`` if keyboard was used"""

_joystick_rumble: dict[str, bool] = {}
"""Rumble settings for connected joysticks per their GUID"""

_joysticks: dict[str, JoystickType] = {}
"""Currently active joysticks"""

_bindings: dict[str, int] = {}
"""Bindings for actions: action name -> key code."""

_joystick_bindings_config: dict[str, JoystickBinding] = {}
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
    global _joystick_last_used, _joystick_rumble, _joysticks, _joystick_bindings, _joystick_bindings_config, _events_joysticks

    _bindings = {
        action: pygame.key.key_code(key) for action, key in config_data.items()
    }

    _last_pressed_at = pygame.time.get_ticks()

    # Caching joystick data from config (not using yet)
    if "joysticks" in config_data:
        for joy_data in config_data["joysticks"]:
            guid: str = joy_data["guid"]
            dpad: int|None = joy_data["dpad"]
            axis_x: int|None = joy_data["axis_x"]
            dead_zone_x: float|None = joy_data["dead_zone_x"]
            axis_y: int|None = joy_data["axis_y"]
            dead_zone_y: float|None = joy_data["dead_zone_y"]
            rumble: bool = joy_data["rumble"]
            up: int|None = joy_data["up"]
            down: int|None = joy_data["down"]
            left: int|None = joy_data["left"]
            right: int|None = joy_data["right"]
            confirm: int|None = joy_data["confirm"]
            back: int|None = joy_data["back"]
            pause: int|None = joy_data["pause"]
            jump: int|None = joy_data["jump"]
            poop: int|None = joy_data["poop"]

            

    pygame.joystick.init()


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