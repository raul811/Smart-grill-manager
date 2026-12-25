# Smart Grill Manager for Home Assistant

[![Validate](https://github.com/raul811/Smart-grill-manager/actions/workflows/validate.yml/badge.svg)](https://github.com/raul811/Smart-grill-manager/actions/workflows/validate.yml)
[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz)

<p align="center">
  <a href="https://my.home-assistant.io/redirect/marketplace_repository/?owner=raul811&repository=Smart-grill-manager&category=integration"><img src="https://my.home-assistant.io/badges/marketplace_repository.svg" alt="Open your Home Assistant instance and open this repository in the Marketplace."></a>
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=raul811&repository=Smart-grill-manager&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open your Home Assistant instance and open this repository in HACS."></a>
</p>

<p align="center"><sub>Install directly in Home Assistant: the first badge opens this repository in your Marketplace (Home Assistant 2026.11 or newer); the second works on older versions through HACS.</sub></p>

<p align="center">
  <img src="custom_components/smart_grill_manager/brand/icon@2x.png" alt="Smart Grill Manager icon" width="160">
</p>

Smart Grill Manager monitors and, if you want, controls a **hot smoker** or a **cold smoker** using sensors and switches you already have in Home Assistant (ESPHome, MQTT, Zigbee, Z-Wave or anything else). It tracks the cook, warns you about problems, estimates when the food will be ready, plans when to start, keeps a history with temperature graphs, and comes with its own dashboard card.

> **Safety notice.** This project is not a certified safety controller. Never rely on Home Assistant software as the only protection for a heater, smoker or any high-temperature equipment. Use independent hardware over-temperature cut-outs, correctly rated contactors, fuses and local fail-safe logic. Cold smoking does not cook or pasteurize food. Profile values are starting points, not food-safety advice: follow validated guidance for the food you prepare, and cure bacon and fish properly before cold smoking.

> **Status.** The engine and the dashboard card are covered by automated simulations (see [Development](#development)). The integration has **not** been validated against every Home Assistant release or hardware setup. Test first with the heater load disconnected and check relay polarity and fail-safe behaviour locally.

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Setup](#setup)
- [Monitoring only or automatic control](#monitoring-only-or-automatic-control)
- [Dashboard card](#dashboard-card)
- [Profiles](#profiles)
- [Notifications](#notifications)
- [Planning by serving time](#planning-by-serving-time)
- [Safety features](#safety-features)
- [Entities](#entities)
- [Settings reference](#settings-reference)
- [Services](#services)
- [Events](#events)
- [Automation examples](#automation-examples)
- [Troubleshooting](#troubleshooting)
- [Development](#development)
- [Translations](#translations)
- [Changelog](#changelog)
- [License](#license)

## Features

- One device per physical smoker, either **hot** (chamber sensor and meat probes) or **cold** (a chamber sensor, a smoke sensor, or both).
- **Monitoring only** or **automatic control**, switched with one entity. Safety shut-offs work in both modes.
- Hot-smoker thermostat with hysteresis, smoke generator timer and fan control. Cold-smoker limits for chamber and smoke temperature.
- **Cooking stages** (preheating, smoking, resting, complete) that resume after a Home Assistant restart.
- **Built-in profiles** for 16 hot cuts and 5 cold products, plus **your own saved profiles**.
- A **target for each meat probe**, with "pull soon" and "target reached" alerts.
- Time remaining and completion estimates from the meat temperature trend, **stall detection** and **lid-open detection**.
- **Plan by serving time**: a suggested start time, a start reminder and a "running late" warning.
- **Runaway protection**: frozen-sensor protection and a heater watchdog.
- **Cook history** with notes, peak temperatures and a temperature graph for each cook.
- **Notifications** to Companion app phones, Telegram and any other notifier, with titles, tags, groups, Stop, Reset and Snooze buttons, and an on/off switch.
- Two **dashboard cards**: a full card (smoker drawing, gauges, sensors, profile controls, graph, controls and notifications) and a minimal card (gauges, status and Start, Stop, Reset).
- Services and events for your own automations. Fahrenheit and five extra languages.

## Requirements

- Home Assistant **2024.7.0 or newer**. The one-click Marketplace link needs 2026.11 or newer (older versions use HACS), and the integration icon needs 2026.3 or newer.
- Temperature `sensor` entities. Optional `switch` entities for a heater, smoke generator and fan.
- No specific hardware. The integration does not depend on an ESPHome board, MQTT broker or relay brand.

## Installation

### Marketplace (Home Assistant 2026.11 or newer)

1. Select the **Marketplace** badge at the top of this page. It opens this repository in the Marketplace of your own Home Assistant. If the Marketplace does not know it yet, it offers to add it as a custom repository first.
2. Select **Install** and review the version shown.
3. Restart Home Assistant.
4. Open **Settings → Devices & services → Add integration** and search for **Smart Grill Manager**.

You can also open **Settings → Marketplace** yourself. If the repository is not listed, add `https://github.com/raul811/Smart-grill-manager` as a custom repository of type **Integration**. Everything you install from the Marketplace is at your own risk, as the Marketplace warns.

### HACS (Home Assistant before 2026.11)

1. Select the **HACS** badge at the top of this page, or in HACS open the three-dot menu and choose **Custom repositories**.
2. Add `https://github.com/raul811/Smart-grill-manager` with the category **Integration**.
3. Install **Smart Grill Manager** and restart Home Assistant.
4. Open **Settings → Devices & services → Add integration** and search for **Smart Grill Manager**.

### Manual

1. Copy the `custom_components/smart_grill_manager` folder into `/config/custom_components/`.
2. Restart Home Assistant, then add the integration as above.

After an update, restart Home Assistant and refresh the browser or phone app so the dashboard card reloads.

## Setup

Add one integration entry for each physical smoker.

1. Enter a **name** and choose **Hot smoker** or **Cold smoker**. The type cannot be changed later.
2. Choose the sensors.
   - **Hot smoker:** the chamber temperature sensor (required) and one or more meat probes (optional).
   - **Cold smoker:** a chamber temperature sensor, a smoke temperature sensor, or both. Choose at least one.
3. Choose the optional switches: heater (hot only), smoke generator and fan. Leave them empty for monitoring only.
4. Open the entry and choose **Configure** to set targets, limits and notifications. Every field has a description.

Sensors that report °F are converted automatically. Settings forms use °C.

## Monitoring only or automatic control

Each smoker has an **Automatic control** switch.

| | Off (monitoring only) | On (automatic control) |
|---|---|---|
| Alerts, estimates, history, graphs | Yes | Yes |
| Heater thermostat (hot) | Never switched | Holds the chamber target while preheating and smoking |
| Smoke generator | Never switched on | Runs while smoking, off at the smoke time or the control sensor's limit, back on 3°C below the limit |
| Fan | Never switched on | Runs while preheating and smoking |
| Safety shut-offs | Yes | Yes |
| The smoker's own switches in Home Assistant | Refuse to turn on | Work |

Switching control off switches the heater, smoke generator and fan off immediately. Control only acts while a cook is running.

### Cold smoker sensors and the smoke generator

A cold smoker needs **at least one** sensor: a chamber sensor, a smoke sensor, or both. A smoke sensor plus a smoke generator switch is enough.

One sensor decides when the smoke generator runs. Choose it with **Smoke control sensor** in **Configure** (shown only when you have both sensors):

| Setting | The generator follows |
|---|---|
| Automatic (default) | The smoke sensor if you have one, otherwise the chamber sensor |
| Smoke sensor | The smoke sensor |
| Chamber sensor | The chamber sensor |

With a single sensor, that sensor controls it.

**Limit mode (default).** The generator runs while the controlling sensor is below its limit (**Maximum smoke temperature** or **Maximum chamber temperature**) and starts again 3°C below it.

**Thermostat mode (optional).** If a smoke generator switch is set up, **Smoke target temperature** appears in **Configure** (and as a number on the card). Set it above 0 and the generator works as a thermostat on the controlling sensor: it switches on when the temperature is more than **Smoke thermostat margin** (default 2°C) below the target, and off when it reaches the target. A target above the limit is held to the limit. 0 keeps the limit mode. Profiles you save include the target; the built-in profiles leave it as you set it.

In both modes, an unavailable or frozen controlling sensor keeps the generator off and raises an alarm, and Start is refused. The other sensor still raises alarms but does not switch the generator, except that a smoke reading above **Maximum smoke temperature** always switches it off. The card shows which sensor the generator follows. Hot smokers are unchanged.

## Dashboard card

Two cards are included. Edit a dashboard, choose **Add card**, search for **Smart Grill Manager** and pick one:

- **Smart Grill Manager** is the full card with every section.
- **Smart Grill Manager (minimal)** is compact: the gauges, status chips and the Start, Stop and Reset buttons.

Pick your smoker in the card settings. You can switch a card between the two with its **Layout** setting. In YAML:

```yaml
type: custom:smart-grill-card          # or custom:smart-grill-mini-card
device_id: <your smoker's device id>
title: Garden Smoker                   # optional
layout: full                           # full or minimal
disable_animation: false               # true stops the moving smoke
collapsed_sections: [sensors]          # sections that start closed (full layout)
hidden_sections: [graph, notifications] # sections that do not appear at all (full layout)
```

The full card has six sections. Tap a section title to open or close it; the card remembers your choice. In the card settings, **Start collapsed** chooses which sections start closed, and **Hide sections** removes the sections you never want from the card completely (hiding Gauges also hides the status chips): **Gauges**, **Sensors**, **Profile and temperatures**, **Graph**, **Controls** and **Notifications**.

- **Gauges.** The chamber gauge sits on the smoker's door; each meat probe and the smoke sensor have their own. A tick marks the target. Status chips show control mode, heater, smoke, fan, lid open, stall, safety trips, and when notifications are off or snoozed.
- **Sensors.** Every sensor of the smoker. Tap a row for its details.
- **Profile and temperatures.** Change the profile, chamber target, meat targets (one per probe), smoke duration and planned cook time, set the serve time, and save or delete your own profiles.
- **Graph.** Chamber, smoke and meat temperatures of the running cook or one of the last 10. Updates once a minute.
- **Controls.** Start, Stop, Reset, Charcoal added and the control mode button.
- **Notifications.** Whether notifications are on, when a snooze ends, how many destinations are set, and the buttons **Snooze**, **Resume** (ends a snooze), **Send test** and **Turn notifications off / on**.

Each button asks a specific question first (profile, temperatures, what will be switched) and confirms the result or shows the error. The minimal card has no sections to open: it keeps the chamber, probe and smoke gauges, the status chips and three buttons.

## Profiles

A profile fills in editable starting values. Choose one from **Cooking profile**.

- **Hot smoker** (built in): beef brisket, beef ribs, beef roast, pork shoulder, pork loin, pork ribs, sausages, whole chicken, chicken thighs, whole turkey, turkey breast, lamb shoulder, lamb leg, fish fillet, whole trout, hot-smoked salmon, and **Custom**. They set the chamber target, meat target and planned cook time.
- **Cold smoker** (built in): cheese, nuts, salt and spices, cured bacon, cured salmon, and **Custom**. They set the smoke time and temperature limits.
- **Your profiles.** Adjust the targets, type a name in **Profile name** and press **Save profile** (or use the `save_profile` service). Hot profiles save chamber target, meat target, per-probe targets, smoke, cook and rest durations and planned cook time. Cold profiles save the limits and smoke time. **Delete profile** removes the selected profile of your own.
- Choosing a built-in profile clears per-probe overrides. **Custom** keeps your current values.

## Notifications

Each smoker has a **Notifications** switch, also in the **Notifications** section of the card. Turn it off and nothing is sent, including safety alerts; turn it on again to resume. The state is remembered after a restart. On the card it is the **Turn notifications off / on** button, and a chip shows when notifications are off or snoozed.

Choose where alerts go in **Configure**:

| Field | What it does |
|---|---|
| Notification services | Any notify service or notify entity: phones (Companion app, listed first), Telegram, e-mail, speakers and more. You can type a service name that is not listed yet |
| Buttons on notifications | Stop, Reset and Snooze buttons while a cook runs |
| Snooze length | How long the Snooze button holds notifications (default 15 minutes) |
| Start, stop, reset and finish messages | Cook events |
| Stage change messages | Preheating done, resting started |
| Temperature alarms | Chamber too hot or cold, smoke too hot, frozen chamber sensor, heater faults |
| Sensor alarms, Switch change messages | Availability and relay changes |
| Meat probe alerts | A probe is close to its target, and has reached it |

**Style.** Every message has a short title, such as "Garden Smoker: Chamber too hot".

- **Tags replace old messages.** A new message with the same tag replaces the old one on the phone, so you see one current notification for the cook, one for the stage, one for each probe and one for each alarm. The result of a cook replaces its "started" message.
- **Groups.** Phone notifications from one smoker stack together.
- **Buttons.** While a cook runs, messages carry **Stop cooking**, **Reset cooking** and **Snooze 15 min**. Charcoal reminders carry **Charcoal added**. Only Companion phones get buttons; other destinations (Telegram included) receive the message and its title.
- **Snooze.** The Snooze button (or the **Snooze notifications** button and service) holds messages for the snooze length. Over-temperature, frozen-sensor and heater alerts still arrive during a snooze. The switch's attributes show `snoozed` and `snoozed_until`.
- **Test.** **Send test notification** (button, card or service) sends to every destination and ignores both Snooze and the switch.
- Companion phones get high-priority, time-sensitive delivery. Notification text and entity names are in English. Settings saved by older versions keep working.

## Planning by serving time

Set **Serve at** (on the card, the device page or with `set_serve_time`).

- **Suggested start time** = serve time minus preheat time, planned cook time and rest time. If no planned cook time is set, the median total of your past cooks with the same profile is used. Cold smokers use the smoke duration.
- When the time comes you get **Time to start**. During the cook you get **Running late** if the expected finish is later than the serve time plus the late margin.
- The plan clears when the cook ends.

## Safety features

- **Frozen-sensor protection.** A chamber sensor that stops reporting for 5 minutes (adjustable) counts as missing: the heater is switched off, Start is refused and an alarm is sent.
- **Over-temperature trip.** The heater and smoke generator are switched off above the chamber and smoke limits.
- **Heater watchdog.** If the heater is on for 20 minutes (adjustable) without raising the chamber by 2°C, the heater is switched off and latched. If the chamber rises 10°C over 10 minutes with the heater off, you are warned that the relay may be stuck. The **Safety trip** sensor shows the fault; Start, Stop or turning control on clears it.
- **Lid-open detection.** A drop of 8°C within 2 minutes pauses low-temperature alarms, stall alerts and estimates for 5 minutes.
- **Cold smoker.** A heater lockout and a default chamber limit of 40°C.
- **Resume after restart.** Stage, timers, profiles and history are saved.

These features reduce risk but are software. Keep independent hardware protection.

## Entities

Names depend on your device name. Entities are created according to smoker type and hardware.

| Kind | Entities |
|---|---|
| Sensors | Chamber, smoke and meat probe temperatures, **Cooking stage**, **Estimated time remaining**, **Estimated completion**, **Smoke time remaining**, **Suggested start time**, **Cook history**, charcoal time and refill time (when enabled) |
| Binary sensors | **Safety trip**, **Probe problem**, **Meat stall**, **Lid open** (hot) |
| Switches | **Automatic control**, **Notifications**, and proxies for the heater, smoke generator and fan |
| Numbers | Hot: chamber target, meat target, **Meat probe N target**, smoke duration, planned cook time. Cold: maximum chamber temperature and maximum smoke temperature (for the sensors you have), smoke duration, and **Smoke target temperature** (with a smoke generator switch) |
| Selects | **Cooking profile**, meat type (hot) |
| Buttons | Start, Stop, Reset, **Save profile**, **Delete profile**, **Snooze notifications**, **Send test notification**, Charcoal added (when enabled) |
| Text | **Cook notes**, **Profile name** |
| Date and time | **Serve at** |

## Settings reference

Open **Configure**. Temperatures are in °C and durations in minutes.

| Setting | Default | Notes |
|---|---|---|
| Chamber target | 110 | Hot. Heater setpoint with automatic control |
| Meat core target | 74 | Hot. Used by every probe without its own target |
| Minimum / maximum chamber temperature | 0 / 140 (hot), 0 / 40 (cold) | Alarm and safety limits |
| Smoke target temperature / margin | 0 (off) / 2 | Cold smoker thermostat for the smoke generator |
| Maximum smoke temperature | 60 (hot), 30 (cold) | Needs a smoke sensor |
| Cooking, smoke, rest duration | 0 | 0 disables. Smoke duration switches the smoke generator off |
| Planned cook time | 0 | Planning only |
| Preheat time | 30 | Planning only |
| Late warning margin | 15 | Warn this long after the serve time |
| Pull-soon margin | 5 | 0 disables |
| Heater hysteresis | 3 | Thermostat |
| Heater watchdog | 20 | 0 disables |
| Lid-open drop / pause | 8 / 5 | Drop 0 disables |
| Frozen sensor timeout | 5 | 0 disables. Raise it for sensors that only report changes |
| Meat stall alert, window, range | on, 45, 1.0 | Probe at 55°C or above, flat for the window |
| Charcoal reminder | off | Burn time 240, warning 30 |

## Services

All services take a Smart Grill Manager device as the target.

| Service | Fields |
|---|---|
| `smart_grill_manager.start_cooking` | `profile` (optional) |
| `smart_grill_manager.stop_cooking` | none |
| `smart_grill_manager.reset_cooking` | none |
| `smart_grill_manager.set_control` | `enabled` |
| `smart_grill_manager.set_profile` | `profile` (name or key) |
| `smart_grill_manager.save_profile` | `name` |
| `smart_grill_manager.delete_profile` | `profile` (optional, default the selected one) |
| `smart_grill_manager.set_target` | `chamber_target`, `meat_target`, `probe` and `probe_target`, `smoke_duration`, `planned_cook_minutes` (temperatures in °C) |
| `smart_grill_manager.add_cook_note` | `note` |
| `smart_grill_manager.set_serve_time` | `serve_at` (leave empty to clear) |
| `smart_grill_manager.set_notifications` | `enabled` |
| `smart_grill_manager.snooze_notifications` | `minutes` (optional, 0 ends a snooze) |
| `smart_grill_manager.send_test_notification` | none |

## Events

Each event name starts with `smart_grill_manager_`. All carry `entry_id`, `device_id`, `name` and `stage`.

| Event | Extra data |
|---|---|
| `cook_started` | `profile` |
| `cook_stopped`, `cook_reset` | `minutes` |
| `cook_finished` | |
| `stage_changed` | `previous_stage` |
| `alarm` | `alarm` (`chamber_high`, `chamber_low`, `chamber_stale`, `smoke_high`, `heater_no_rise`, `heater_stuck`), `message` |
| `probe_pull_soon`, `probe_target_reached` | `probe`, `temperature`, `target` |
| `stall` | `probe`, `temperature` |
| `lid_open` | `temperature` |
| `heater_fault` | `fault` |
| `time_to_start` | `serve_at` |
| `running_late` | `minutes_late` |

## Automation examples

Start a brisket at 06:00 with automatic control:

```yaml
automation:
  - alias: Start brisket
    triggers:
      - trigger: time
        at: "06:00:00"
    actions:
      - action: smart_grill_manager.set_control
        target: { device_id: YOUR_DEVICE_ID }
        data: { enabled: true }
      - action: smart_grill_manager.start_cooking
        target: { device_id: YOUR_DEVICE_ID }
        data: { profile: Beef brisket }
```

Flash a light when a probe is nearly done:

```yaml
automation:
  - alias: Probe nearly done
    triggers:
      - trigger: event
        event_type: smart_grill_manager_probe_pull_soon
    actions:
      - action: light.turn_on
        target: { entity_id: light.kitchen }
        data: { flash: long }
```

## Troubleshooting

- **The card is not in the card list.** Restart Home Assistant and refresh the browser or app. In the phone app, clear the cache under Settings, Companion app, Debugging.
- **Estimated time remaining is unknown.** It needs a running cook (Preheating or Smoking) and about 5 minutes of rising probe temperature from every probe. It pauses while the lid is open.
- **Smoke time remaining is unknown.** Set a smoke duration above 0. On a hot smoker it counts from the start of smoking.
- **The heater did not switch on.** Check that Automatic control is on, a cook is running, the chamber sensor is updating and **Safety trip** is off.
- **Frozen-sensor alarms with a steady sensor.** Raise **Frozen sensor timeout** if your sensor only reports when the value changes.
- **No notifications at all.** Check that the **Notifications** switch is on, that Snooze is not active, and that **Notification services** is filled in. Use **Send test notification** to check each destination.
- **Telegram messages do not arrive.** Select your Telegram notify service or notify entity in **Notification services**, then use **Send test notification** to check it. Check the Telegram integration in Home Assistant.

## Development

```bash
python tests/simulate.py     # engine simulation: stages, safety, profiles, notifications
node tests/card.test.js      # dashboard card rendering
```

GitHub Actions run hassfest, HACS validation and both tests on every push. The simulations use a minimal fake Home Assistant, so they do not replace testing in a real installation.

Project layout: `custom_components/smart_grill_manager/` holds the engine (`coordinator.py`), the config flow, the platforms, `services.py`, `websocket.py`, the card in `frontend/` and the icon in `brand/`.

## Translations

Setup screens and the card are translated into Spanish, French, German, Italian and Portuguese. Long field descriptions fall back to English. To add or improve a language, copy `translations/en.json` to `translations/<language>.json` and translate the values, and add the card labels to the `I18N` table at the top of `frontend/smart-grill-card.js`. Pull requests are welcome.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## License

Released under the [MIT License](LICENSE). You may use, copy, modify and redistribute this project, including in your own versions, as long as the copyright notice and license text are kept.
