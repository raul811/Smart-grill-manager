"""When the food should be ready."""
from homeassistant.components.datetime import DateTimeEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .entity import GrillEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([ServeAt(entry, hass.data[DOMAIN][entry.entry_id])])


class ServeAt(GrillEntity, DateTimeEntity):
    _attr_icon = "mdi:silverware-fork-knife"

    def __init__(self, entry, engine):
        super().__init__(entry, "serve_at", "Serve at")
        self.engine = engine

    @property
    def native_value(self):
        return self.engine.serve_at

    async def async_set_value(self, value):
        await self.engine.async_set_serve_at(dt_util.as_utc(value))
