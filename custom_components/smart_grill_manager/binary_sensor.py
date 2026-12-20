"""Safety and sensor health binary sensors."""
from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.helpers.event import async_track_time_interval
from datetime import timedelta
from .const import DOMAIN,CONF_CHAMBER_SENSOR,CONF_SMOKE_SENSOR,CONF_MEAT_SENSORS
from .entity import GrillEntity

async def async_setup_entry(hass,entry,async_add_entities):
    engine=hass.data[DOMAIN][entry.entry_id]
    async_add_entities([GrillSafetySensor(entry,engine),GrillProbeHealthSensor(entry,engine),GrillStallSensor(entry,engine)] + ([] if entry.data.get("mode")=="cold_smoke" else [GrillLidSensor(entry,engine)]))

class GrillSafetySensor(GrillEntity,BinarySensorEntity):
    _attr_device_class="problem"
    def __init__(self,entry,engine):
        super().__init__(entry,"safety_trip","Safety trip"); self.engine=engine
    @property
    def is_on(self):
        return self.engine._tripped or self.engine._heater_fault is not None
    @property
    def extra_state_attributes(self):
        return {"fault": self.engine._heater_fault}

class GrillProbeHealthSensor(GrillEntity,BinarySensorEntity):
    _attr_device_class="problem"
    def __init__(self,entry,engine):
        super().__init__(entry,"probe_problem","Probe problem"); self.engine=engine
    @property
    def is_on(self):
        for source in self.engine._sensor_sources():
            if not self.engine._is_available(source): return True
        return False

class GrillStallSensor(GrillEntity,BinarySensorEntity):
    _attr_device_class="problem"
    def __init__(self,entry,engine):
        super().__init__(entry,"meat_stall","Meat stall"); self.engine=engine
    @property
    def is_on(self):
        return self.engine.stage=="smoking" and bool(self.engine.stalled)

class GrillLidSensor(GrillEntity,BinarySensorEntity):
    _attr_icon="mdi:door-open"
    def __init__(self,entry,engine):
        super().__init__(entry,"lid_open","Lid open"); self.engine=engine
    @property
    def is_on(self):
        return self.engine.lid_open()
