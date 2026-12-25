"""Relay proxy switches with safety checks."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_state_change_event
from .const import DOMAIN, CONF_HEATER, CONF_SMOKE_RELAY, CONF_FAN, MODE_COLD
from .entity import GrillEntity

RELAY_DEFS = [(CONF_HEATER,"Heater"),(CONF_SMOKE_RELAY,"Smoke generator"),(CONF_FAN,"Ventilation fan")]

async def async_setup_entry(hass, entry, async_add_entities):
    engine = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([GrillControl(entry, engine), GrillNotifications(entry, engine)] + [
        GrillRelay(hass, entry, engine, entry.data[key], key, name)
        for key,name in RELAY_DEFS if entry.data.get(key)])

class GrillRelay(GrillEntity, SwitchEntity):
    def __init__(self,hass,entry,engine,source,suffix,name):
        super().__init__(entry,suffix,name)
        self.hass,self.engine,self.source=hass,engine,source
        self._attr_icon="mdi:toggle-switch"
    @property
    def is_on(self):
        state=self.hass.states.get(self.source)
        return bool(state and state.state=="on")
    @property
    def available(self):
        state=self.hass.states.get(self.source)
        return state is not None and state.state not in ("unknown","unavailable")
    async def async_turn_on(self, **kwargs):
        if not self.engine.control:
            raise HomeAssistantError("Monitoring only: turn on Automatic control first.")
        if self.source == self.entry.data.get(CONF_HEATER):
            chamber=self.engine.chamber()
            mode=self.entry.data.get("mode")
            maximum=float(self.engine.data["chamber_max"])
            if chamber is None:
                raise ValueError("Heater blocked: chamber sensor is unavailable.")
            if chamber >= maximum:
                raise ValueError("Heater blocked: chamber is at or above the maximum limit.")
            if mode == MODE_COLD and self.engine.data.get("cold_smoke_heater_lockout",True):
                raise ValueError("Heater blocked by cold-smoke safety lockout.")
        if self.source == self.entry.data.get(CONF_SMOKE_RELAY):
            smoke=self.engine.smoke()
            if smoke is not None and smoke >= float(self.engine.data["smoke_max"]):
                raise ValueError("Smoke generator blocked: smoke temperature is too high.")
        await self.hass.services.async_call("switch","turn_on",{"entity_id":self.source},blocking=True)
    async def async_turn_off(self, **kwargs):
        await self.hass.services.async_call("switch","turn_off",{"entity_id":self.source},blocking=True)
    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_track_state_change_event(self.hass,[self.source],self._changed))
    @callback
    def _changed(self,event):
        self.async_write_ha_state()

class GrillControl(GrillEntity, SwitchEntity):
    """Off: monitoring only. On: the integration controls the smoker."""
    _attr_icon = "mdi:robot"

    def __init__(self, entry, engine):
        super().__init__(entry, "control", "Automatic control")
        self.engine = engine

    @property
    def is_on(self):
        return self.engine.control

    @property
    def extra_state_attributes(self):
        if self.entry.data.get("mode") != "cold_smoke":
            return {}
        return {"smoke_control_sensor": self.engine.smoke_control_source(), "smoke_setpoint": float(self.engine.data.get("smoke_setpoint", 0))}

    async def async_turn_on(self, **kwargs):
        await self.engine.async_set_control(True)

    async def async_turn_off(self, **kwargs):
        await self.engine.async_set_control(False)


class GrillNotifications(GrillEntity, SwitchEntity):
    """Turns every notification from this smoker on or off."""

    def __init__(self, entry, engine):
        super().__init__(entry, "notifications", "Notifications")
        self.engine = engine

    @property
    def icon(self):
        return "mdi:bell" if self.engine.notifications_on else "mdi:bell-off"

    @property
    def is_on(self):
        return self.engine.notifications_on

    @property
    def extra_state_attributes(self):
        notifier = self.engine.notifier
        until = notifier.snoozed_until
        return {
            "snoozed": notifier.snoozed,
            "snoozed_until": until.isoformat() if until else None,
            "snooze_minutes": notifier.snooze_minutes,
            "destinations": len(notifier.services),
        }

    async def async_turn_on(self, **kwargs):
        await self.engine.async_set_notifications(True)

    async def async_turn_off(self, **kwargs):
        await self.engine.async_set_notifications(False)
