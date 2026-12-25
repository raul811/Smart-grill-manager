"""Smart Grill Manager integration."""
from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN, PLATFORMS, CONF_MODE, MODE_COLD
from .coordinator import GrillEngine
from .services import async_register_services
from .websocket import ws_cook_samples

_LOGGER = logging.getLogger(__name__)

CARD_URL = "/smart_grill_manager/smart-grill-card.js"
# Entities that only make sense when cooking with heat.
HOT_ONLY = (
    "chamber_target", "meat_target", "meat_stall", "meat_type",
    "estimated_time_remaining", "estimated_completion", "charcoal_time_remaining",
    "charcoal_refill_time", "charcoal_added",
)


@callback
def _remove_unused_entities(hass, entry):
    """Delete entities that earlier versions created but no longer exist."""
    registry = er.async_get(hass)
    unused = {f"{entry.entry_id}_damper", f"{entry.entry_id}_smoke_target", f"{entry.entry_id}_smoke_temperature"}
    if entry.data.get(CONF_MODE) == MODE_COLD:
        unused |= {f"{entry.entry_id}_{key}" for key in HOT_ONLY}
    for item in er.async_entries_for_config_entry(registry, entry.entry_id):
        if item.unique_id in unused:
            registry.async_remove(item.entity_id)

async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    hass.data.setdefault(DOMAIN, {})
    path = Path(__file__).parent / "frontend" / "smart-grill-card.js"
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(path), False)])
    add_extra_js_url(hass, f"{CARD_URL}?v=2.5.0")
    async_register_services(hass)
    websocket_api.async_register_command(hass, ws_cook_samples)
    return True

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})
    engine = GrillEngine(hass, entry)
    hass.data[DOMAIN][entry.entry_id] = engine
    await engine.async_start()
    _remove_unused_entities(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        engine = hass.data[DOMAIN].pop(entry.entry_id, None)
        if engine:
            await engine.async_stop()
    return unloaded

async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Apply changed settings in place. Only the charcoal option changes the entities."""
    engine = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    wants_charcoal = bool(entry.options.get("charcoal_reminder_enabled"))
    if engine and engine._structural == wants_charcoal:
        await engine.async_options_updated()
        return
    await hass.config_entries.async_reload(entry.entry_id)
