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

class JoystickBinding:
    """
    Action binding for a joystick control element (dpad, sticks, triggers, buttons).

    Attributes:
        DPAD_EMPTY: cached idle d-pad value to avoid instantiating tuples every time
        sys_id: current joystick index in the system.
        joystick: actual pygame joystick data.
        guid: Joystick's GUID.
        dpad: Index of a dpad. ``None`` if not used.
        axis_x: Index of an X axis. ``None`` if not used.
        dead_zone_x: Dead zone for the X axis. ``None`` if not required.
        axis_y: Index of a Y axis. ``None`` if not used.
        dead_zone_y: Dead zone for the Y axis. ``None`` if not required.
        rumble: Rumbling feature on/off.
        up: Button index for up/jump.
        down: Button index for down.
        left: Button index for left.
        right: Button index for right.
        confirm: Button index for confirm.
        back: Button index for back.
        pause: Button index for pause.
        jump: Button index for jump.
        poop: Button index for poop.
        dpad_up: Value of dpad to trigger the ``up`` action.
        dpad_down: Value of dpad to trigger the ``down`` action.
        dpad_left: Value of dpad to trigger the ``left`` action.
        dpad_right: Value of dpad to trigger the ``right`` action.
        axis_up: Value of Y axis to trigger the ``up`` action.
        axis_down: Value of Y axis to trigger the ``down`` action.
        axis_left: Value of X axis to trigger the ``left`` action.
        axis_right: Value of X axis to trigger the ``right`` action.
    """

    DPAD_EMPTY: tuple[float, float] = (0.0, 0.0)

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

        self.dpad_up: tuple[int, tuple[float, float]] | None = None
        self.dpad_down: tuple[int, tuple[float, float]] | None = None
        self.dpad_left: tuple[int, tuple[float, float]] | None = None
        self.dpad_right: tuple[int, tuple[float, float]] | None = None

        if self.dpad is not None:
            self.dpad_up = self.dpad, (0, -1)
            self.dpad_down = self.dpad, (0, 1)
            self.dpad_left = self.dpad, (-1, 0)
            self.dpad_right = self.dpad, (1, 0)


        self.axis_up: tuple[int, float]|None = None
        self.axis_down: tuple[int, float]|None = None
        self.axis_left: tuple[int, float]|None = None
        self.axis_right: tuple[int, float]|None = None

        if self.axis_y is not None:
            self.axis_up: tuple[int, float]|None = self.axis_y, -self.dead_zone_y
            self.axis_down: tuple[int, float]|None = self.axis_y, self.dead_zone_y

        if self.axis_x is not None:
            self.axis_left: tuple[int, float]|None = self.axis_x, -self.dead_zone_x
            self.axis_right: tuple[int, float]|None = self.axis_x, self.dead_zone_x

    def connect(self, joystick: JoystickType) -> Self:
        """
        Apply the config to an actual joystick.
        :param joystick: An actual pygame joystick instance.
        :return: Copy of current instance with a pygame joystick applied.
        """
        return JoystickBinding(
            sys_id=joystick.get_instance_id(),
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


ACTIONS: tuple[str, ...] = ("up", "down", "left", "right", "confirm", "back", "pause", "jump", "poop")
"""List of action names to address to when checking bindings."""

_joystick_last_used: str|None = None
"""GUID of the last used joystick. ``None`` if keyboard was used"""

_bindings: dict[str, int] = {}
"""Bindings for actions: action name -> key code."""

_joystick_guid_cache: dict[str, int] = {}
"""GUIDs and current system IDs of the currently connected joysticks"""

_joystick_id_cache: dict[int, str] = {}
"""Same as `_joystick_guid_cache` but reversed (instance ID -> GUID)"""

_joystick_bindings_config_cache: dict[str, JoystickBinding] = {}
"""Cached joystick bindings read from config.yml. All data saved into config.yaml will be taken from here"""

_joystick_bindings: dict[str, JoystickBinding] = {}
"""Joystick bindings currently used by the game"""

_events: list[Event] = []
"""list of polled pygame events."""

_events_keys: dict[str, list[Event]] = {}
"""polled pygame events filtered by type ``KEYDOWN`` or ``KEYUP`` (to avoid repeated filtering)."""

_events_joysticks: list[Event] = []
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
    global _bindings, _last_pressed_at_joysticks
    global _joystick_last_used, _joystick_bindings, _joystick_bindings_config_cache, _events_joysticks

    _bindings = {
        action: pygame.key.key_code(key) for action, key in config_data.items() if action in ACTIONS
    }

    _last_pressed_at = pygame.time.get_ticks()

    pygame.joystick.init()

    # Caching joystick data from config (not using yet)
    if "joysticks" in config_data:
        for joy_data in config_data["joysticks"]:
            try:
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
            except KeyError as error:
                # ... Log error ...
                print(error)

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
    global _joystick_guid_cache, _joystick_id_cache
    _joystick_guid_cache.clear()
    _joystick_id_cache.clear()

    for joy_index in range(pygame.joystick.get_count()):
        joystick = Joystick(joy_index)

        guid = joystick.get_guid()
        instance_id = joystick.get_instance_id()

        _joystick_guid_cache[guid] = instance_id
        _joystick_id_cache[instance_id] = guid

        if joystick.get_guid() not in _joystick_bindings:
            joystick.quit()

    return _joystick_guid_cache

def update() -> None:
    """Poll events, refresh key states."""
    global _pressed_keys, _events_keys, _events_joysticks, _joystick_last_used

    _events.clear()
    _events.extend(pygame.event.get())
    _events_keys = {
        "up": [],
        "down": [],
    }
    _events_joysticks.clear()

    for event in _events:
        if event.type == pygame.KEYDOWN:
            _events_keys["down"].append(event)
            _joystick_last_used = None

        elif event.type == pygame.KEYUP:
            _events_keys["up"].append(event)
            _joystick_last_used = None

        elif pygame.JOYAXISMOTION <= event.type <= pygame.JOYDEVICEREMOVED:
            _events_joysticks.append(event)

            guid = _joystick_id_cache[event.dict["instance_id"]] if "instance_id" in event.dict else event.dict["guid"]

            if event.type == pygame.JOYDEVICEADDED:
                refresh_joystick_guid_cache()
                if guid in _joystick_bindings_config_cache and guid not in _joystick_bindings:
                    joystick_add(
                        _joystick_bindings_config_cache[event.guid].connect(Joystick(event.dict["device_index"]))
                    )
            elif event.type == pygame.JOYDEVICEREMOVED:
                if guid in _joystick_bindings:
                    joystick_remove(
                        _joystick_bindings[guid]
                    )

                refresh_joystick_guid_cache()

            _joystick_last_used = guid

    _pressed_keys = pygame.key.get_pressed()


def events() -> list[Event]:
    """
    Get all polled events.

    **NOTE**: the function returns **copies** of the events, not references.
.
    :return: list of events polled last time.
    """
    return _events.copy()

def events_joysticks() -> list[Event]:
    """
        Get all polled events related to joysticks.

        **NOTE**: the function returns **copies** of the events, not references.

        :return: list of events polled last time.
        """
    return _events_joysticks.copy()

def pressed(action: str) -> bool:
    """
    Check if a key bound to a specific action is pressed.

    Returns ``True`` only once the button is pressed. If the key is being held down, returns ``False``.

    If ``True``, updates the `last_pressed_at` time.

    :raises KeyError: if 'action' is not in ACTIONS.
    :param action: Name of the action to check.
    :return: ``True`` if the key was just pressed.
    """

    # Keyboard
    binding = _bindings[action]
    key_pressed = next(
        (True for event in _events_keys['down'] if event.key == binding),
        False
    )

    # Joystick
    joy_pressed = False
    for event in _events_joysticks:
        if event.type == pygame.JOYDEVICEADDED or event.type == pygame.JOYDEVICEREMOVED:
            continue

        j_binding = _joystick_bindings[
            _joystick_id_cache[event.instance_id]
        ]

        # Button
        if event.type == pygame.JOYBUTTONDOWN:
            button = getattr(j_binding, action, None)
            if button == event.button:
                joy_pressed = True

        # D-Pad
        if event.type == pygame.JOYHATMOTION:
            dpad_binding: tuple[int, tuple[int, int]] = getattr(j_binding, f"dpad_{action}", None)
            if dpad_binding is not None:
                dpad_index, dpad_value = dpad_binding
                joy_pressed = joy_pressed or (event.hat == dpad_index and event.value == dpad_value)

        # Axis
        if event.type == pygame.JOYAXISMOTION:
            axis_binding: tuple[int, float]|None = getattr(j_binding, f"axis_{action}", None)
            if axis_binding is not None:
                axis_index, axis_value = axis_binding

                if axis_index == event.axis:
                    axis_triggered = event.value >= axis_value if axis_value > 0 else event.value <= axis_value

                    joy_pressed = joy_pressed or axis_triggered

    return key_pressed or joy_pressed


def released(action: str) -> bool:
    """
    Check if a key bound to a specific action is released.

    Returns ``True`` only once the button was released. Next time, returns ``False``.

    If ``True``, updates the `last_pressed_at` time.

    :raises KeyError: if 'action' is not in ACTIONS.
    :param action: Name of the action to check.
    :return: ``True`` if the key was just released.
    """

    binding: int = _bindings[action]
    key_released = next(
        (True for event in _events_keys['up'] if event.key == binding),
        False
    )

    # Joystick
    joy_released = False

    for event in _events_joysticks:
        if event.type >= pygame.JOYDEVICEADDED:
            continue

        j_binding = _joystick_bindings[
            _joystick_id_cache[event.instance_id]
        ]

        # Button
        if event.type == pygame.JOYBUTTONUP:
            button = getattr(j_binding, action, None)
            if button == event.button:
                joy_released = True

        # D-Pad
        if event.type == pygame.JOYHATMOTION:
            dpad_binding: tuple[int, tuple[int, int]] = getattr(j_binding, f"dpad_{action}", None)
            if dpad_binding is not None:
                dpad_index, dpad_value = dpad_binding
                joy_released = joy_released or (event.hat == dpad_index and event.value == JoystickBinding.DPAD_EMPTY)

        # Axis
        if event.type == pygame.JOYAXISMOTION:
            axis_binding: tuple[int, float]|None = getattr(j_binding, f"axis_{action}", None)
            if axis_binding is not None:
                axis_index, axis_value = axis_binding

                if axis_index == event.axis:
                    axis_triggered = event.value < axis_value if axis_value > 0 else event.value > axis_value

                    joy_released = joy_released or axis_triggered

    return key_released or joy_released

def held(action: str) -> bool:
    """
    Check if a key bound to a specific action is held down.

    Returns ``True`` if the key is currently pressed with no credit for whether if was pressed just now or earlier.

    If ``True``, updates the `last_pressed_at` time.

    :raises KeyError: if 'action' is not in ACTIONS.
    :param action: Name of the action to check.
    :return: ``True`` if the key is held down.
    """
    global _last_pressed_at, _joystick_last_used
    key_code: int = _bindings[action]
    key_pressed: bool = _pressed_keys[key_code]
    joy_pressed: bool = False

    # Joystick
    for j_binding in _joystick_bindings.values():
        # Button
        button_index: int|None = getattr(j_binding, action, None)
        if button_index is not None:
            joy_pressed = joy_pressed or j_binding.joystick.get_button(button_index)

        # D-Pad
        dpad_binding: tuple[int, tuple[float, float]]|None = getattr(j_binding, f"dpad_{action}", None)
        if dpad_binding is not None:
            dpad_index, dpad_value = dpad_binding
            joy_pressed = joy_pressed or j_binding.joystick.get_hat(dpad_index) == dpad_value

        # Axis
        axis_binding: tuple[int, float]|None = getattr(j_binding, f"axis_{action}", None)
        if axis_binding is not None:
            axis_index, axis_value = axis_binding
            curr_value = j_binding.joystick.get_axis(axis_index)
            axis_triggered = curr_value >= axis_value if axis_value > 0 else curr_value <= axis_value

            joy_pressed = joy_pressed or axis_triggered

    pressed = key_pressed or joy_pressed

    if pressed:
        _last_pressed_at = pygame.time.get_ticks()

    return pressed


def last_pressed_at() -> int:
    """
    Get the time when a last action had been triggered, i.e. returned ``True`` when checked with
    pressed(), released() or held().

    :return: Time (ticks) when a last action had been triggered.
    """
    return _last_pressed_at


def joystick_last_used() -> str|None:
    return _joystick_last_used


def joystick_bindings_config_cache() -> dict[str, JoystickBinding]:
    return _joystick_bindings_config_cache.copy()


def joystick_bindings() -> dict[str, JoystickBinding]:
    return _joystick_bindings.copy()


def joystick_add(new_binding: JoystickBinding) -> None:
    _joystick_bindings[new_binding.guid] = new_binding


def joystick_remove(binding: JoystickBinding) -> None:
    if binding.guid in _joystick_bindings:
        _joystick_bindings.pop(binding.guid)

def joysticks_ids() -> dict[int, str]:
    return _joystick_id_cache.copy()

def joysticks_guids() -> dict[str, int]:
    return _joystick_guid_cache.copy()

def rumble(low_frequency: float, high_frequency: float, duration: int) -> None:
    if _joystick_last_used is None:
        return

    for binding in _joystick_bindings.values():
        if binding.rumble:
            binding.joystick.rumble(low_frequency, high_frequency, duration)