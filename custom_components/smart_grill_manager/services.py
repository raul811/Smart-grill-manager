"""Services for automations and scripts."""
from __future__ import annotations

import voluptuous as vol
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .const import DOMAIN

TARGET = {vol.Optional("device_id"): cv.ensure_list, vol.Optional("entity_id"): cv.ensure_list}


def _engines(hass: HomeAssistant, call: ServiceCall):
    engines = hass.data.get(DOMAIN, {})
    found = {}
    devices, entities = dr.async_get(hass), er.async_get(hass)
    for device_id in call.data.get("device_id", []):
        device = devices.async_get(device_id)
        for domain, entry_id in (device.identifiers if device else ()):
            if domain == DOMAIN and entry_id in engines:
                found[entry_id] = engines[entry_id]
    for entity_id in call.data.get("entity_id", []):
        entity = entities.async_get(entity_id)
        if entity and entity.config_entry_id in engines:
            found[entity.config_entry_id] = engines[entity.config_entry_id]
    if not found:
        raise ServiceValidationError("Choose a Smart Grill Manager device as the target.")
    return list(found.values())


def async_register_services(hass: HomeAssistant) -> None:
    def register(name, handler, fields=None):
        async def run(call: ServiceCall):
            for engine in _engines(hass, call):
                await handler(engine, call)
        hass.services.async_register(DOMAIN, name, run, schema=vol.Schema({**TARGET, **(fields or {})}))

    async def start(engine, call):
        if call.data.get("profile"):
            await engine.async_apply_profile(call.data["profile"])
        await engine.async_start_cook()

    async def set_target(engine, call):
        values = {k: call.data[k] for k in ("chamber_target", "meat_target", "smoke_duration", "planned_cook_minutes") if k in call.data}
        if "probe_target" in call.data:
            values[f"probe_target_{int(call.data.get('probe', 1))}"] = call.data["probe_target"]
        if not values:
            raise ServiceValidationError("Give at least one target to change.")
        await engine.async_set_targets(values)

    async def serve(engine, call):
        value = call.data.get("serve_at")
        await engine.async_set_serve_at(dt_util.as_utc(value) if value else None)

    register("start_cooking", start, {vol.Optional("profile"): cv.string})
    register("stop_cooking", lambda e, c: e.async_stop_cook())
    register("reset_cooking", lambda e, c: e.async_reset_cook())
    register("set_control", lambda e, c: e.async_set_control(c.data["enabled"]), {vol.Required("enabled"): cv.boolean})
    register("set_profile", lambda e, c: e.async_apply_profile(c.data["profile"]), {vol.Required("profile"): cv.string})
    register("save_profile", lambda e, c: e.async_save_profile(c.data["name"]), {vol.Required("name"): cv.string})
    register("delete_profile", lambda e, c: e.async_delete_profile(c.data.get("profile")), {vol.Optional("profile"): cv.string})
    register("set_target", set_target, {
        vol.Optional("chamber_target"): vol.Coerce(float), vol.Optional("meat_target"): vol.Coerce(float),
        vol.Optional("probe"): vol.All(vol.Coerce(int), vol.Range(min=1, max=8)),
        vol.Optional("probe_target"): vol.Coerce(float),
        vol.Optional("smoke_duration"): vol.All(vol.Coerce(int), vol.Range(min=0)),
        vol.Optional("planned_cook_minutes"): vol.All(vol.Coerce(int), vol.Range(min=0)),
    })
    register("add_cook_note", lambda e, c: e.async_set_notes(c.data["note"]), {vol.Required("note"): cv.string})
    register("set_serve_time", serve, {vol.Optional("serve_at"): cv.datetime})
    register("set_notifications", lambda e, c: e.async_set_notifications(c.data["enabled"]), {vol.Required("enabled"): cv.boolean})
    register("snooze_notifications", lambda e, c: e.async_snooze_notifications(c.data.get("minutes")),
             {vol.Optional("minutes"): vol.All(vol.Coerce(int), vol.Range(min=0, max=1440))})
    register("send_test_notification", lambda e, c: e.async_send_test())
