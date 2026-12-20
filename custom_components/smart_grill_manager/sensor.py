"""Temperature and cooking status sensors."""
from datetime import timedelta
from homeassistant.components.sensor import SensorEntity
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from .const import DOMAIN, CONF_CHAMBER_SENSOR, CONF_SMOKE_SENSOR, CONF_MEAT_SENSORS
from .entity import GrillEntity

async def async_setup_entry(hass, entry, async_add_entities):
    engine = hass.data[DOMAIN][entry.entry_id]
    entities = []
    mappings = [(CONF_CHAMBER_SENSOR, "Chamber temperature")]
    if entry.data.get(CONF_SMOKE_SENSOR):
        mappings.append((CONF_SMOKE_SENSOR, "Smoke temperature"))
    for key, label in mappings:
        source = entry.data.get(key)
        if source:
            entities.append(GrillSourceSensor(hass, entry, source, key, label))
    for index, source in enumerate(entry.data.get(CONF_MEAT_SENSORS, []), start=1):
        entities.append(GrillSourceSensor(hass, entry, source, f"meat_{index}", f"Meat probe {index}"))
    entities.append(GrillStatusSensor(entry, engine))
    if entry.data.get("mode") != "cold_smoke":
        entities.append(GrillTimeRemainingSensor(entry, engine))
        entities.append(GrillEstimatedCompletionSensor(entry, engine))
        if engine.data.get("charcoal_reminder_enabled"):
            entities.append(CharcoalTimeRemainingSensor(entry, engine))
            entities.append(CharcoalRefillTimeSensor(entry, engine))
    entities.append(SmokeTimeRemainingSensor(entry, engine))
    entities.append(SuggestedStartSensor(entry, engine))
    entities.append(CookHistorySensor(entry, engine))
    async_add_entities(entities)

class GrillSourceSensor(GrillEntity, SensorEntity):
    def __init__(self, hass, entry, source, suffix, name):
        super().__init__(entry, suffix, name)
        self.hass, self.source = hass, source
        self._attr_native_unit_of_measurement = "°C"
        self._attr_device_class = "temperature"
        self._attr_state_class = "measurement"
        self._attr_suggested_display_precision = 1

    @property
    def available(self):
        state = self.hass.states.get(self.source)
        return state is not None and state.state not in ("unknown", "unavailable")

    @property
    def native_value(self):
        state = self.hass.states.get(self.source)
        if state is None:
            return None
        try:
            return float(state.state)
        except (ValueError, TypeError):
            return None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_track_state_change_event(self.hass, [self.source], self._changed))

    @callback
    def _changed(self, event):
        self.async_write_ha_state()

class GrillStatusSensor(GrillEntity, SensorEntity):
    _attr_icon = "mdi:chef-hat"
    def __init__(self, entry, engine):
        super().__init__(entry, "cooking_stage", "Cooking stage")
        self.engine = engine
    @property
    def native_value(self):
        return self.engine.stage

    @property
    def extra_state_attributes(self):
        e = self.engine
        return {
            "started_at": e.started_at.isoformat() if e.started_at else None,
            "automatic_control": e.control,
        }


class GrillTimeRemainingSensor(GrillEntity, SensorEntity):
    """Estimated minutes until all configured meat probes reach target."""
    _attr_icon = "mdi:timer-sand"
    _attr_native_unit_of_measurement = "min"
    _attr_device_class = "duration"
    _attr_state_class = "measurement"
    _attr_suggested_display_precision = 0

    def __init__(self, entry, engine):
        super().__init__(entry, "estimated_time_remaining", "Estimated time remaining")
        self.engine = engine

    @property
    def native_value(self):
        return self.engine.estimate_minutes_remaining()

    @property
    def extra_state_attributes(self):
        return {
            "target_temperature": self.engine.data.get("meat_target"),
            "calculation": "Linear regression of recent meat-probe temperature readings",
            "minimum_history_minutes": 5,
        }

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        sources = self.engine.entry.data.get(CONF_MEAT_SENSORS, [])
        if sources:
            self.async_on_remove(async_track_state_change_event(self.hass, sources, self._changed))

    @callback
    def _changed(self, event):
        self.async_write_ha_state()


class GrillEstimatedCompletionSensor(GrillEntity, SensorEntity):
    """Estimated wall-clock completion time for the hot-smoking cook."""
    _attr_icon = "mdi:clock-check-outline"
    _attr_device_class = "timestamp"

    def __init__(self, entry, engine):
        super().__init__(entry, "estimated_completion", "Estimated completion")
        self.engine = engine

    @property
    def native_value(self):
        return self.engine.estimated_completion()

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        sources = self.engine.entry.data.get(CONF_MEAT_SENSORS, [])
        if sources:
            self.async_on_remove(async_track_state_change_event(self.hass, sources, self._changed))

    @callback
    def _changed(self, event):
        self.async_write_ha_state()


class CharcoalTimeRemainingSensor(GrillEntity, SensorEntity):
    """Configured-time estimate until the next charcoal refill."""
    _attr_icon = "mdi:grill"
    _attr_native_unit_of_measurement = "min"
    _attr_device_class = "duration"
    _attr_state_class = "measurement"

    def __init__(self, entry, engine):
        super().__init__(entry, "charcoal_time_remaining", "Charcoal time remaining")
        self.engine = engine

    @property
    def native_value(self):
        return self.engine.charcoal_minutes_remaining()

    @property
    def extra_state_attributes(self):
        return {
            "estimate_method": "Configured burn duration since the Charcoal added button was pressed",
            "configured_burn_minutes": self.engine.data.get("charcoal_burn_minutes"),
            "warning_minutes": self.engine.data.get("charcoal_warning_minutes"),
            "last_charcoal_added": self.engine.charcoal_added_at,
        }

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_track_time_interval(self.hass, self._refresh, timedelta(seconds=30)))

    @callback
    def _refresh(self, now):
        self.async_write_ha_state()


class CharcoalRefillTimeSensor(GrillEntity, SensorEntity):
    """Estimated time at which the configured charcoal load is due for refill."""
    _attr_icon = "mdi:clock-alert-outline"
    _attr_device_class = "timestamp"

    def __init__(self, entry, engine):
        super().__init__(entry, "charcoal_refill_time", "Estimated charcoal refill time")
        self.engine = engine

    @property
    def native_value(self):
        return self.engine.charcoal_refill_time()

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_track_time_interval(self.hass, self._refresh, timedelta(seconds=30)))

    @callback
    def _refresh(self, now):
        self.async_write_ha_state()


class SmokeTimeRemainingSensor(GrillEntity, SensorEntity):
    _attr_icon = "mdi:smoke"
    _attr_native_unit_of_measurement = "min"
    _attr_device_class = "duration"

    def __init__(self, entry, engine):
        super().__init__(entry, "smoke_time_remaining", "Smoke time remaining")
        self.engine = engine

    @property
    def native_value(self):
        return self.engine.smoke_minutes_remaining()


class CookHistorySensor(GrillEntity, SensorEntity):
    """Number of saved cooks, with the latest ten as attributes."""
    _attr_icon = "mdi:history"
    _unrecorded_attributes = frozenset({"cooks"})

    def __init__(self, entry, engine):
        super().__init__(entry, "cook_history", "Cook history")
        self.engine = engine

    @property
    def native_value(self):
        return len(self.engine.history)

    @property
    def extra_state_attributes(self):
        hidden = ("samples", "series")
        return {"cooks": [{k: v for k, v in c.items() if k not in hidden} for c in reversed(self.engine.history[-10:])]}


class SuggestedStartSensor(GrillEntity, SensorEntity):
    """When to start so the food is ready at the Serve at time."""
    _attr_icon = "mdi:clock-start"
    _attr_device_class = "timestamp"

    def __init__(self, entry, engine):
        super().__init__(entry, "suggested_start", "Suggested start time")
        self.engine = engine

    @property
    def native_value(self):
        return self.engine.suggested_start()

    @property
    def extra_state_attributes(self):
        minutes = self.engine.planned_minutes()
        return {"planned_minutes": round(minutes) if minutes else None}
