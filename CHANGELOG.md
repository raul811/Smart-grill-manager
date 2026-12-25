# Changelog

All notable changes to Smart Grill Manager are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [2.5.0] - 2026-12-19

First public release.

### Smokers and sensors
- One device per physical smoker, either **hot** or **cold**.
- Hot smoker: a chamber sensor and one or more meat probes.
- Cold smoker: a chamber sensor, a smoke sensor, or both. A smoke sensor plus a smoke generator switch is enough.
- Heater, smoke generator and fan switches are optional. With none, the integration monitors only.
- Sensors that report °F are converted, and messages use your unit system.

### Control
- **Automatic control** switch: off is monitoring only, on lets the integration run the heater, smoke generator and fan during a cook. Safety shut-offs work in both modes.
- Hot smoker thermostat with hysteresis, smoke duration timer and fan control.
- Cold smoker smoke generator follows one sensor: the smoke sensor by default (**Smoke control sensor** setting), with a limit mode and an optional **Smoke target temperature** thermostat.
- Cooking stages (preheating, smoking, resting, complete) that resume after a Home Assistant restart. Changing a setting no longer restarts the integration.

### Safety
- Frozen-sensor protection for the chamber and smoke sensors.
- Over-temperature trips for the heater and smoke generator.
- Heater watchdog: latches the heater off if it runs without warming the chamber, or if the chamber heats with the heater off.
- Lid-open detection pauses low-temperature alarms, stall alerts and estimates.

### Cooking
- Built-in profiles for 16 hot cuts and 5 cold products, and your own saved profiles.
- A target for each meat probe, with "pull soon" and "target reached" alerts.
- Time remaining and completion estimates, and meat stall detection.
- **Plan by serving time:** a suggested start time, a start reminder and a "running late" warning.
- Cook history with notes, peak temperatures and a temperature graph for each cook.

### Notifications
- Choose any notify service or notify entity (Companion app, Telegram, e-mail and more) under **Notification services**.
- Every message has a title, a tag so a new message replaces the old one, and a group per smoker.
- Phone alerts carry **Stop cooking**, **Reset cooking** and **Snooze** buttons. Over-temperature, frozen-sensor and heater alerts still arrive during a snooze.
- **Notifications** switch, **Snooze notifications** and **Send test notification** buttons.
- Separate settings for cook events, stage changes, temperature alarms, sensor alarms, switch changes and meat probe alerts.

### Dashboard cards
- **Smart Grill Manager:** a full card with a smoker drawing, gauges, status chips, sensors, profile and temperature controls, a graph, controls and notifications.
- **Smart Grill Manager (minimal):** gauges, status and Start, Stop and Reset buttons.
- Sections can start closed (**Start collapsed**) or be removed completely (**Hide sections**). Animation can be turned off.
- Every button asks a specific question first and reports the result or the error.

### Automation, languages and repository
- Services: `start_cooking`, `stop_cooking`, `reset_cooking`, `set_control`, `set_profile`, `save_profile`, `delete_profile`, `set_target`, `add_cook_note`, `set_serve_time`, `set_notifications`, `snooze_notifications` and `send_test_notification`.
- Events: `cook_started`, `cook_stopped`, `cook_reset`, `cook_finished`, `stage_changed`, `alarm`, `probe_pull_soon`, `probe_target_reached`, `stall`, `lid_open`, `heater_fault`, `time_to_start` and `running_late`, each prefixed with `smart_grill_manager_`.
- Setup and settings screens and the card labels in Spanish, French, German, Italian and Portuguese. Notification text and entity names are in English.
- Integration icon, MIT license, GitHub Actions (hassfest, HACS validation and the engine and card tests), and an install badge for the Marketplace and for HACS.

### Notes
- This is the first release. The engine and card are covered by automated simulations and have had limited testing on real hardware. Test with the heater load disconnected first.
- This is not a certified safety controller. Keep independent hardware over-temperature protection.
- Versions 1.1.5 to 2.4.0 were development builds and were never released publicly. Their changes are included above.
