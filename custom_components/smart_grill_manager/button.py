"""Cooking program controls."""
from homeassistant.components.button import ButtonEntity
from .const import DOMAIN
from .entity import GrillEntity

async def async_setup_entry(hass,entry,async_add_entities):
    engine=hass.data[DOMAIN][entry.entry_id]
    buttons = [GrillActionButton(entry,engine,"start_cook","Start cooking"),
                        GrillActionButton(entry,engine,"stop_cook","Stop cooking"),
                        GrillActionButton(entry,engine,"reset_cook","Reset cooking")]
    buttons += [GrillActionButton(entry,engine,"save_profile","Save profile"),
                GrillActionButton(entry,engine,"delete_profile","Delete profile"),
                GrillActionButton(entry,engine,"snooze_notifications","Snooze notifications"),
                GrillActionButton(entry,engine,"test_notification","Send test notification")]
    if engine.charcoal_enabled:
        buttons.append(GrillActionButton(entry, engine, "charcoal_added", "Charcoal added"))
    async_add_entities(buttons)

class GrillActionButton(GrillEntity,ButtonEntity):
    def __init__(self,entry,engine,action,name):
        super().__init__(entry,action,name); self.engine=engine; self.action=action
    async def async_press(self):
        if self.action=="charcoal_added":
            await self.engine.async_mark_charcoal_added()
        elif self.action=="save_profile":
            await self.engine.async_save_profile(self.engine.profile_name)
        elif self.action=="snooze_notifications":
            await self.engine.async_snooze_notifications()
        elif self.action=="test_notification":
            await self.engine.async_send_test()
        elif self.action=="delete_profile":
            await self.engine.async_delete_profile()
        elif self.action=="start_cook":
            await self.engine.async_start_cook()
        elif self.action=="stop_cook":
            await self.engine.async_stop_cook()
        else:
            await self.engine.async_reset_cook()
