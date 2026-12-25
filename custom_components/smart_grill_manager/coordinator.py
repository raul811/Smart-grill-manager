"""Cooking state machine, notifications, and software safety interlocks."""
from __future__ import annotations

import asyncio
import re
from datetime import timedelta
from collections import defaultdict, deque
import logging
import statistics

from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.util import dt as dt_util
from homeassistant.helpers.storage import Store
from homeassistant.helpers.start import async_at_started

from .notifier import Notifier
from .const import (
    DEFAULTS, DOMAIN, MODE_COLD, MODE_HOT, CONF_CHAMBER_SENSOR,
    CONF_SMOKE_SENSOR, CONF_MEAT_SENSORS, CONF_HEATER, CONF_SMOKE_RELAY,
    CONF_FAN, COLD_DEFAULTS, COLD_RECIPES, RECIPES,
)

_LOGGER = logging.getLogger(__name__)

ACTIVE_STAGES = ("preheating", "smoking", "resting")
HEATING_STAGES = ("preheating", "smoking")
COOK_STAGES = ("smoking",)
HISTORY_LIMIT = 50
STALL_FLOOR = 55.0  # Ignore flat readings below this meat temperature.
HOT_PROFILE_KEYS = ("chamber_target", "meat_target", "smoke_duration", "cook_duration", "rest_duration", "planned_cook_minutes")
COLD_PROFILE_KEYS = ("chamber_max", "smoke_max", "smoke_duration", "smoke_setpoint")
STAGE_TITLES = {"preheating": "Preheating", "smoking": "Smoking started", "resting": "Resting started", "complete": "Cooking finished"}
ALARM_TITLES = {
    "chamber_stale": "Chamber sensor frozen", "smoke_stale": "Smoke sensor frozen", "smoke_high": "Smoke too hot", "chamber_high": "Chamber too hot",
    "chamber_low": "Chamber too cold", "heater_no_rise": "Heater fault", "heater_stuck": "Heater fault",
}
CRITICAL_ALARMS = {"smoke_stale", "chamber_stale", "chamber_high", "heater_no_rise", "heater_stuck"}  # not held back by Snooze
COMPANION_DATA = {"ttl": 0, "priority": "high", "channel": "Smart Grill", "importance": "high",
                  "push": {"interruption-level": "time-sensitive"}}

class GrillEngine:
    """One independent cooking engine per config entry."""

    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry
        cold = entry.data.get("mode") == MODE_COLD
        self.data = {**DEFAULTS, **(COLD_DEFAULTS if cold else {}), **entry.options}
        self.stage = "idle"
        self.started_at = None
        self.stage_started_at = None
        self.stage_deadline = None
        self._unsubs = []
        self._last_alarm = {}
        self._last_sensor_availability = {}
        self._last_relay_states = {}
        self._tripped = False
        self._notifying = False
        # Recent meat-probe samples used for a conservative rate-of-rise estimate.
        self._meat_history = defaultdict(lambda: deque(maxlen=400))
        self._state_store = Store(hass, 1, f"{DOMAIN}_{entry.entry_id}_state")
        self._lock = asyncio.Lock()
        self._listeners = []
        self.smoke_deadline = None
        self.current_cook = None
        self.history = []
        self.stalled = set()
        self.smoke_done = False
        # Automatic control on/off. Off means monitoring only.
        self.control = not cold and bool(self.data.get("heater_control"))
        self._charcoal_store = Store(hass, 1, f"{DOMAIN}_{entry.entry_id}_charcoal")
        self.charcoal_added_at = None
        self._charcoal_warning_sent = False
        self.custom_profiles = {}
        self.probe_alerts = set()
        self.serve_at = None
        self._reminded_for = None
        self._late_notified = False
        self._chamber_hist = deque(maxlen=40)
        self._lid_until = None
        self._heater_on_since = self._heater_on_temp = None
        self._heater_off_since = self._heater_off_temp = None
        self._heater_fault = None
        self._cook_sample_at = None
        self.profile_name = ""
        self._structural = bool(self.data.get("charcoal_reminder_enabled"))
        self.notifications_on = bool(self.data.get("notifications", True))
        self.notifier = Notifier(
            hass, entry.entry_id, self._notify_services(),
            buttons=bool(self.data.get("notify_buttons", True)),
            snooze_minutes=int(self.data.get("notify_snooze_minutes", 15)),
        )
        self.notifier.register_action("stop", "Stop cooking", self.async_stop_cook)
        self.notifier.register_action("reset", "Reset cooking", self.async_reset_cook)
        self.notifier.register_action("charcoal", "Charcoal added", self.async_mark_charcoal_added)

    @property
    def name(self):
        return self.entry.data.get("name", "Grill")

    def get_source(self, key):
        return self.entry.data.get(key)

    def state_float(self, entity_id):
        if not entity_id:
            return None
        state = self.hass.states.get(entity_id)
        if state is None or state.state in ("unknown", "unavailable"):
            return None
        try:
            value = float(state.state)
        except (ValueError, TypeError):
            return None
        if state.attributes.get("unit_of_measurement") == "°F":
            value = (value - 32) * 5 / 9
        return value

    def _t(self, value, digits=1):
        """Format a Celsius value in the temperature unit Home Assistant uses."""
        units = self.hass.config.units
        return f"{units.temperature(float(value), '°C'):.{digits}f}{units.temperature_unit}"

    def _device_id(self):
        try:
            from homeassistant.helpers import device_registry as dr
            device = dr.async_get(self.hass).async_get_device(identifiers={(DOMAIN, self.entry.entry_id)})
            return device.id if device else None
        except Exception:  # pragma: no cover - registry unavailable
            return None

    def _fire(self, event, **extra):
        self.hass.bus.async_fire(f"{DOMAIN}_{event}", {
            "entry_id": self.entry.entry_id, "device_id": self._device_id(),
            "name": self.name, "stage": self.stage, **extra,
        })

    def probe_target(self, number):
        """Target for meat probe `number` (1-based); falls back to the common meat target."""
        return float(self.data.get(f"probe_target_{number}", self.data["meat_target"]))

    def _stale(self, entity_id):
        """True when a sensor has stopped reporting."""
        limit = float(self.data.get("stale_minutes", 5))
        state = self.hass.states.get(entity_id) if entity_id else None
        if limit <= 0 or state is None:
            return False
        # last_reported also advances when the same value is reported again.
        reported = getattr(state, "last_reported", None) or state.last_updated
        return dt_util.utcnow() - reported > timedelta(minutes=limit)

    def chamber_stale(self):
        return self._stale(self.get_source(CONF_CHAMBER_SENSOR))

    def smoke_stale(self):
        return self._stale(self.get_source(CONF_SMOKE_SENSOR))

    def chamber(self):
        # A frozen reading counts as missing, so every heater interlock applies.
        if self.chamber_stale():
            return None
        return self.state_float(self.get_source(CONF_CHAMBER_SENSOR))

    def smoke(self):
        # A frozen smoke reading counts as missing, so the smoke generator stays off.
        if self.smoke_stale():
            return None
        return self.state_float(self.get_source(CONF_SMOKE_SENSOR))

    def meat_values(self):
        return [self.state_float(x) for x in self.entry.data.get(CONF_MEAT_SENSORS, [])]

    def _all_sources(self):
        sources = []
        for key in (CONF_CHAMBER_SENSOR, CONF_SMOKE_SENSOR):
            if self.get_source(key):
                sources.append(self.get_source(key))
        sources.extend(self.entry.data.get(CONF_MEAT_SENSORS, []))
        sources.extend(self.get_source(k) for k in (CONF_HEATER, CONF_SMOKE_RELAY, CONF_FAN) if self.get_source(k))
        return list(dict.fromkeys(sources))

    async def async_start(self):
        saved = await self._charcoal_store.async_load()
        if saved and saved.get("charcoal_added_at"):
            self.charcoal_added_at = dt_util.parse_datetime(saved["charcoal_added_at"])
            self._charcoal_warning_sent = bool(saved.get("warning_sent", False))
        await self._restore()
        sources = self._all_sources()
        if sources:
            self._unsubs.append(async_track_state_change_event(self.hass, sources, self._state_changed))
        self._unsubs.append(async_track_time_interval(self.hass, self._tick, timedelta(seconds=5)))
        self._unsubs.append(self.notifier.start())
        self._last_sensor_availability = {x: self._is_available(x) for x in self._sensor_sources()}
        now = dt_util.utcnow()
        for entity_id in self.entry.data.get(CONF_MEAT_SENSORS, []):
            value = self.state_float(entity_id)
            if value is not None:
                self._meat_history[entity_id].append((now, value))
        self._publish()

    async def _restore(self):
        saved = await self._state_store.async_load() or {}
        parse = lambda v: dt_util.parse_datetime(v) if v else None
        self.history = saved.get("history", [])
        self.current_cook = saved.get("current_cook")
        self.stalled = set(saved.get("stalled", []))
        self.control = saved.get("control", self.control)
        self.smoke_done = saved.get("smoke_done", False)
        self.notifications_on = saved.get("notifications_on", self.notifications_on)
        self.custom_profiles = saved.get("custom_profiles", {})
        self.probe_alerts = set(saved.get("probe_alerts", []))
        self.serve_at = parse(saved.get("serve_at"))
        self._reminded_for = saved.get("reminded_for")
        stage = saved.get("stage", "idle")
        self.stage = stage if stage in ACTIVE_STAGES + ("complete",) else "idle"
        for key in ("started_at", "stage_started_at", "stage_deadline", "smoke_deadline"):
            setattr(self, key, parse(saved.get(key)))
        if self.stage in ACTIVE_STAGES and not self.hass.is_running:
            async_at_started(self.hass, self._notify_resumed)

    async def _notify_resumed(self, _hass):
        await self.async_notify(f"The {self.stage} stage continues after the restart.", title="Cook resumed", tag="cook")

    def _snapshot(self):
        iso = lambda v: v.isoformat() if v else None
        return {
            "stage": self.stage,
            "control": self.control,
            "smoke_done": self.smoke_done,
            "notifications_on": self.notifications_on,
            "started_at": iso(self.started_at),
            "stage_started_at": iso(self.stage_started_at),
            "stage_deadline": iso(self.stage_deadline),
            "smoke_deadline": iso(self.smoke_deadline),
            "current_cook": self.current_cook,
            "history": self.history,
            "stalled": list(self.stalled),
            "custom_profiles": self.custom_profiles,
            "probe_alerts": list(self.probe_alerts),
            "serve_at": iso(self.serve_at),
            "reminded_for": self._reminded_for,
        }

    async def _save(self):
        await self._state_store.async_save(self._snapshot())

    async def async_stop(self):
        await self._save()
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()

    def _sensor_sources(self):
        return [x for x in [self.get_source(CONF_CHAMBER_SENSOR), self.get_source(CONF_SMOKE_SENSOR)] + self.entry.data.get(CONF_MEAT_SENSORS, []) if x]

    def _is_available(self, entity_id):
        state = self.hass.states.get(entity_id)
        return state is not None and state.state not in ("unknown", "unavailable")

    @callback
    def _state_changed(self, event):
        entity_id = event.data.get("entity_id")
        if entity_id in self._sensor_sources():
            available = self._is_available(entity_id)
            previous = self._last_sensor_availability.get(entity_id)
            self._last_sensor_availability[entity_id] = available
            if previous is not None and previous != available and self.data.get("notify_sensor"):
                self.hass.async_create_task(self.async_notify(
                    entity_id, title=f"Sensor {'recovered' if available else 'unavailable'}", tag=f"sensor_{entity_id}"
                ))
        if entity_id in [self.get_source(k) for k in (CONF_HEATER, CONF_SMOKE_RELAY, CONF_FAN)]:
            state = self.hass.states.get(entity_id)
            current = state.state if state else "unavailable"
            previous = self._last_relay_states.get(entity_id)
            self._last_relay_states[entity_id] = current
            if previous is not None and previous != current and self.data.get("notify_relay"):
                self.hass.async_create_task(self.async_notify(f"{entity_id} changed to {current}", title="Relay changed", tag=f"relay_{entity_id}", actions=()))
        self.hass.async_create_task(self.async_evaluate())

    async def _tick(self, now):
        await self.async_evaluate()

    def _sample_meat(self):
        now = dt_util.utcnow()
        for entity_id in self.entry.data.get(CONF_MEAT_SENSORS, []):
            value = self.state_float(entity_id)
            history = self._meat_history[entity_id]
            if value is None:
                history.clear()
            elif not history or (now - history[-1][0]).total_seconds() >= 30:
                history.append((now, value))

    async def _evaluate_stall(self):
        if self.entry.data.get("mode") == MODE_COLD or self.stage not in COOK_STAGES or not self.data.get("stall_alert", True) or self.lid_open():
            return
        window = max(10, int(self.data.get("stall_minutes", 45)))
        rise = float(self.data.get("stall_rise", 1.0))
        now = dt_util.utcnow()
        for number, entity_id in enumerate(self.entry.data.get(CONF_MEAT_SENSORS, []), 1):
            target = self.probe_target(number)
            history = self._meat_history.get(entity_id)
            if not history or (now - history[0][0]).total_seconds() < window * 60:
                continue
            values = [v for t, v in history if (now - t).total_seconds() <= window * 60]
            current = history[-1][1]
            flat = (STALL_FLOOR <= current < target - 2
                    and values and max(values) - min(values) <= rise)
            if flat and entity_id not in self.stalled:
                self.stalled.add(entity_id)
                self._fire("stall", probe=number, temperature=current)
                await self._save()
                await self.async_notify(
                    f"Meat probe {number} has stayed near {self._t(current)} for {window} minutes. "
                    "Check the probe and fire, and consider wrapping the meat.",
                    title=f"Meat probe {number} stalled", tag=f"probe_{number}",
                )
            elif not flat and values and values[-1] - min(values) > rise:
                self.stalled.discard(entity_id)

    async def _evaluate_smoke_timer(self):
        if not self.smoke_deadline or dt_util.utcnow() < self.smoke_deadline:
            return
        self.smoke_deadline = None
        self.smoke_done = True
        relay = self.get_source(CONF_SMOKE_RELAY) if self.control else None
        if relay:
            await self._turn_off(relay)
        await self._save()
        await self.async_notify("Smoke time completed." + (" Smoke generator switched off." if relay else ""), title="Smoke time finished", tag="smoke")
        if self.entry.data.get("mode") == MODE_COLD and self.stage == "smoking":
            await self._set_stage("complete", "Cold smoke finished.")

    def smoke_minutes_remaining(self):
        if not self.smoke_deadline:
            return None
        return max(0, round((self.smoke_deadline - dt_util.utcnow()).total_seconds() / 60))

    def _track_peaks(self):
        if not self.current_cook or self.stage not in ACTIVE_STAGES:
            return
        readings = [("peak_chamber", self.chamber()), ("peak_smoke", self.smoke())]
        readings += [(f"peak_meat_{i}", v) for i, v in enumerate(self.meat_values(), 1)]
        changed = False
        for key, value in readings:
            if value is not None and (self.current_cook.get(key) is None or value > self.current_cook[key]):
                self.current_cook[key] = value
                changed = True
        if changed:
            self._state_store.async_delay_save(self._snapshot, 30)

    def _finish_cook(self, outcome):
        if not self.current_cook:
            return
        record, self.current_cook = self.current_cook, None
        now = dt_util.utcnow()
        record["ended"] = now.isoformat()
        record["duration_minutes"] = round((now - self.started_at).total_seconds() / 60) if self.started_at else None
        record["outcome"] = outcome
        self.history = (self.history + [record])[-HISTORY_LIMIT:]
        for older in self.history[:-10]:
            older.pop("samples", None)

    @property
    def cook_notes(self):
        record = self.current_cook or (self.history[-1] if self.history else {})
        return record.get("notes", "")

    async def async_set_notes(self, notes):
        record = self.current_cook or (self.history[-1] if self.history else None)
        if record is None:
            raise HomeAssistantError("Start a cook before adding notes.")
        record["notes"] = notes
        await self._save()
        self._publish()


    async def async_evaluate(self):
        async with self._lock:
            await self._evaluate()

    async def _evaluate(self):
        self._sample_meat()
        chamber = self.chamber()
        smoke = self.smoke()
        self._detect_lid(chamber)
        mode = self.entry.data.get("mode", MODE_HOT)
        chamber_max = float(self.data["chamber_max"])
        smoke_max = float(self.data["smoke_max"])
        await self._evaluate_charcoal()
        await self._evaluate_smoke_timer()
        await self._control_outputs()
        await self._evaluate_stall()
        await self._evaluate_probes()
        await self._evaluate_plan()
        self._track_peaks()
        self._sample_cook()

        if self.chamber_stale():
            await self._alarm_once("chamber_stale", "Chamber sensor has stopped updating. Check the sensor and fire. Any assigned heater is switched off.")
        else:
            self._last_alarm.pop("chamber_stale", None)
        if self.get_source(CONF_SMOKE_SENSOR) and self.smoke_stale():
            await self._alarm_once("smoke_stale", "Smoke sensor has stopped updating. Check the sensor. The smoke generator stays off until it reports again.")
        else:
            self._last_alarm.pop("smoke_stale", None)

        # Fail-safe trip: if the chamber sensor is missing or the chamber exceeds
        # the configured maximum, turn the assigned heater relay off.
        heater = self.get_source(CONF_HEATER)
        if heater:
            if chamber is None or chamber >= chamber_max or (
                mode == MODE_COLD and self.data.get("cold_smoke_heater_lockout", True)
            ):
                if self._is_on(heater):
                    await self._turn_off(heater)
                self._tripped = True
            elif self._tripped and chamber is not None and chamber < chamber_max:
                self._tripped = False

        if heater:
            await self._watch_heater(heater, chamber)

        if smoke is not None and smoke >= smoke_max:
            relay = self.get_source(CONF_SMOKE_RELAY)
            if relay and self._is_on(relay):
                await self._turn_off(relay)
            await self._alarm_once("smoke_high", f"Smoke is at {self._t(smoke)}. Smoke generator relay switched off.")

        if chamber is not None:
            if chamber >= chamber_max:
                if mode != MODE_COLD:
                    effect = " Heater switched off."
                elif self.smoke_control_source() == "chamber":
                    effect = " Smoke generator switched off."
                else:
                    effect = " The smoke generator follows the smoke sensor."
                await self._alarm_once("chamber_high", f"Chamber is at {self._t(chamber)}, above its limit.{effect}")
            elif chamber < float(self.data["chamber_min"]) and not self.lid_open():
                await self._alarm_once("chamber_low", f"Chamber is at {self._t(chamber)}, below the minimum.")
            else:
                self._last_alarm.pop("chamber_high", None)
                self._last_alarm.pop("chamber_low", None)
        if smoke is not None and smoke < smoke_max:
            self._last_alarm.pop("smoke_high", None)

        # Optional thermostat control. Only runs if explicitly enabled and all
        # interlocks pass. Heater relay remains OFF in cold-smoke mode by default.
        # The thermostat only heats while a cook is preheating or smoking.
        if (heater and self.control and mode != MODE_COLD and not self._heater_fault
                and self.stage in HEATING_STAGES):
            if chamber is None or chamber >= chamber_max:
                if self._is_on(heater):
                    await self._turn_off(heater)
            else:
                target = self.chamber_setpoint()
                hysteresis = float(self.data["heater_hysteresis"])
                if chamber < target - hysteresis and not self._is_on(heater):
                    await self._turn_on(heater)
                elif chamber > target and self._is_on(heater):
                    await self._turn_off(heater)

        if self.stage == "preheating" and chamber is not None and chamber >= self.chamber_setpoint():
            await self._set_stage("smoking", "Chamber target reached. Smoking stage started.")
        if self.stage in COOK_STAGES and self.entry.data.get("mode") != MODE_COLD:
            configured_probes = self.entry.data.get(CONF_MEAT_SENSORS, [])
            values = [self.state_float(entity_id) for entity_id in configured_probes]
            valid_values = [value for value in values if value is not None]
            # With multiple probes, wait until every configured, available probe
            # reaches target; unavailable probes are reported separately.
            if valid_values and len(valid_values) == len(configured_probes) and all(value >= self.probe_target(i) for i, value in enumerate(valid_values, 1)):
                await self._set_stage("resting", "All meat probes reached the target. Resting stage started.")
            elif self.stage_deadline and dt_util.utcnow() >= self.stage_deadline:
                await self._set_stage("resting", "Configured cooking duration elapsed. Resting stage started.")
        if self.stage == "resting" and self.stage_deadline and dt_util.utcnow() >= self.stage_deadline:
            await self._set_stage("complete", "Resting time completed. Cooking finished.")

        self._publish()


    def estimate_minutes_remaining(self):
        """Estimate remaining hot-cook time from recent meat-probe temperature rise.

        Requires at least 3 readings spanning 5 minutes. Returns the slowest
        probe's estimate so all configured probes are expected to reach target.
        A timer-based completion is not inferred here.
        """
        if self.entry.data.get("mode") == MODE_COLD or self.stage not in HEATING_STAGES or self.lid_open():
            return None
        probes = self.entry.data.get(CONF_MEAT_SENSORS, [])
        if not probes:
            return None
        now = dt_util.utcnow()
        estimates = []
        for number, entity_id in enumerate(probes, 1):
            target = self.probe_target(number)
            current = self.state_float(entity_id)
            if current is None:
                return None
            if current >= target:
                estimates.append(0.0)
                continue
            samples = [(t, v) for t, v in self._meat_history.get(entity_id, [])
                       if (now - t).total_seconds() <= 20 * 60]
            if len(samples) < 3:
                return None
            elapsed_minutes = (samples[-1][0] - samples[0][0]).total_seconds() / 60.0
            if elapsed_minutes < 5:
                return None
            x = [(t - samples[0][0]).total_seconds() / 60.0 for t, _ in samples]
            y = [v for _, v in samples]
            mean_x, mean_y = statistics.mean(x), statistics.mean(y)
            variance = sum((value - mean_x) ** 2 for value in x)
            if variance <= 0:
                return None
            slope = sum((xv - mean_x) * (yv - mean_y) for xv, yv in zip(x, y)) / variance
            if slope <= 0.01:
                return None
            estimate = (target - current) / slope
            if estimate < 0 or estimate > 7 * 24 * 60:
                return None
            estimates.append(estimate)
        return round(max(estimates)) if estimates else None

    def estimated_completion(self):
        """Return estimated completion as a UTC datetime, when calculable."""
        minutes = self.estimate_minutes_remaining()
        return dt_util.utcnow() + timedelta(minutes=minutes) if minutes is not None else None

    @property
    def charcoal_enabled(self):
        return (self.entry.data.get("mode", MODE_HOT) == MODE_HOT
                and bool(self.data.get("charcoal_reminder_enabled", False)))

    def charcoal_minutes_remaining(self):
        if not self.charcoal_enabled or self.charcoal_added_at is None:
            return None
        burn_minutes = max(1, int(self.data.get("charcoal_burn_minutes", 240)))
        elapsed = (dt_util.utcnow() - self.charcoal_added_at).total_seconds() / 60
        return max(0, round(burn_minutes - elapsed))

    def charcoal_refill_time(self):
        if not self.charcoal_enabled or self.charcoal_added_at is None:
            return None
        from datetime import timezone
        burn_minutes = max(1, int(self.data.get("charcoal_burn_minutes", 240)))
        return self.charcoal_added_at + timedelta(minutes=burn_minutes)

    async def async_mark_charcoal_added(self):
        if not self.charcoal_enabled:
            return
        self.charcoal_added_at = dt_util.utcnow()
        self._charcoal_warning_sent = False
        await self._save_charcoal_state()
        await self.async_notify("The refill countdown has restarted.", title="Charcoal added", tag="charcoal", actions=())
        self._publish()

    async def _save_charcoal_state(self):
        await self._charcoal_store.async_save({
            "charcoal_added_at": self.charcoal_added_at.isoformat() if self.charcoal_added_at else None,
            "warning_sent": self._charcoal_warning_sent,
        })

    async def _evaluate_charcoal(self):
        if not self.charcoal_enabled or self.charcoal_added_at is None:
            return
        remaining = self.charcoal_minutes_remaining()
        warning = max(0, int(self.data.get("charcoal_warning_minutes", 30)))
        if remaining is not None and remaining <= warning and not self._charcoal_warning_sent:
            self._charcoal_warning_sent = True
            await self._save_charcoal_state()
            await self.async_notify(
                f"About {remaining} minutes of the expected charcoal burn time remain. Add fresh charcoal if the cook needs to continue.",
                title="Charcoal refill soon", tag="charcoal", actions=("charcoal", "snooze", "stop"),
            )

    def _is_on(self, entity_id):
        state = self.hass.states.get(entity_id)
        return bool(state and state.state == "on")

    async def _turn_on(self, entity_id):
        await self.hass.services.async_call("switch", "turn_on", {"entity_id": entity_id}, blocking=True)

    async def _turn_off(self, entity_id):
        await self.hass.services.async_call("switch", "turn_off", {"entity_id": entity_id}, blocking=True)

    async def _alarm_once(self, key, message):
        if not self._last_alarm.get(key):
            self._last_alarm[key] = True
            self._fire("alarm", alarm=key, message=message)
            if self.data.get("notify_temperature"):
                await self.async_notify(message, title=ALARM_TITLES.get(key, "Alarm"), tag=f"alarm_{key}", critical=key in CRITICAL_ALARMS)

    # ----- notifications -----
    def _notify_services(self):
        """Chosen notify services, including settings saved by older versions."""
        names = list(self.data.get("notify_services") or []) + list(self.data.get("notify_companion") or [])
        if not names and self.entry.options.get("notify_service"):
            names = [self.entry.options["notify_service"]]
        return names

    def _configure_notifier(self):
        self.notifier.configure(
            self._notify_services(),
            buttons=bool(self.data.get("notify_buttons", True)),
            snooze_minutes=int(self.data.get("notify_snooze_minutes", 15)),
        )

    async def async_notify(self, message, *, title=None, tag=None, actions=None, critical=False):
        """Send a message unless notifications are off or snoozed. Critical ones ignore Snooze."""
        if not self.notifications_on:
            return 0
        if actions is None:  # while a cook runs the message carries Stop, Reset and Snooze
            actions = ("stop", "reset", "snooze") if self.stage in ACTIVE_STAGES else ()
        eid = self.entry.entry_id
        return await self.notifier.async_send(
            f"{self.name}: {title}" if title else self.name, message,
            tag=f"{DOMAIN}_{eid}_{tag}" if tag else None, group=f"{DOMAIN}_{eid}",
            actions=actions, data=COMPANION_DATA, force=critical,
        )

    async def async_set_notifications(self, enabled):
        self.notifications_on = bool(enabled)
        await self._save()
        self._publish()

    async def async_snooze_notifications(self, minutes=None):
        """Hold notifications for `minutes` (the default if empty). 0 ends a snooze."""
        if minutes == 0:
            self.notifier.unsnooze()
        else:
            self.notifier.snooze(int(minutes) if minutes else None)
        self._publish()

    async def async_send_test(self):
        """Send a test message to every destination, ignoring Snooze and the on/off switch."""
        if not self.notifier.has_destinations:
            raise HomeAssistantError("No notification service is selected. Choose one in Configure.")
        sent = await self.notifier.async_send(
            f"{self.name}: Test", "This is a test notification from Smart Grill Manager.",
            tag=f"{DOMAIN}_{self.entry.entry_id}_test", group=f"{DOMAIN}_{self.entry.entry_id}",
            actions=("snooze",), data=COMPANION_DATA, force=True,
        )
        if not sent:
            raise HomeAssistantError("The test notification could not be sent. Check the log for details.")
        return sent

    # ----- lid, probes, plan, heater watchdog, samples -----
    def lid_open(self):
        return bool(self._lid_until and dt_util.utcnow() < self._lid_until)

    def _detect_lid(self, chamber):
        if chamber is None:
            return
        now = dt_util.utcnow()
        history = self._chamber_hist
        if not history or (now - history[-1][0]).total_seconds() >= 15:
            history.append((now, chamber))
        drop = float(self.data.get("lid_drop_degrees", 8))
        if drop <= 0 or self.entry.data.get("mode") == MODE_COLD or self.stage != "smoking":
            return
        recent = [v for t, v in history if (now - t).total_seconds() <= 120]
        if recent and max(recent) - chamber >= drop:
            was_open = self.lid_open()
            self._lid_until = now + timedelta(minutes=max(1, int(self.data.get("lid_pause_minutes", 5))))
            if not was_open:
                self._fire("lid_open", temperature=chamber)

    async def _evaluate_probes(self):
        if self.entry.data.get("mode") == MODE_COLD or self.stage not in COOK_STAGES:
            return
        margin = float(self.data.get("pull_margin", 5.0))
        for number, value in enumerate(self.meat_values(), 1):
            if value is None:
                continue
            target = self.probe_target(number)
            done, soon = f"done_{number}", f"soon_{number}"
            if value >= target and done not in self.probe_alerts:
                self.probe_alerts.update({done, soon})
                self._fire("probe_target_reached", probe=number, temperature=value, target=target)
                await self._save()
                if self.data.get("notify_probe", True):
                    await self.async_notify(f"Reached its target of {self._t(target)} (now {self._t(value)}).", title=f"Meat probe {number} ready", tag=f"probe_{number}")
            elif margin > 0 and target - margin <= value < target and soon not in self.probe_alerts:
                self.probe_alerts.add(soon)
                self._fire("probe_pull_soon", probe=number, temperature=value, target=target)
                await self._save()
                if self.data.get("notify_probe", True):
                    await self.async_notify(f"At {self._t(value)}, close to its target of {self._t(target)}. Get ready to pull it.", title=f"Meat probe {number} almost ready", tag=f"probe_{number}")

    def planned_minutes(self):
        """Total minutes from start to ready, for planning only."""
        cold = self.entry.data.get("mode") == MODE_COLD
        if cold:
            minutes = float(self.data.get("smoke_duration", 0))
            return minutes if minutes > 0 else None
        cook = float(self.data.get("planned_cook_minutes", 0)) or float(self.data.get("cook_duration", 0))
        if cook > 0:
            return float(self.data.get("preheat_minutes", 30)) + cook + float(self.data.get("rest_duration", 0))
        recipe = self.entry.data.get("recipe", "custom")
        totals = [c["duration_minutes"] for c in self.history
                  if c.get("recipe") == recipe and c.get("outcome") == "completed" and c.get("duration_minutes")]
        return float(statistics.median(totals)) if totals else None

    def suggested_start(self):
        minutes = self.planned_minutes()
        if self.serve_at is None or minutes is None:
            return None
        return self.serve_at - timedelta(minutes=minutes)

    def _clear_plan(self):
        self.serve_at = None
        self._reminded_for = None
        self._late_notified = False

    async def async_set_serve_at(self, value):
        self.serve_at = value
        self._reminded_for = None
        self._late_notified = False
        await self._save()
        self._publish()

    def _local_time(self, value):
        return dt_util.as_local(value).strftime("%H:%M")

    async def _evaluate_plan(self):
        if self.serve_at is None or not self.data.get("notify_cook_events", True):
            return
        now = dt_util.utcnow()
        if self.stage == "idle":
            start = self.suggested_start()
            key = self.serve_at.isoformat()
            if start and start <= now < start + timedelta(hours=2) and self._reminded_for != key:
                self._reminded_for = key
                await self._save()
                self._fire("time_to_start", serve_at=key)
                await self.async_notify(f"Start now to be ready by {self._local_time(self.serve_at)}.", title="Time to start", tag="plan")
        elif self.entry.data.get("mode") != MODE_COLD and self.stage in ("preheating", "smoking"):
            remaining = self.estimate_minutes_remaining()
            if remaining is None and self.stage_deadline:
                remaining = max(0.0, (self.stage_deadline - now).total_seconds() / 60)
            if remaining is None:
                return
            ready = now + timedelta(minutes=remaining + float(self.data.get("rest_duration", 0)))
            late = (ready - self.serve_at).total_seconds() / 60
            margin = float(self.data.get("late_margin_minutes", 15))
            if late > margin and not self._late_notified:
                self._late_notified = True
                self._fire("running_late", minutes_late=round(late))
                await self.async_notify(
                    f"Expected ready at {self._local_time(ready)}, serving at {self._local_time(self.serve_at)} ({round(late)} min late).",
                    title="Running late", tag="plan")
            elif late <= margin - 5:
                self._late_notified = False

    def _clear_fault(self):
        self._heater_fault = None
        for key in ("heater_no_rise", "heater_stuck"):
            self._last_alarm.pop(key, None)

    async def _fault(self, key, message):
        self._heater_fault = key
        heater = self.get_source(CONF_HEATER)
        if heater and self._is_on(heater):
            await self._turn_off(heater)
        self._heater_on_since = self._heater_off_since = None
        self._fire("heater_fault", fault=key)
        await self._alarm_once(key, message)

    async def _watch_heater(self, heater, chamber):
        """Latch the heater off if it runs without warming, or heat appears with it off."""
        minutes = float(self.data.get("heater_watchdog_minutes", 20))
        if minutes <= 0 or self.entry.data.get("mode") == MODE_COLD or chamber is None:
            self._heater_on_since = self._heater_off_since = None
            return
        now = dt_util.utcnow()
        if self._is_on(heater):
            self._heater_off_since = None
            if self._heater_on_since is None or chamber - self._heater_on_temp >= 2.0:
                self._heater_on_since, self._heater_on_temp = now, chamber
            elif now - self._heater_on_since >= timedelta(minutes=minutes):
                await self._fault("heater_no_rise", f"The heater ran for {int(minutes)} minutes without warming the chamber. It is switched off. Check the heater, sensor and insulation.")
            return
        self._heater_on_since = None
        if self.stage not in HEATING_STAGES or self.lid_open():
            self._heater_off_since = None
            return
        if self._heater_off_since is None or chamber < self._heater_off_temp:
            self._heater_off_since, self._heater_off_temp = now, chamber
        elif (now - self._heater_off_since >= timedelta(minutes=10)
              and chamber - self._heater_off_temp >= 10.0
              and chamber >= self.chamber_setpoint() + 10.0):
            await self._fault("heater_stuck", "The chamber keeps heating while the heater is off. The relay may be stuck. Switch the heater off at its supply.")

    def _round(self, value):
        return None if value is None else round(value, 1)

    def _sample_cook(self):
        if not self.current_cook or self.stage not in ACTIVE_STAGES or self.started_at is None:
            return
        now = dt_util.utcnow()
        if self._cook_sample_at and (now - self._cook_sample_at).total_seconds() < 120:
            return
        self._cook_sample_at = now
        row = [round((now - self.started_at).total_seconds() / 60, 1), self._round(self.chamber()), self._round(self.smoke())]
        row += [self._round(v) for v in self.meat_values()]
        samples = self.current_cook.setdefault("samples", [])
        samples.append(row)
        del samples[:-720]
        self._state_store.async_delay_save(self._snapshot, 30)

    def _cook_label(self, record, current):
        started = dt_util.parse_datetime(record.get("started", "")) if record.get("started") else None
        when = dt_util.as_local(started).strftime("%d %b %H:%M") if started else "Cook"
        label = f"{when} · {self._profile_label(record.get('recipe'))}"
        return label + (" (running)" if current else "")

    def cook_samples(self, cook=None):
        entries = []
        if self.current_cook:
            entries.append(("current", self.current_cook, True))
        for index in range(len(self.history) - 1, -1, -1):
            if self.history[index].get("samples"):
                entries.append((f"h{index}", self.history[index], False))
        options = [{"id": cid, "label": self._cook_label(rec, cur)} for cid, rec, cur in entries]
        chosen = cook if any(cid == cook for cid, _, _ in entries) else (entries[0][0] if entries else None)
        record = next((rec for cid, rec, _ in entries if cid == chosen), None) or {}
        return {"cooks": options, "selected": chosen, "series": record.get("series", []), "samples": record.get("samples", [])}

    # ----- profiles -----
    def profile_catalog(self):
        cold = self.entry.data.get("mode") == MODE_COLD
        catalog = {key: {"label": r["label"], "meat_type": r.get("meat_type"), "custom": False,
                         "values": {k: v for k, v in r.items() if k not in ("label", "meat_type")}}
                   for key, r in (COLD_RECIPES if cold else RECIPES).items()}
        for key, r in self.custom_profiles.items():
            if r.get("mode") == self.entry.data.get("mode"):
                catalog[key] = {"label": r["label"], "meat_type": None, "custom": True, "values": r["values"]}
        return catalog

    def _reading_text(self):
        parts = []
        if self.chamber() is not None:
            parts.append(f"Chamber {self._t(self.chamber())}.")
        if self.smoke() is not None:
            parts.append(f"Smoke {self._t(self.smoke())}.")
        return " ".join(parts) + " " if parts else ""

    def _profile_label(self, key=None):
        key = key or self.entry.data.get("recipe", "custom")
        item = self.profile_catalog().get(key)
        return item["label"] if item else "Custom"

    def resolve_profile(self, name):
        """Find a profile key from its key or label."""
        catalog = self.profile_catalog()
        text = str(name or "").strip().lower()
        for key, item in catalog.items():
            if text in (key.lower(), item["label"].lower()):
                return key
        raise HomeAssistantError(f"Unknown profile: {name}")

    async def async_apply_profile(self, name):
        key = self.resolve_profile(name)
        item = self.profile_catalog()[key]
        data = {**self.entry.data, "recipe": key}
        options = dict(self.entry.options)
        if key != "custom":
            options = {k: v for k, v in options.items() if not k.startswith("probe_target_")}
            options.update(item["values"])
            if item["meat_type"]:
                data["meat_type"] = item["meat_type"]
        self.hass.config_entries.async_update_entry(self.entry, data=data, options=options)
        self._refresh_data()
        self._publish()

    async def async_save_profile(self, name):
        name = str(name or "").strip()
        cold = self.entry.data.get("mode") == MODE_COLD
        if not name:
            raise HomeAssistantError("Enter a profile name first.")
        if name.lower() in {r["label"].lower() for r in (COLD_RECIPES if cold else RECIPES).values()}:
            raise HomeAssistantError("That name belongs to a built-in profile. Choose another name.")
        values = {k: self.data[k] for k in (COLD_PROFILE_KEYS if cold else HOT_PROFILE_KEYS)}
        values.update({k: v for k, v in self.entry.options.items() if k.startswith("probe_target_")})
        key = "custom:" + (re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "profile")
        self.custom_profiles[key] = {"label": name, "mode": self.entry.data.get("mode"), "values": values}
        self.profile_name = ""
        await self._save()
        self.hass.config_entries.async_update_entry(self.entry, data={**self.entry.data, "recipe": key})
        self._publish()

    async def async_delete_profile(self, name=None):
        key = self.resolve_profile(name) if name else self.entry.data.get("recipe", "custom")
        if key not in self.custom_profiles:
            raise HomeAssistantError("Select one of your own profiles to delete it.")
        del self.custom_profiles[key]
        await self._save()
        self.hass.config_entries.async_update_entry(self.entry, data={**self.entry.data, "recipe": "custom"})
        self._publish()

    def _refresh_data(self):
        cold = self.entry.data.get("mode") == MODE_COLD
        self.data = {**DEFAULTS, **(COLD_DEFAULTS if cold else {}), **self.entry.options}
        self._configure_notifier()

    async def async_set_targets(self, values):
        """Store numeric settings (always in Celsius for temperatures)."""
        options = {**self.entry.options, **values}
        self.hass.config_entries.async_update_entry(self.entry, options=options)
        self._refresh_data()
        self._publish()

    async def async_options_updated(self):
        """Apply changed settings without restarting the engine."""
        self._refresh_data()
        self._publish()
        await self.async_evaluate()

    def chamber_setpoint(self):
        return float(self.data["chamber_target"])

    def _minutes_from_now(self, key):
        minutes = int(self.data.get(key, 0))
        return dt_util.utcnow() + timedelta(minutes=minutes) if minutes > 0 else None

    async def _heater_off(self):
        heater = self.get_source(CONF_HEATER)
        if heater and self._is_on(heater):
            await self._turn_off(heater)

    async def _set_stage(self, stage, message, announce=True):
        if self.stage == stage:
            return
        previous_stage = self.stage
        self.stage = stage
        self.stage_started_at = dt_util.utcnow()
        self.stage_deadline = None
        if stage == "smoking":
            self.stage_deadline = self._minutes_from_now("cook_duration")
            if self.entry.data.get("mode") == MODE_COLD:
                self.stage_deadline = None
            self.smoke_deadline = self._minutes_from_now("smoke_duration")
        elif stage == "resting":
            self.stage_deadline = self._minutes_from_now("rest_duration")
        if stage not in HEATING_STAGES and self.control:
            await self._outputs_off()
        if stage == "complete":
            await self._end_smoke_timer()
            self._finish_cook("completed")
            self._clear_plan()
            self._fire("cook_finished")
        self._fire("stage_changed", previous_stage=previous_stage)
        await self._save()
        finished = stage == "complete" and self.data.get("notify_cook_events", True)
        if announce and (finished or self.data.get("notify_stage")):
            await self.async_notify(message, title=STAGE_TITLES.get(stage, "Stage change"), tag="cook" if stage == "complete" else "stage")
        self._publish()

    async def _outputs_off(self):
        for key in (CONF_HEATER, CONF_SMOKE_RELAY, CONF_FAN):
            entity_id = self.get_source(key)
            if entity_id and self._is_on(entity_id):
                await self._turn_off(entity_id)

    def smoke_control_source(self):
        """The sensor that decides when a cold smoker's smoke generator runs: "smoke" or "chamber"."""
        has_chamber = bool(self.get_source(CONF_CHAMBER_SENSOR))
        has_smoke = bool(self.get_source(CONF_SMOKE_SENSOR))
        if self.data.get("smoke_control_sensor", "auto") == "chamber" and has_chamber:
            return "chamber"
        return "smoke" if has_smoke else "chamber"  # "auto" and "smoke" prefer the smoke sensor

    async def _control_outputs(self):
        """Run the fan and smoke generator while automatic control is on."""
        if not self.control or self.stage not in HEATING_STAGES:
            return
        fan = self.get_source(CONF_FAN)
        if fan and not self._is_on(fan):
            await self._turn_on(fan)
        relay = self.get_source(CONF_SMOKE_RELAY)
        if not relay or self.stage != "smoking" or self.smoke_done:
            return
        running = self._is_on(relay)
        margin = 0 if running else 3  # Restart only once safely below the limit.
        if self.entry.data.get("mode") == MODE_COLD:
            # One sensor decides. The other still raises alarms but does not switch the generator.
            if self.smoke_control_source() == "smoke":
                value, limit = self.smoke(), float(self.data["smoke_max"])
            else:
                value, limit = self.chamber(), float(self.data["chamber_max"])
            setpoint = float(self.data.get("smoke_setpoint", 0))
            if value is None:
                allowed = False
            elif setpoint > 0:
                # Thermostat: on below the target minus the margin, off once it reaches the target.
                target = min(setpoint, limit)
                gap = float(self.data.get("smoke_hysteresis", 2.0))
                allowed = value < target if running else value < target - gap
            else:
                allowed = value < limit - margin
        else:
            chamber = self.chamber()
            allowed = chamber is not None and chamber < float(self.data["chamber_max"]) - margin
            if self.get_source(CONF_SMOKE_SENSOR):
                smoke = self.smoke()
                allowed = allowed and smoke is not None and smoke < float(self.data["smoke_max"]) - margin
        if allowed and not running:
            await self._turn_on(relay)
        elif running and not allowed:
            await self._turn_off(relay)

    async def async_set_control(self, enabled):
        async with self._lock:
            if self.control and not enabled:
                await self._outputs_off()
            if enabled:
                self._clear_fault()
            self.control = enabled
            await self._save()
            self._publish()
        await self.async_evaluate()

    async def _end_smoke_timer(self):
        relay = self.get_source(CONF_SMOKE_RELAY)
        if self.control and self.smoke_deadline and relay:
            await self._turn_off(relay)
        self.smoke_deadline = None

    async def async_start_cook(self):
        async with self._lock:
            if self.entry.data.get("mode") == MODE_COLD:
                source = self.smoke_control_source()
                if (self.smoke() if source == "smoke" else self.chamber()) is None:
                    raise HomeAssistantError(f"Cannot start: the {source} temperature sensor is unavailable or not updating.")
            elif self.chamber() is None:
                raise HomeAssistantError("Cannot start: chamber temperature sensor is unavailable or not updating.")
            cold = self.entry.data.get("mode") == MODE_COLD
            if cold and self.data.get("cold_smoke_heater_lockout", True):
                await self._heater_off()
            self._finish_cook("stopped")
            self.started_at = dt_util.utcnow()
            if self.charcoal_enabled and self.charcoal_added_at is None:
                # Treat the initial load as added when the cooking program starts.
                self.charcoal_added_at = self.started_at
                self._charcoal_warning_sent = False
                await self._save_charcoal_state()
            self.current_cook = {
                "started": self.started_at.isoformat(),
                "recipe": self.entry.data.get("recipe", "custom"),
                "notes": "",
                "series": ["Chamber", "Smoke"] + [f"Meat {i}" for i in range(1, len(self.entry.data.get(CONF_MEAT_SENSORS, [])) + 1)],
                "samples": [],
            }
            self.probe_alerts.clear()
            self._late_notified = False
            self._lid_until = None
            self._cook_sample_at = None
            self._clear_fault()
            self.stalled.clear()
            self._meat_history.clear()
            self._tripped = False
            self.smoke_deadline = None
            self.stage = "idle"
            # Cold smoking has no preheat: the smoke timer starts immediately.
            self.smoke_done = False
            await self._set_stage("smoking" if cold else "preheating", "", announce=False)
            if self.data.get("notify_cook_events", True):
                await self.async_notify(
                    f"{'Cold' if cold else 'Hot'} smoker, profile: {self._profile_label()}. "
                    f"{self._reading_text()}Automatic control is {'on' if self.control else 'off (monitoring only)'}.",
                    title="Cooking started", tag="cook",
                )
            self._fire("cook_started", profile=self._profile_label())

    async def async_reset_cook(self):
        await self.async_stop_cook(reset=True)

    async def async_stop_cook(self, reset=False):
        async with self._lock:
            had_cook = self.stage != "idle" or self.current_cook is not None
            minutes = round((dt_util.utcnow() - self.started_at).total_seconds() / 60) if self.started_at else 0
            self._finish_cook("reset" if reset else "completed" if self.stage == "resting" else "stopped")
            self.stage = "idle"
            self.started_at = None
            self.stage_deadline = None
            self.stalled.clear()
            self._clear_fault()
            await self._heater_off()
            if self.control:
                await self._outputs_off()
            await self._end_smoke_timer()
            if had_cook:
                self._clear_plan()
                self._fire("cook_reset" if reset else "cook_stopped", minutes=minutes)
            await self._save()
            if had_cook and self.data.get("notify_cook_events", True):
                await self.async_notify(
                    f"After {minutes} min. Heater, smoke generator and fan switched off."
                    if self.control else f"After {minutes} min.",
                    title=f"Cooking {'reset' if reset else 'stopped'}", tag="cook",
                )
            self._publish()

    @callback
    def async_add_listener(self, listener):
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    def _publish(self):
        for listener in list(self._listeners):
            listener()
