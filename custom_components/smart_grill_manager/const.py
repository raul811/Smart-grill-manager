"""Constants for Smart Grill Manager."""
from typing import Final

DOMAIN: Final = "smart_grill_manager"
PLATFORMS: Final = ["sensor", "switch", "select", "number", "binary_sensor", "button", "text", "datetime"]

CONF_NAME = "name"
CONF_MODE = "mode"
CONF_MEAT_TYPE = "meat_type"
CONF_RECIPE = "recipe"
CONF_CHAMBER_SENSOR = "chamber_sensor"
CONF_SMOKE_SENSOR = "smoke_sensor"
CONF_MEAT_SENSORS = "meat_sensors"
CONF_HEATER = "heater"
CONF_SMOKE_RELAY = "smoke_relay"
CONF_FAN = "fan"

MODE_HOT = "hot_smoke"
MODE_COLD = "cold_smoke"
MODE_CUSTOM = "custom"
MODES = [MODE_HOT, MODE_COLD, MODE_CUSTOM]
MEAT_TYPES = ["beef", "pork", "chicken", "turkey", "lamb", "fish", "custom"]

# These are editable starting points, not food-safety certification or a substitute
# for a validated recipe. Cold smoking is not a cooking/pasteurization process.
RECIPES = {
    "custom": {"meat_type": "custom", "label": "Custom", "meat_target": 74.0, "chamber_target": 110.0},
    "beef_brisket": {"meat_type": "beef", "label": "Beef brisket", "meat_target": 93.0, "chamber_target": 120.0, "planned_cook_minutes": 600},
    "beef_ribs": {"meat_type": "beef", "label": "Beef ribs", "meat_target": 90.0, "chamber_target": 120.0, "planned_cook_minutes": 360},
    "pork_shoulder": {"meat_type": "pork", "label": "Pork shoulder", "meat_target": 90.0, "chamber_target": 120.0, "planned_cook_minutes": 600},
    "pork_loin": {"meat_type": "pork", "label": "Pork loin", "meat_target": 63.0, "chamber_target": 120.0, "planned_cook_minutes": 180},
    "whole_chicken": {"meat_type": "chicken", "label": "Whole chicken", "meat_target": 74.0, "chamber_target": 175.0, "planned_cook_minutes": 150},
    "chicken_thighs": {"meat_type": "chicken", "label": "Chicken thighs", "meat_target": 74.0, "chamber_target": 175.0, "planned_cook_minutes": 90},
    "fish_fillet": {"meat_type": "fish", "label": "Fish fillet", "meat_target": 63.0, "chamber_target": 105.0, "planned_cook_minutes": 60},
    "whole_trout": {"meat_type": "fish", "label": "Whole trout", "meat_target": 63.0, "chamber_target": 105.0, "planned_cook_minutes": 60},
    "beef_roast": {"meat_type": "beef", "label": "Beef roast", "meat_target": 63.0, "chamber_target": 120.0, "planned_cook_minutes": 180},
    "pork_ribs": {"meat_type": "pork", "label": "Pork ribs", "meat_target": 90.0, "chamber_target": 120.0, "planned_cook_minutes": 300},
    "sausages": {"meat_type": "pork", "label": "Pork sausages", "meat_target": 71.0, "chamber_target": 110.0, "planned_cook_minutes": 90},
    "turkey_whole": {"meat_type": "turkey", "label": "Whole turkey", "meat_target": 74.0, "chamber_target": 160.0, "planned_cook_minutes": 240},
    "turkey_breast": {"meat_type": "turkey", "label": "Turkey breast", "meat_target": 74.0, "chamber_target": 140.0, "planned_cook_minutes": 150},
    "lamb_shoulder": {"meat_type": "lamb", "label": "Lamb shoulder", "meat_target": 90.0, "chamber_target": 120.0, "planned_cook_minutes": 420},
    "lamb_leg": {"meat_type": "lamb", "label": "Lamb leg", "meat_target": 63.0, "chamber_target": 120.0, "planned_cook_minutes": 210},
    "salmon_hot": {"meat_type": "fish", "label": "Hot-smoked salmon", "meat_target": 63.0, "chamber_target": 105.0, "planned_cook_minutes": 60},
}

COLD_RECIPES = {
    "custom": {"label": "Custom"},
    "cheese": {"label": "Cheese", "smoke_duration": 120, "chamber_max": 25.0, "smoke_max": 30.0},
    "nuts": {"label": "Nuts", "smoke_duration": 180, "chamber_max": 30.0, "smoke_max": 30.0},
    "salt_spices": {"label": "Salt and spices", "smoke_duration": 240, "chamber_max": 30.0, "smoke_max": 30.0},
    "cured_bacon": {"label": "Cured bacon", "smoke_duration": 360, "chamber_max": 25.0, "smoke_max": 30.0},
    "cured_salmon": {"label": "Cured salmon", "smoke_duration": 360, "chamber_max": 25.0, "smoke_max": 30.0},
}
DEFAULTS = {
    "chamber_target": 110.0, "smoke_target": 35.0, "meat_target": 74.0,
    "chamber_min": 0.0, "chamber_max": 140.0, "smoke_min": 0.0, "smoke_max": 60.0,
    "cook_duration": 0, "smoke_duration": 0, "smoke_control_sensor": "auto", "smoke_setpoint": 0.0, "smoke_hysteresis": 2.0, "rest_duration": 0,
    "notifications": True, "notify_service": "", "notify_snooze_minutes": 15,
    "notify_cook_events": True, "notify_companion": [],
    "notify_temperature": True, "notify_stage": True, "notify_relay": True,
    "notify_sensor": True, "heater_hysteresis": 3.0,
    "heater_control": False, "cold_smoke_heater_lockout": True,
    "charcoal_reminder_enabled": False, "charcoal_burn_minutes": 240,
    "charcoal_warning_minutes": 30,
    "pull_margin": 5.0, "notify_probe": True, "notify_buttons": True,
    "heater_watchdog_minutes": 20, "lid_drop_degrees": 8.0, "lid_pause_minutes": 5,
    "preheat_minutes": 30, "late_margin_minutes": 15, "planned_cook_minutes": 0,
    "notify_services": [], "stale_minutes": 5, "stall_alert": True, "stall_minutes": 45, "stall_rise": 1.0,
}

# Safer limits for a cold smoker until its settings are saved.
COLD_DEFAULTS = {"chamber_max": 40.0, "smoke_max": 30.0}
