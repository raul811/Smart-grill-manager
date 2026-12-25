"""Editable temperature and time settings."""
from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from .const import DEFAULTS, COLD_DEFAULTS, MODE_COLD, CONF_MEAT_SENSORS, CONF_CHAMBER_SENSOR, CONF_SMOKE_SENSOR, CONF_SMOKE_RELAY
from .entity import GrillEntity

HOT = [
    ("chamber_target", "Chamber target", 0, 250, 1, "°C"),
    ("meat_target", "Meat core target", 0, 110, 0.5, "°C"),
    ("smoke_duration", "Smoke duration", 0, 10080, 5, "min"),
    ("planned_cook_minutes", "Planned cook time", 0, 2880, 5, "min"),
]
SMOKE_SETPOINT = ("smoke_setpoint", "Smoke target temperature", 0, 60, 1, "°C")

async def async_setup_entry(hass, entry, async_add_entities):
    if entry.data.get("mode") == MODE_COLD:
        # Only what this smoker has: limits for the sensors it uses, and a thermostat target if it has a relay.
        items = []
        if entry.data.get(CONF_CHAMBER_SENSOR):
            items.append(("chamber_max", "Maximum chamber temperature", 0, 50, 1, "°C"))
        if entry.data.get(CONF_SMOKE_SENSOR):
            items.append(("smoke_max", "Maximum smoke temperature", 0, 60, 1, "°C"))
        items.append(("smoke_duration", "Smoke duration", 0, 10080, 5, "min"))
        if entry.data.get(CONF_SMOKE_RELAY):
            items.append(SMOKE_SETPOINT)
    else:
        items = HOT + [(f"probe_target_{i}", f"Meat probe {i} target", 0, 110, 0.5, "°C")
                       for i in range(1, len(entry.data.get(CONF_MEAT_SENSORS, [])) + 1)]
    async_add_entities([GrillTargetNumber(entry, *item) for item in items])

class GrillTargetNumber(GrillEntity, NumberEntity):
    def __init__(self, entry, key, name, minimum, maximum, step, unit):
        super().__init__(entry, key, name)
        self.key = key
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit
        self._attr_mode = NumberMode.BOX
        if unit == "°C":
            self._attr_device_class = NumberDeviceClass.TEMPERATURE

    @property
    def native_value(self):
        cold = self.entry.data.get("mode") == MODE_COLD
        defaults = {**DEFAULTS, **(COLD_DEFAULTS if cold else {})}
        fallback = self.entry.options.get("meat_target", defaults["meat_target"]) if self.key.startswith("probe_target_") else defaults.get(self.key, 0)
        return float(self.entry.options.get(self.key, fallback))

    async def async_set_native_value(self, value):
        options = dict(self.entry.options)
        options[self.key] = value
        self.hass.config_entries.async_update_entry(self.entry, options=options)
        self.async_write_ha_state()
