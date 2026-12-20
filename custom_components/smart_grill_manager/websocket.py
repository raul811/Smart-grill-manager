"""Websocket command used by the dashboard card's graph."""
from __future__ import annotations

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN


@websocket_api.websocket_command({
    vol.Required("type"): "smart_grill_manager/cook_samples",
    vol.Required("device_id"): str,
    vol.Optional("cook"): str,
})
@callback
def ws_cook_samples(hass: HomeAssistant, connection, msg):
    device = dr.async_get(hass).async_get(msg["device_id"])
    engine = None
    for domain, entry_id in (device.identifiers if device else ()):
        if domain == DOMAIN:
            engine = hass.data.get(DOMAIN, {}).get(entry_id)
    if engine is None:
        connection.send_error(msg["id"], "not_found", "Smoker not found")
        return
    connection.send_result(msg["id"], engine.cook_samples(msg.get("cook")))
