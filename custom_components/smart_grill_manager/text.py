"""Free-text notes for the current or most recent cook."""
from homeassistant.components.text import TextEntity

from .const import DOMAIN
from .entity import GrillEntity


async def async_setup_entry(hass, entry, async_add_entities):
    engine = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([CookNotes(entry, engine), ProfileName(entry, engine)])


class CookNotes(GrillEntity, TextEntity):
    _attr_icon = "mdi:note-text-outline"
    _attr_native_max = 255

    def __init__(self, entry, engine):
        super().__init__(entry, "cook_notes", "Cook notes")
        self.engine = engine

    @property
    def native_value(self):
        return self.engine.cook_notes

    async def async_set_value(self, value):
        await self.engine.async_set_notes(value)


class ProfileName(GrillEntity, TextEntity):
    """Name for Save profile."""
    _attr_icon = "mdi:tag-text-outline"
    _attr_native_max = 40

    def __init__(self, entry, engine):
        super().__init__(entry, "profile_name", "Profile name")
        self.engine = engine

    @property
    def native_value(self):
        return self.engine.profile_name

    async def async_set_value(self, value):
        self.engine.profile_name = value
        self.engine._publish()
