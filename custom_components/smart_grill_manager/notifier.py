"""Notifications: choose notify services in the UI, send with buttons, tag, group and snooze.

This follows the reusable notifier pattern (see the project's coordinator.py for the real use):

    await notifier.async_send(
        "Chamber too hot",                  # title
        "The chamber is at 163°C.",         # message
        tag="smart_grill_manager_x_alarm",  # a new message with the same tag replaces the old one
        group="smart_grill_manager_x",      # phone notifications of one smoker stack together
        actions=("stop", "snooze"),         # buttons, registered with register_action()
    )

Notifications are sent with ``notify.<service>``, so anything that exposes a notify service
works: the Companion app, e-mail, persistent notifications... Only Companion app services
(``mobile_app_*``) receive tags, groups and buttons. One addition: notify *entities*
(entries that start with ``entity:``) are sent with ``notify.send_message``.
"""
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable, Iterable
from datetime import datetime, timedelta
from typing import Any

from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)
from homeassistant.util import dt as dt_util

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

ACTION_EVENT = "mobile_app_notification_action"
MOBILE_PREFIX = "mobile_app_"
ENTITY_PREFIX = "entity:"

ActionHandler = Callable[[], Awaitable[None]]


def available_notify_services(hass: HomeAssistant) -> list[str]:
    """Names of the notify services that exist right now, Companion app phones first."""
    try:
        names = sorted(hass.services.async_services_for_domain("notify"))
    except Exception:  # older Home Assistant versions
        try:
            names = sorted(hass.services.async_services().get("notify", {}))
        except Exception:
            names = []
    names = [name for name in names if name != "send_message"]
    names.sort(key=lambda name: (not name.startswith(MOBILE_PREFIX), name))
    return names


def notify_selector(hass: HomeAssistant, multiple: bool = True) -> SelectSelector:
    """A dropdown of the notify services and entities. A custom value can be typed for later ones."""
    options = [
        SelectOptionDict(value=name, label=f"notify.{name}")
        for name in available_notify_services(hass)
    ]
    for entity_id in sorted(hass.states.async_entity_ids("notify")):
        state = hass.states.get(entity_id)
        name = state.attributes.get("friendly_name", entity_id) if state else entity_id
        options.append(SelectOptionDict(value=f"{ENTITY_PREFIX}{entity_id}", label=f"{name} (notify entity)"))
    return SelectSelector(
        SelectSelectorConfig(
            options=options,
            mode=SelectSelectorMode.DROPDOWN,
            multiple=multiple,
            custom_value=True,
        )
    )


def clean_service_names(values: Iterable[str] | str | None) -> list[str]:
    """Accept 'notify.mobile_app_x', 'mobile_app_x' or a list of them; return bare names."""
    if not values:
        return []
    if isinstance(values, str):
        values = [values]
    names: list[str] = []
    for value in values:
        name = str(value).strip().removeprefix("notify.")
        if name and name not in names:
            names.append(name)
    return names


class Notifier:
    """Sends notifications to the chosen services and handles their action buttons."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        services: Iterable[str] | str | None,
        *,
        buttons: bool = True,
        snooze_minutes: int = 15,
    ) -> None:
        self.hass = hass
        self._entry_id = entry_id
        self._snoozed_until: datetime | None = None
        self._actions: dict[str, tuple[str, ActionHandler]] = {}
        self.configure(services, buttons=buttons, snooze_minutes=snooze_minutes)

    def configure(
        self,
        services: Iterable[str] | str | None,
        *,
        buttons: bool = True,
        snooze_minutes: int = 15,
    ) -> None:
        """Change the destinations and options. A running snooze and the buttons are kept."""
        self.services = clean_service_names(services)
        self.buttons = buttons
        self.snooze_minutes = snooze_minutes
        # Built-in button. Add your own with register_action().
        self.register_action("snooze", f"Snooze {snooze_minutes} min", self._snooze_action)

    @property
    def has_destinations(self) -> bool:
        return bool(self.services)

    # ---- buttons ---------------------------------------------------------
    def action_id(self, name: str) -> str:
        """The unique id the Companion app sends back when the button is pressed."""
        return f"{DOMAIN}_{self._entry_id}_{name}"

    def register_action(self, name: str, title: str, handler: ActionHandler) -> None:
        """Add a button. `handler` runs when it is pressed; reference it by `name` in async_send()."""
        self._actions[self.action_id(name)] = (title, handler)

    def start(self) -> Callable[[], None]:
        """Start listening for button presses. Returns the function that stops listening."""
        return self.hass.bus.async_listen(ACTION_EVENT, self._on_action)

    async def _run(self, action_id: str) -> None:
        entry = self._actions.get(action_id)
        if entry is None:
            return  # a button from another integration or another entry
        try:
            await entry[1]()
        except Exception:
            _LOGGER.exception("Notification button handler failed")

    async def _on_action(self, event: Event) -> None:
        await self._run(str(event.data.get("action", "")))

    # ---- snooze ----------------------------------------------------------
    @property
    def snoozed(self) -> bool:
        return self._snoozed_until is not None and dt_util.utcnow() < self._snoozed_until

    @property
    def snoozed_until(self) -> datetime | None:
        return self._snoozed_until if self.snoozed else None

    def snooze(self, minutes: int | None = None) -> None:
        """Hold notifications for a while. Test messages ignore this."""
        self._snoozed_until = dt_util.utcnow() + timedelta(minutes=minutes or self.snooze_minutes)

    def unsnooze(self) -> None:
        self._snoozed_until = None

    async def _snooze_action(self) -> None:
        self.snooze()

    # ---- sending ---------------------------------------------------------
    async def _call(self, domain: str, service: str, payload: dict[str, Any]) -> int:
        try:
            await self.hass.services.async_call(domain, service, payload, blocking=True)
            return 1
        except Exception as err:  # a broken service must never break your integration
            _LOGGER.warning("Could not send via %s.%s: %s", domain, service, err)
            return 0

    async def async_send(
        self,
        title: str,
        message: str,
        *,
        tag: str | None = None,
        group: str | None = None,
        actions: Iterable[str] = (),
        data: dict[str, Any] | None = None,
        force: bool = False,
    ) -> int:
        """Send to every chosen destination. Returns how many accepted it. Never raises."""
        if not self.has_destinations or (self.snoozed and not force):
            return 0
        actions = list(actions)
        sent = 0
        for service in self.services:
            payload: dict[str, Any] = {"title": title, "message": message}
            if service.startswith(ENTITY_PREFIX):
                sent += await self._call("notify", "send_message", {**payload, "entity_id": service[len(ENTITY_PREFIX):]})
                continue
            if service.startswith(MOBILE_PREFIX):
                extra: dict[str, Any] = dict(data or {})
                if tag:
                    extra["tag"] = tag
                if group:
                    extra["group"] = group
                if self.buttons:
                    buttons = [
                        {"action": self.action_id(name), "title": self._actions[self.action_id(name)][0]}
                        for name in actions
                        if self.action_id(name) in self._actions
                    ]
                    if buttons:
                        extra["actions"] = buttons
                if extra:
                    payload["data"] = extra
            sent += await self._call("notify", service, payload)
        return sent
