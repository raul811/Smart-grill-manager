# Changelog

All notable changes to Smart Grill Manager are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [2.2.0] - 2026-12-19

### Added
- **Minimal card.** A second card type, **Smart Grill Manager (minimal)**, with the gauges, status chips and Start, Stop and Reset buttons. A **Layout** setting (full or minimal) switches either card between the two.
- **Notifications section** on the full card: notification status, snooze end time, number of destinations, and the buttons Snooze, Resume, Send test and Turn notifications off / on. It can be hidden like the other sections.

### Changed
- The notification buttons moved from the Controls section to the new Notifications section.

### Added (project)
- MIT license, so others may use and modify the project.
- "Open in the Marketplace" badge (Home Assistant 2026.11 or newer) and an "Open in HACS" badge for older versions, with install steps for both.

## [2.1.1] - 2026-12-19

### Removed
- The **Telegram bots** and **Telegram chat IDs** settings, and the Telegram-specific sending and buttons. Select your Telegram notify service or notify entity in **Notification services** instead. Only Companion phones get tags, groups and buttons. If you saved Telegram bot or chat ID settings before, they no longer send; add the Telegram notifier to **Notification services**.

## [2.1.0] - 2026-12-19

### Added
- **Notifications switch** on every smoker (and a card button) to turn all notifications on or off. The state survives restarts.
- **Snooze.** A Snooze button on notifications, a **Snooze notifications** button and service, and a setting for the snooze length. Over-temperature, frozen-sensor and heater alerts still arrive during a snooze.
- **Send test notification** button, card button and service.
- Services `set_notifications`, `snooze_notifications` and `send_test_notification`.
- Card: notifications on/off, Snooze and Send test buttons, and chips for "Notifications off" and "Snoozed".

### Changed
- Notifications now follow the reusable notifier style: a short title on every message, tags so a new message replaces the old one, a group per smoker, and buttons that run registered actions. The buttons are **Stop cooking**, **Reset cooking** and **Snooze**.
- The notification settings are now **Notification services** (one list of notify services and entities, phones first), **Telegram bots**, **Telegram chat IDs** and **Snooze length**. Settings saved by older versions keep working.
- The "Send notifications" setting is replaced by the Notifications switch.
- Alerts are sent one destination at a time, and a failing destination no longer affects the others.

### Removed
- The "Other notify service" field. Select the service in **Notification services** instead.

## [2.0.0] - 2026-12-19

### Added
- **Actionable notifications.** While a cook is running, alerts on Companion app phones carry action buttons, and Telegram alerts carry the same inline buttons. Tapping a button runs the action. Telegram buttons only work for allowed chats.
- **Your own profiles.** Save the current targets as a named profile (profile name box, **Save profile** and **Delete profile** buttons, or the `save_profile` and `delete_profile` services). Saved profiles appear in the **Cooking profile** list and survive restarts.
- **Target for each meat probe.** New `Meat probe N target` numbers. A cook moves to resting when every probe reaches its own target. New alerts when a probe is close to its target (**Pull-soon margin**) and when it reaches it.
- **Plan by serving time.** New **Serve at** date-time and **Suggested start time** sensor. A message arrives when it is time to start, and another if the cook is running late. New **Planned cook time** setting, filled in by the hot profiles. With no plan set, the median of your past cooks with the same profile is used.
- **Temperature graph.** The chamber, smoke and meat temperatures of every cook are recorded every 2 minutes (the latest 10 cooks keep their graph). The card has a new **Graph** section with a cook picker.
- **Runaway protection.** The **Heater watchdog** switches the heater off, latches the fault and alerts if the heater runs for 20 minutes (adjustable) without warming the chamber by 2°C, or if the chamber keeps heating for 10 minutes with the heater off. The **Safety trip** sensor shows the fault. Start, Stop or turning Automatic control on clears it.
- **Lid-open detection.** A chamber drop of 8°C within 2 minutes (adjustable) marks the lid as open for 5 minutes. A new **Lid open** binary sensor shows it, and low-temperature alarms, stall alerts and time estimates pause meanwhile.
- **Services** for automations: `start_cooking` (with an optional profile), `stop_cooking`, `reset_cooking`, `set_control`, `set_profile`, `save_profile`, `delete_profile`, `set_target`, `add_cook_note` and `set_serve_time`.
- **Events** for automations: `cook_started`, `cook_stopped`, `cook_reset`, `cook_finished`, `stage_changed`, `alarm`, `probe_pull_soon`, `probe_target_reached`, `stall`, `lid_open`, `heater_fault`, `time_to_start` and `running_late`, each prefixed with `smart_grill_manager_`.
- **Fahrenheit support.** Sensors that report °F are converted, temperature settings show in your unit system, and messages use your unit.
- **Languages.** Setup and settings screens, and the dashboard card labels, in Spanish, French, German, Italian and Portuguese. Notifications and entity names stay in English.
- **Repository checks.** GitHub Actions run hassfest, HACS validation, the engine simulation and the card test.

### Changed
- Changing a setting, profile or target no longer restarts the integration. Cook history for estimates and stall detection is kept. Only turning the charcoal reminder on or off reloads it.
- Errors from buttons and services (for example "Cannot start: chamber sensor unavailable") now reach the dashboard and the Home Assistant UI as readable messages.
- The profile select lists built-in and saved profiles.
- Minimum Home Assistant version is 2024.7.0 (needed for the dashboard card). The icon needs 2026.3.

### Removed
- Nothing.

## [1.9.0]

### Added
- Option to disable the moving smoke on the card.
- Start, Stop, Reset, Charcoal added and the control button ask a specific question (profile, temperatures, what will be switched) and confirm the result or show the error.

## [1.8.0]

### Added
- Setup asks for different sensors by smoker type: a hot smoker uses the chamber sensor and meat probes; a cold smoker uses the chamber sensor and a smoke sensor with a maximum smoke temperature.
- Notification setup with separate lists for Companion app devices, Telegram bots installed in Home Assistant, optional Telegram chat IDs and any other notifier.
- Smoke gauge on the card for cold smokers.

### Removed
- The smoking-then-cooking temperature phases introduced in 1.7.0.

## [1.7.0]

### Added
- Card sections (Gauges, Sensors, Profile and temperatures, Controls) that open and close and can start hidden.
- Choice of any notifier installed in Home Assistant.

## [1.6.0]

### Added
- Dashboard card with a smoker drawing, gauges, status chips, sensor list and control buttons.
- Separate notification setting for Start, Stop, Reset and finish messages.

### Changed
- **Reset** ends the cook and saves it as "reset" in the history.

## [1.5.0]

### Added
- Minimal setup: a chamber sensor and meat probes; switches are optional.
- Companion app and Telegram notifications.
- Integration icon.

### Removed
- The air damper and its entities.

## [1.4.0]

### Added
- **Automatic control** switch: off is monitoring only, on lets the integration run the heater, smoke generator and fan during a cook. Safety shut-offs work in both modes.
- More hot profiles and new cold-smoke profiles.

## [1.3.0]

### Added
- Built-in dashboard card, selectable from the card picker.
- Descriptions for every setup and settings field.

### Changed
- Cold smokers no longer get cooking-only entities and settings. Cold smokers start at the safer chamber limit of 40°C.

## [1.2.0]

### Added
- Resume after restart: stage and timers are saved.
- Frozen-sensor protection.
- Meat stall alert.
- Smoke duration timer.
- Cook history and cook notes.

### Fixed
- The thermostat no longer heats while no cook is running.
- Charcoal sensors failed on a missing import.

## [1.1.5]

- Starting point of this changelog.
