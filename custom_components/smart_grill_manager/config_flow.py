"""Configuration and options flows."""
from __future__ import annotations
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector
from .const import *
from .notifier import notify_selector

def _entity(domain, multiple=False):
    return selector.EntitySelector(selector.EntitySelectorConfig(domain=domain, multiple=multiple))

class SmartGrillConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            self._setup_name = user_input[CONF_NAME].strip()
            self._setup_mode = user_input[CONF_MODE]
            return await self.async_step_entities()
        schema = vol.Schema({
            vol.Required(CONF_NAME, default="Garden Smoker"): str,
            vol.Required(CONF_MODE, default=MODE_HOT): selector.SelectSelector(
                selector.SelectSelectorConfig(options=[
                    {"value": MODE_HOT, "label": "Hot smoker — cooking with heat"},
                    {"value": MODE_COLD, "label": "Cold smoker — smoke without cooking"},
                ], mode=selector.SelectSelectorMode.DROPDOWN)),
        })
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_entities_cold(self, user_input=None):
        return await self.async_step_entities(user_input)

    async def async_step_entities(self, user_input=None):
        """Minimum setup. Hot: chamber and meat probes. Cold: a chamber sensor, a smoke sensor, or both."""
        cold = self._setup_mode == MODE_COLD
        errors = {}
        if user_input is not None:
            if cold and not (user_input.get(CONF_CHAMBER_SENSOR) or user_input.get(CONF_SMOKE_SENSOR)):
                errors["base"] = "sensor_required"
            else:
                self._sensors = user_input
                return await self.async_step_outputs()
        chamber = vol.Optional(CONF_CHAMBER_SENSOR) if cold else vol.Required(CONF_CHAMBER_SENSOR)
        fields = {chamber: _entity("sensor")}
        if cold:
            fields[vol.Optional(CONF_SMOKE_SENSOR)] = _entity("sensor")
        else:
            fields[vol.Optional(CONF_MEAT_SENSORS, default=[])] = _entity("sensor", multiple=True)
        return self.async_show_form(step_id="entities_cold" if cold else "entities", data_schema=vol.Schema(fields), errors=errors)

    async def async_step_outputs(self, user_input=None):
        """Optional switches. Leave empty for monitoring only."""
        if user_input is not None:
            name = self._setup_name
            await self.async_set_unique_id(name.lower())
            self._abort_if_unique_id_configured()
            data = {CONF_NAME: name, CONF_MODE: self._setup_mode, CONF_MEAT_TYPE: "beef",
                    **self._sensors, **{k: v for k, v in user_input.items() if v}}
            return self.async_create_entry(title=name, data=data)
        fields = {}
        if self._setup_mode != MODE_COLD:
            fields[vol.Optional(CONF_HEATER)] = _entity("switch")
        fields[vol.Optional(CONF_SMOKE_RELAY)] = _entity("switch")
        fields[vol.Optional(CONF_FAN)] = _entity("switch")
        return self.async_show_form(step_id="outputs", data_schema=vol.Schema(fields))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return SmartGrillOptionsFlow(config_entry)

class SmartGrillOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self._entry = config_entry

    async def async_step_cold(self, user_input=None):
        return await self.async_step_init(user_input)

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        current = {**DEFAULTS, **self._entry.options}
        mode = self._entry.data.get(CONF_MODE, MODE_HOT)
        fields = {}
        if mode == MODE_COLD:
            has_chamber = bool(self._entry.data.get(CONF_CHAMBER_SENSOR))
            has_smoke = bool(self._entry.data.get(CONF_SMOKE_SENSOR))
            has_relay = bool(self._entry.data.get(CONF_SMOKE_RELAY))
            if has_chamber:
                fields[vol.Optional("chamber_min", default=current["chamber_min"])] = vol.Coerce(float)
                fields[vol.Optional("chamber_max", default=min(current["chamber_max"], 40.0))] = vol.Coerce(float)
            if has_smoke:
                fields[vol.Optional("smoke_max", default=min(current["smoke_max"], 60.0))] = vol.Coerce(float)
            if has_chamber and has_smoke:
                fields[vol.Optional("smoke_control_sensor", default=current["smoke_control_sensor"])] = selector.SelectSelector(
                    selector.SelectSelectorConfig(options=[
                        {"value": "auto", "label": "Automatic: the smoke sensor if there is one, otherwise the chamber sensor"},
                        {"value": "smoke", "label": "Smoke sensor"},
                        {"value": "chamber", "label": "Chamber sensor"},
                    ], mode=selector.SelectSelectorMode.DROPDOWN))
            fields[vol.Optional("smoke_duration", default=current["smoke_duration"])] = vol.All(vol.Coerce(int), vol.Range(min=0, max=10080))
            if has_relay:
                fields[vol.Optional("smoke_setpoint", default=current["smoke_setpoint"])] = vol.All(vol.Coerce(float), vol.Range(min=0, max=60))
                fields[vol.Optional("smoke_hysteresis", default=current["smoke_hysteresis"])] = vol.All(vol.Coerce(float), vol.Range(min=0.5, max=20))
            fields[vol.Optional("late_margin_minutes", default=current["late_margin_minutes"])] = vol.All(vol.Coerce(int), vol.Range(min=0, max=240))
        else:
            fields.update({
                vol.Optional("chamber_target", default=current["chamber_target"]): vol.Coerce(float),
                vol.Optional("meat_target", default=current["meat_target"]): vol.Coerce(float),
                vol.Optional("chamber_min", default=current["chamber_min"]): vol.Coerce(float),
                vol.Optional("chamber_max", default=current["chamber_max"]): vol.Coerce(float),
                vol.Optional("cook_duration", default=current["cook_duration"]): vol.Coerce(int),
                vol.Optional("rest_duration", default=current["rest_duration"]): vol.Coerce(int),
                vol.Optional("smoke_duration", default=current["smoke_duration"]): vol.All(vol.Coerce(int), vol.Range(min=0, max=10080)),
                vol.Optional("planned_cook_minutes", default=current["planned_cook_minutes"]): vol.All(vol.Coerce(int), vol.Range(min=0, max=2880)),
                vol.Optional("preheat_minutes", default=current["preheat_minutes"]): vol.All(vol.Coerce(int), vol.Range(min=0, max=240)),
                vol.Optional("late_margin_minutes", default=current["late_margin_minutes"]): vol.All(vol.Coerce(int), vol.Range(min=0, max=240)),
                vol.Optional("pull_margin", default=current["pull_margin"]): vol.Coerce(float),
                vol.Optional("lid_drop_degrees", default=current["lid_drop_degrees"]): vol.Coerce(float),
                vol.Optional("lid_pause_minutes", default=current["lid_pause_minutes"]): vol.All(vol.Coerce(int), vol.Range(min=1, max=30)),
                vol.Optional("heater_watchdog_minutes", default=current["heater_watchdog_minutes"]): vol.All(vol.Coerce(int), vol.Range(min=0, max=240)),
                vol.Optional("stall_alert", default=current["stall_alert"]): bool,
                vol.Optional("stall_minutes", default=current["stall_minutes"]): vol.All(vol.Coerce(int), vol.Range(min=10, max=180)),
                vol.Optional("stall_rise", default=current["stall_rise"]): vol.Coerce(float),
                vol.Optional("heater_hysteresis", default=current["heater_hysteresis"]): vol.Coerce(float),
                vol.Optional("charcoal_reminder_enabled", default=current["charcoal_reminder_enabled"]): bool,
                vol.Optional("charcoal_burn_minutes", default=current["charcoal_burn_minutes"]): vol.All(vol.Coerce(int), vol.Range(min=15, max=1440)),
                vol.Optional("charcoal_warning_minutes", default=current["charcoal_warning_minutes"]): vol.All(vol.Coerce(int), vol.Range(min=0, max=240)),
            })
        fields.update({
            vol.Optional("stale_minutes", default=current["stale_minutes"]): vol.All(vol.Coerce(int), vol.Range(min=0, max=120)),
            vol.Optional("notify_services", default=list(current["notify_services"] or current["notify_companion"])): notify_selector(self.hass),
            vol.Optional("notify_cook_events", default=current["notify_cook_events"]): bool,
            vol.Optional("notify_buttons", default=current["notify_buttons"]): bool,
            vol.Optional("notify_snooze_minutes", default=current["notify_snooze_minutes"]): vol.All(vol.Coerce(int), vol.Range(min=1, max=1440)),
            vol.Optional("notify_probe", default=current["notify_probe"]): bool,
            vol.Optional("notify_temperature", default=current["notify_temperature"]): bool,
            vol.Optional("notify_stage", default=current["notify_stage"]): bool,
            vol.Optional("notify_relay", default=current["notify_relay"]): bool,
            vol.Optional("notify_sensor", default=current["notify_sensor"]): bool,
        })
        return self.async_show_form(step_id="cold" if mode == MODE_COLD else "init", data_schema=vol.Schema(fields))
