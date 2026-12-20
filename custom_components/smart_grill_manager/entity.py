"""Base grill entity."""
from homeassistant.helpers.entity import DeviceInfo, Entity
from .const import DOMAIN, CONF_NAME

class GrillEntity(Entity):
    _attr_has_entity_name = True

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        engine = self.hass.data[DOMAIN][self.entry.entry_id]
        self.async_on_remove(engine.async_add_listener(self.async_write_ha_state))

    def __init__(self, entry, suffix, name):
        self.entry = entry
        self._attr_unique_id = f"{entry.entry_id}_{suffix}"
        self._attr_name = name
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.data[CONF_NAME],
            manufacturer="Smart Grill Manager",
            model="Configurable Home Assistant grill",
        )
