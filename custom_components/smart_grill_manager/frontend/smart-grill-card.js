/* Smart Grill Manager dashboard card: grill with gauges, sensors and controls. */
const DOMAIN = "smart_grill_manager";
const ROWS = [
  "cooking_stage", "chamber_sensor", "smoke_sensor", /^meat_\d+$/, "estimated_time_remaining",
  "estimated_completion", "smoke_time_remaining", "charcoal_time_remaining",
  "meat_stall", "lid_open", "safety_trip",
  "probe_problem", "cook_notes",
];
const COLD_HIDDEN = ["meat_stall", "estimated_time_remaining", "estimated_completion", "charcoal_time_remaining"];
const SECTIONS = [["gauges", "Gauges"], ["sensors", "Sensors"], ["profile", "Profile and temperatures"], ["graph", "Graph"], ["controls", "Controls"], ["notifications", "Notifications"]];
const I18N = {"es": {"Gauges": "Indicadores", "Sensors": "Sensores", "Profile and temperatures": "Perfil y temperaturas", "Graph": "Gráfica", "Controls": "Controles", "Cooking profile": "Perfil de cocción", "Chamber target": "Objetivo de la cámara", "Meat target": "Objetivo de la carne", "Smoke duration": "Duración del humo", "Planned cook time": "Tiempo de cocción previsto", "Maximum chamber temperature": "Temperatura máxima de la cámara", "Maximum smoke temperature": "Temperatura máxima del humo", "Serve at": "Servir a las", "Start by": "Empezar a las", "Clear": "Borrar", "Profile name": "Nombre del perfil", "Save profile": "Guardar perfil", "Delete profile": "Eliminar perfil", "Start": "Iniciar", "Stop": "Parar", "Reset": "Reiniciar", "Charcoal added": "Carbón añadido", "Switch to monitoring only": "Cambiar a solo monitorización", "Switch to automatic control": "Cambiar a control automático", "Automatic control": "Control automático", "Monitoring only": "Solo monitorización", "Heater": "Calentador", "Smoke": "Humo", "Fan": "Ventilador", "on": "encendido", "off": "apagado", "Meat stall": "Estancamiento", "Safety trip": "Disparo de seguridad", "Lid open": "Tapa abierta", "Chamber": "Cámara", "Meat": "Carne", "Meat probe": "Sonda de carne", "target": "objetivo", "No graph data yet.": "Aún no hay datos para la gráfica.", "idle": "inactivo", "preheating": "precalentando", "smoking": "ahumando", "resting": "reposo", "complete": "completado", "Cook": "Cocción", "Notifications off": "Notificaciones desactivadas", "Snoozed": "En pausa", "Turn notifications off": "Desactivar notificaciones", "Turn notifications on": "Activar notificaciones", "Snooze": "Pausar", "Send test": "Enviar prueba", "Notifications": "Notificaciones", "Resume": "Reanudar", "Snoozed until": "En pausa hasta", "Destinations": "Destinos", "Smoke relay: smoke sensor": "Relé de humo: sensor de humo", "Smoke relay: chamber sensor": "Relé de humo: sensor de la cámara", "Smoke target temperature": "Temperatura objetivo del humo"}, "fr": {"Gauges": "Jauges", "Sensors": "Capteurs", "Profile and temperatures": "Profil et températures", "Graph": "Courbe", "Controls": "Commandes", "Cooking profile": "Profil de cuisson", "Chamber target": "Cible de l'enceinte", "Meat target": "Cible de la viande", "Smoke duration": "Durée de fumée", "Planned cook time": "Durée de cuisson prévue", "Maximum chamber temperature": "Température max. de l'enceinte", "Maximum smoke temperature": "Température max. de la fumée", "Serve at": "Servir à", "Start by": "Commencer à", "Clear": "Effacer", "Profile name": "Nom du profil", "Save profile": "Enregistrer le profil", "Delete profile": "Supprimer le profil", "Start": "Démarrer", "Stop": "Arrêter", "Reset": "Réinitialiser", "Charcoal added": "Charbon ajouté", "Switch to monitoring only": "Passer en surveillance seule", "Switch to automatic control": "Passer en contrôle automatique", "Automatic control": "Contrôle automatique", "Monitoring only": "Surveillance seule", "Heater": "Chauffage", "Smoke": "Fumée", "Fan": "Ventilateur", "on": "activé", "off": "désactivé", "Meat stall": "Plateau de la viande", "Safety trip": "Déclenchement de sécurité", "Lid open": "Couvercle ouvert", "Chamber": "Enceinte", "Meat": "Viande", "Meat probe": "Sonde de viande", "target": "cible", "No graph data yet.": "Pas encore de données pour la courbe.", "idle": "inactif", "preheating": "préchauffage", "smoking": "fumage", "resting": "repos", "complete": "terminé", "Cook": "Cuisson", "Notifications off": "Notifications désactivées", "Snoozed": "En veille", "Turn notifications off": "Désactiver les notifications", "Turn notifications on": "Activer les notifications", "Snooze": "Mettre en veille", "Send test": "Envoyer un test", "Notifications": "Notifications", "Resume": "Reprendre", "Snoozed until": "En veille jusqu'à", "Destinations": "Destinations", "Smoke relay: smoke sensor": "Relais de fumée : capteur de fumée", "Smoke relay: chamber sensor": "Relais de fumée : capteur de l'enceinte", "Smoke target temperature": "Température cible de la fumée"}, "de": {"Gauges": "Anzeigen", "Sensors": "Sensoren", "Profile and temperatures": "Profil und Temperaturen", "Graph": "Verlauf", "Controls": "Steuerung", "Cooking profile": "Garprofil", "Chamber target": "Ziel der Kammer", "Meat target": "Ziel des Fleischs", "Smoke duration": "Rauchdauer", "Planned cook time": "Geplante Garzeit", "Maximum chamber temperature": "Maximale Kammertemperatur", "Maximum smoke temperature": "Maximale Rauchtemperatur", "Serve at": "Servieren um", "Start by": "Starten um", "Clear": "Löschen", "Profile name": "Profilname", "Save profile": "Profil speichern", "Delete profile": "Profil löschen", "Start": "Start", "Stop": "Stopp", "Reset": "Zurücksetzen", "Charcoal added": "Kohle nachgelegt", "Switch to monitoring only": "Nur Überwachung", "Switch to automatic control": "Automatische Steuerung aktivieren", "Automatic control": "Automatische Steuerung", "Monitoring only": "Nur Überwachung", "Heater": "Heizung", "Smoke": "Rauch", "Fan": "Lüfter", "on": "an", "off": "aus", "Meat stall": "Garstillstand", "Safety trip": "Sicherheitsabschaltung", "Lid open": "Deckel offen", "Chamber": "Kammer", "Meat": "Fleisch", "Meat probe": "Fleischthermometer", "target": "Ziel", "No graph data yet.": "Noch keine Verlaufsdaten.", "idle": "Leerlauf", "preheating": "Vorheizen", "smoking": "Räuchern", "resting": "Ruhen", "complete": "Fertig", "Cook": "Garvorgang", "Notifications off": "Benachrichtigungen aus", "Snoozed": "Stummgeschaltet", "Turn notifications off": "Benachrichtigungen ausschalten", "Turn notifications on": "Benachrichtigungen einschalten", "Snooze": "Stummschalten", "Send test": "Test senden", "Notifications": "Benachrichtigungen", "Resume": "Fortsetzen", "Snoozed until": "Stumm bis", "Destinations": "Ziele", "Smoke relay: smoke sensor": "Rauchrelais: Rauchsensor", "Smoke relay: chamber sensor": "Rauchrelais: Kammersensor", "Smoke target temperature": "Zieltemperatur des Rauchs"}, "it": {"Gauges": "Indicatori", "Sensors": "Sensori", "Profile and temperatures": "Profilo e temperature", "Graph": "Grafico", "Controls": "Controlli", "Cooking profile": "Profilo di cottura", "Chamber target": "Obiettivo della camera", "Meat target": "Obiettivo della carne", "Smoke duration": "Durata del fumo", "Planned cook time": "Tempo di cottura previsto", "Maximum chamber temperature": "Temperatura massima della camera", "Maximum smoke temperature": "Temperatura massima del fumo", "Serve at": "Servire alle", "Start by": "Iniziare alle", "Clear": "Cancella", "Profile name": "Nome del profilo", "Save profile": "Salva profilo", "Delete profile": "Elimina profilo", "Start": "Avvia", "Stop": "Ferma", "Reset": "Reset", "Charcoal added": "Carbone aggiunto", "Switch to monitoring only": "Passa al solo monitoraggio", "Switch to automatic control": "Passa al controllo automatico", "Automatic control": "Controllo automatico", "Monitoring only": "Solo monitoraggio", "Heater": "Riscaldatore", "Smoke": "Fumo", "Fan": "Ventola", "on": "acceso", "off": "spento", "Meat stall": "Stallo della carne", "Safety trip": "Intervento di sicurezza", "Lid open": "Coperchio aperto", "Chamber": "Camera", "Meat": "Carne", "Meat probe": "Sonda carne", "target": "obiettivo", "No graph data yet.": "Ancora nessun dato per il grafico.", "idle": "inattivo", "preheating": "preriscaldamento", "smoking": "affumicatura", "resting": "riposo", "complete": "completato", "Cook": "Cottura", "Notifications off": "Notifiche disattivate", "Snoozed": "In pausa", "Turn notifications off": "Disattiva notifiche", "Turn notifications on": "Attiva notifiche", "Snooze": "Metti in pausa", "Send test": "Invia prova", "Notifications": "Notifiche", "Resume": "Riprendi", "Snoozed until": "In pausa fino alle", "Destinations": "Destinazioni", "Smoke relay: smoke sensor": "Relè fumo: sensore fumo", "Smoke relay: chamber sensor": "Relè fumo: sensore camera", "Smoke target temperature": "Temperatura obiettivo del fumo"}, "pt": {"Gauges": "Indicadores", "Sensors": "Sensores", "Profile and temperatures": "Perfil e temperaturas", "Graph": "Gráfico", "Controls": "Controlos", "Cooking profile": "Perfil de cozedura", "Chamber target": "Alvo da câmara", "Meat target": "Alvo da carne", "Smoke duration": "Duração do fumo", "Planned cook time": "Tempo de cozedura previsto", "Maximum chamber temperature": "Temperatura máxima da câmara", "Maximum smoke temperature": "Temperatura máxima do fumo", "Serve at": "Servir às", "Start by": "Começar às", "Clear": "Limpar", "Profile name": "Nome do perfil", "Save profile": "Guardar perfil", "Delete profile": "Eliminar perfil", "Start": "Iniciar", "Stop": "Parar", "Reset": "Repor", "Charcoal added": "Carvão adicionado", "Switch to monitoring only": "Mudar para só monitorização", "Switch to automatic control": "Mudar para controlo automático", "Automatic control": "Controlo automático", "Monitoring only": "Só monitorização", "Heater": "Aquecedor", "Smoke": "Fumo", "Fan": "Ventoinha", "on": "ligado", "off": "desligado", "Meat stall": "Estagnação da carne", "Safety trip": "Disparo de segurança", "Lid open": "Tampa aberta", "Chamber": "Câmara", "Meat": "Carne", "Meat probe": "Sonda de carne", "target": "alvo", "No graph data yet.": "Ainda sem dados para o gráfico.", "idle": "inativo", "preheating": "a pré-aquecer", "smoking": "a defumar", "resting": "repouso", "complete": "concluído", "Cook": "Cozedura", "Notifications off": "Notificações desativadas", "Snoozed": "Adiadas", "Turn notifications off": "Desativar notificações", "Turn notifications on": "Ativar notificações", "Snooze": "Adiar", "Send test": "Enviar teste", "Notifications": "Notificações", "Resume": "Retomar", "Snoozed until": "Adiadas até", "Destinations": "Destinos", "Smoke relay: smoke sensor": "Relé de fumo: sensor de fumo", "Smoke relay: chamber sensor": "Relé de fumo: sensor da câmara", "Smoke target temperature": "Temperatura alvo do fumo"}};
const COLORS = ["#FF6D00", "#42A5F5", "#66BB6A", "#AB47BC", "#FFCA28", "#26C6DA", "#EC407A", "#8D6E63"];
const CSS = `
.sg{padding:0 16px 16px}
.sg-head{display:flex;justify-content:space-between;align-items:center;gap:8px}
.sg-badge{padding:2px 10px;border-radius:12px;font-size:12px;background:var(--primary-color);color:var(--text-primary-color);text-transform:capitalize}
.sg-grill{display:block;margin:4px auto 0;width:100%;max-width:380px}
.sg-gauges{display:flex;flex-wrap:wrap;justify-content:center;gap:4px}
.sg-gauges svg{width:46%;max-width:180px}
.sg-chips{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin:8px 0}
.sg-chip{padding:3px 10px;border-radius:12px;font-size:12px;border:1px solid var(--divider-color);color:var(--secondary-text-color)}
.sg-chip.on{border-color:#FB8C00;color:#FB8C00}
.sg-row{display:flex;justify-content:space-between;gap:12px;padding:6px 0;cursor:pointer;border-top:1px solid var(--divider-color)}
.sg-row span:last-child{color:var(--secondary-text-color);text-align:right}
.sg-sec{display:flex;align-items:center;gap:6px;width:100%;margin-top:10px;padding:8px 0;border:0;border-top:1px solid var(--divider-color);background:none;color:var(--primary-text-color);font:inherit;font-weight:500;cursor:pointer;text-align:left}
.sg-field{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:6px 0}
.sg-field select,.sg-field input{max-width:55%;padding:6px 8px;border-radius:6px;border:1px solid var(--divider-color);background:var(--card-background-color);color:var(--primary-text-color);font:inherit}
.sg-field input{width:90px;text-align:right}
.sg-bar{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.sg-btn{flex:1 1 30%;min-height:44px;border:0;border-radius:8px;cursor:pointer;background:var(--primary-color);color:var(--text-primary-color);font:inherit}
.sg-btn.alt{background:var(--secondary-background-color);color:var(--primary-text-color)}
.sg-btn.warn{background:var(--error-color,#db4437);color:#fff}
.sg-btn[disabled]{opacity:.4;cursor:default}
.sg-puff{opacity:.3}
.sg-still .sg-puff{opacity:.7}
.sg-on .sg-puff{animation:sg-rise 3s ease-in infinite}
.sg-on .sg-puff:nth-child(2){animation-delay:1s}.sg-on .sg-puff:nth-child(3){animation-delay:2s}
@keyframes sg-rise{0%{opacity:.9;transform:translateY(0)}100%{opacity:0;transform:translateY(-16px)}}
@media (prefers-reduced-motion:reduce){.sg-on .sg-puff{animation:none;opacity:.7}}
`;

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const polar = (cx, cy, r, deg) => { const a = (deg - 90) * Math.PI / 180; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; };
function arc(cx, cy, r, a0, a1) {
  const [x0, y0] = polar(cx, cy, r, a0), [x1, y1] = polar(cx, cy, r, a1);
  return `M${x0.toFixed(1)} ${y0.toFixed(1)}A${r} ${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}`;
}
/* One dial, 200 x 170 units. `light` draws white text for dark backgrounds. */
function gauge({ value, min, max, target, color, label, text, light }) {
  const fg = light ? "#fff" : "var(--primary-text-color)";
  const sub = light ? "rgba(255,255,255,.75)" : "var(--secondary-text-color)";
  const track = light ? "rgba(255,255,255,.25)" : "var(--divider-color)";
  const angle = (v) => -135 + 270 * clamp((v - min) / (max - min), 0, 1);
  let s = `<path d="${arc(100, 100, 80, -135, 135)}" fill="none" stroke="${track}" stroke-width="14" stroke-linecap="round"/>`;
  if (value != null) {
    s += `<path d="${arc(100, 100, 80, -135, Math.max(-134, angle(value)))}" fill="none" stroke="${color}" stroke-width="14" stroke-linecap="round"/>`;
    const [nx, ny] = polar(100, 100, 62, angle(value));
    s += `<line x1="100" y1="100" x2="${nx.toFixed(1)}" y2="${ny.toFixed(1)}" stroke="#FF6D00" stroke-width="4" stroke-linecap="round"/>`;
  }
  if (target != null) {
    const [x0, y0] = polar(100, 100, 68, angle(target)), [x1, y1] = polar(100, 100, 92, angle(target));
    s += `<line x1="${x0.toFixed(1)}" y1="${y0.toFixed(1)}" x2="${x1.toFixed(1)}" y2="${y1.toFixed(1)}" stroke="${fg}" stroke-width="3"/>`;
  }
  s += `<circle cx="100" cy="100" r="7" fill="${fg}"/>`;
  s += `<text x="100" y="138" text-anchor="middle" font-size="26" font-weight="600" fill="${fg}">${esc(text)}</text>`;
  s += `<text x="100" y="160" text-anchor="middle" font-size="14" fill="${sub}">${esc(label)}</text>`;
  s += `<text x="38" y="158" text-anchor="middle" font-size="11" fill="${sub}">${min}</text><text x="162" y="158" text-anchor="middle" font-size="11" fill="${sub}">${max}</text>`;
  return s;
}
const chamberColor = (v, t, cold) => {
  if (cold) return v <= 25 ? "#43A047" : v <= 30 ? "#FB8C00" : "#E53935";
  if (t == null) return "#FB8C00";
  const d = v - t;
  return d < -8 ? "#42A5F5" : d <= 8 ? "#43A047" : d <= 20 ? "#FB8C00" : "#E53935";
};
const meatColor = (v, t) => (t == null ? "#42A5F5" : v >= t ? "#43A047" : v >= t * 0.8 ? "#FB8C00" : "#42A5F5");

class SmartGrillCard extends HTMLElement {
  static getConfigElement() { return document.createElement("smart-grill-card-editor"); }
  static getStubConfig(hass) {
    const device = Object.values(hass.devices || {}).find((d) => (d.identifiers || []).some((i) => i[0] === DOMAIN));
    return { device_id: device ? device.id : "", collapsed_sections: [] };
  }
  setConfig(config) { this._config = config; this._entities = null; this._loading = false; this._signature = null; }
  getCardSize() { return this._config && this._config.layout === "minimal" ? 4 : 10; }
  set hass(hass) {
    this._hass = hass;
    if (!this._entities) this._load(); else this._render();
  }
  async _load() {
    if (this._loading) return;
    this._loading = true;
    try {
      const all = await this._hass.callWS({ type: "config/entity_registry/list" });
      const found = {};
      for (const e of all) {
        if (e.platform !== DOMAIN || e.device_id !== this._config.device_id || e.disabled_by) continue;
        found[e.unique_id.slice(e.config_entry_id.length + 1)] = e.entity_id;
      }
      this._entities = found;
      this._render();
    } catch (err) {
      this._loading = false;
      this._message("Could not load the grill entities. Reload the page to try again.");
    }
  }
  _message(text) {
    const card = document.createElement("ha-card");
    card.style.padding = "16px";
    card.textContent = text;
    this.replaceChildren(card);
  }
  _open(key) {
    try {
      const saved = localStorage.getItem(`smart-grill:${this._config.device_id}:${key}`);
      if (saved !== null) return saved === "1";
    } catch (err) { /* storage unavailable */ }
    if (key === "sensors" && this._config.show_entities === false) return false;
    return !(this._config.collapsed_sections || []).includes(key);
  }
  _section(key, label) {
    const open = this._open(key);
    const wrap = document.createElement("div");
    const header = document.createElement("button");
    header.className = "sg-sec";
    header.textContent = `${open ? "▾" : "▸"} ${this._t(label)}`;
    header.addEventListener("click", () => {
      try { localStorage.setItem(`smart-grill:${this._config.device_id}:${key}`, open ? "0" : "1"); } catch (err) { /* ignore */ }
      this._signature = null;
      this._render();
    });
    const body = document.createElement("div");
    body.hidden = !open;
    wrap.append(header, body);
    return { wrap, body };
  }
  _profile(body, cold, act, toast) {
    const hass = this._hass;
    const t = (x) => this._t(x);
    const field = (label, control) => {
      const row = document.createElement("div");
      row.className = "sg-field";
      const name = document.createElement("span");
      name.textContent = label;
      row.append(name, control);
      body.append(row);
    };
    const profile = this._state("recipe");
    if (profile) {
      const select = document.createElement("select");
      for (const option of profile.attributes.options || []) {
        const o = document.createElement("option");
        o.value = o.textContent = option;
        o.selected = option === profile.state;
        select.append(o);
      }
      select.addEventListener("change", () => hass.callService("select", "select_option", { entity_id: this._entities.recipe, option: select.value }));
      field(t("Cooking profile"), select);
    }
    const probeKeys = Object.keys(this._entities).filter((k) => /^probe_target_\d+$/.test(k))
      .sort((x, y) => parseInt(x.slice(13), 10) - parseInt(y.slice(13), 10));
    const numbers = cold
      ? [["chamber_max", t("Maximum chamber temperature")], ["smoke_max", t("Maximum smoke temperature")], ["smoke_duration", t("Smoke duration")], ["smoke_setpoint", t("Smoke target temperature")]]
      : [["chamber_target", t("Chamber target")], ["meat_target", t("Meat target")],
         ...probeKeys.map((k) => [k, `${t("Meat probe")} ${k.slice(13)} ${t("target")}`]),
         ["smoke_duration", t("Smoke duration")], ["planned_cook_minutes", t("Planned cook time")]];
    for (const [key, label] of numbers) {
      const state = this._state(key);
      if (!state) continue;
      const input = document.createElement("input");
      input.type = "number";
      input.value = state.state;
      for (const attr of ["min", "max", "step"]) if (state.attributes[attr] !== undefined) input[attr] = state.attributes[attr];
      input.addEventListener("change", () => hass.callService("number", "set_value", { entity_id: this._entities[key], value: parseFloat(input.value) }));
      const unit = state.attributes.unit_of_measurement;
      field(unit ? `${label} (${unit})` : label, input);
    }

    // When should the food be ready?
    const serve = this._state("serve_at");
    if (serve) {
      const pad = (n) => String(n).padStart(2, "0");
      const d = Date.parse(serve.state) ? new Date(serve.state) : null;
      const input = document.createElement("input");
      input.type = "datetime-local";
      input.style.width = "auto";
      if (d) input.value = `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
      input.addEventListener("change", () => {
        if (!input.value) return hass.callService(DOMAIN, "set_serve_time", { device_id: this._config.device_id });
        hass.callService("datetime", "set_value", { entity_id: this._entities.serve_at, datetime: `${input.value.replace("T", " ")}:00` });
      });
      const clear = document.createElement("button");
      clear.className = "sg-btn alt";
      clear.style.cssText = "flex:none;min-height:32px;padding:0 10px;margin-left:6px";
      clear.textContent = t("Clear");
      clear.addEventListener("click", () => hass.callService(DOMAIN, "set_serve_time", { device_id: this._config.device_id }));
      const holder = document.createElement("span");
      holder.append(input, clear);
      field(t("Serve at"), holder);
      const start = this._state("suggested_start");
      if (start && Date.parse(start.state)) {
        const value = document.createElement("span");
        value.textContent = hass.formatEntityState ? hass.formatEntityState(start) : new Date(start.state).toLocaleString();
        field(t("Start by"), value);
      }
    }

    // Save the current settings as your own profile.
    const nameState = this._state("profile_name");
    if (nameState && this._entities.save_profile) {
      const name = document.createElement("input");
      name.type = "text";
      name.maxLength = 40;
      name.style.width = "55%";
      name.value = nameState.state === "unknown" ? "" : nameState.state;
      field(t("Profile name"), name);
      const bar = document.createElement("div");
      bar.className = "sg-bar";
      const save = document.createElement("button");
      save.className = "sg-btn";
      save.textContent = t("Save profile");
      save.addEventListener("click", () => {
        const text = name.value.trim();
        if (!text) return toast("Type a profile name first.");
        act({ question: `Save the current settings as the profile "${text}"?`, done: `Profile "${text}" saved.`, failed: "save the profile" }, async () => {
          await hass.callService("text", "set_value", { entity_id: this._entities.profile_name, value: text });
          await hass.callService("button", "press", { entity_id: this._entities.save_profile });
        });
      });
      bar.append(save);
      if (this._entities.delete_profile) {
        const del = document.createElement("button");
        del.className = "sg-btn alt";
        del.textContent = t("Delete profile");
        del.addEventListener("click", () => act({
          question: `Delete the saved profile "${profile ? profile.state : ""}"?\nOnly your own profiles can be deleted.`,
          done: "Profile deleted.", failed: "delete the profile",
        }, () => hass.callService("button", "press", { entity_id: this._entities.delete_profile })));
        bar.append(del);
      }
      body.append(bar);
    }
  }
  /* Temperature graph of a cook, drawn from the samples the integration records. */
  _graph(body) {
    if (!this._open("graph")) return;
    if ((!this._graphAt || Date.now() - this._graphAt > 60000) && !this._graphBusy) this._fetchGraph();
    const data = this._graphData;
    if (!data) return;
    if (data.cooks && data.cooks.length > 1) {
      const select = document.createElement("select");
      select.style.cssText = "width:100%;margin:4px 0;padding:6px 8px;border-radius:6px;border:1px solid var(--divider-color);background:var(--card-background-color);color:var(--primary-text-color);font:inherit";
      for (const c of data.cooks) {
        const o = document.createElement("option");
        o.value = c.id;
        o.textContent = c.label;
        o.selected = c.id === data.selected;
        select.append(o);
      }
      select.addEventListener("change", () => { this._graphCook = select.value; this._graphAt = 0; this._fetchGraph(); });
      body.append(select);
    }
    const holder = document.createElement("div");
    holder.innerHTML = this._graphSvg(data);
    body.append(holder);
  }
  async _fetchGraph() {
    this._graphBusy = true;
    try {
      this._graphData = await this._hass.callWS({ type: "smart_grill_manager/cook_samples", device_id: this._config.device_id, cook: this._graphCook });
    } catch (err) {
      this._graphData = { cooks: [], series: [], samples: [] };
    }
    this._graphAt = Date.now();
    this._graphBusy = false;
    this._signature = null;
    this._render();
  }
  _graphSvg(data) {
    const rows = data.samples || [];
    const series = data.series || [];
    const fahrenheit = ((this._hass.config || {}).unit_system || {}).temperature === "°F";
    const conv = (v) => (v == null ? null : fahrenheit ? v * 9 / 5 + 32 : v);
    const columns = series.map((name, i) => ({ name, i, color: COLORS[i % COLORS.length] }))
      .filter((c) => rows.some((r) => r[c.i + 1] != null));
    const values = rows.flatMap((r) => columns.map((c) => conv(r[c.i + 1]))).filter((v) => v != null);
    if (rows.length < 2 || !values.length) return `<div style="padding:12px;color:var(--secondary-text-color)">${esc(this._t("No graph data yet."))}</div>`;
    const W = 360, H = 200, L = 40, R = 8, T = 10, B = 24;
    const lo = Math.floor(Math.min(...values) / 10) * 10, hi = Math.max(Math.ceil(Math.max(...values) / 10) * 10, lo + 10);
    const maxX = rows[rows.length - 1][0] || 1;
    const x = (m) => L + (m / maxX) * (W - L - R);
    const y = (v) => H - B - ((v - lo) / (hi - lo)) * (H - T - B);
    let svg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;display:block">`;
    for (let k = 0; k <= 4; k++) {
      const v = lo + ((hi - lo) * k) / 4;
      svg += `<line x1="${L}" x2="${W - R}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}" stroke="var(--divider-color)" stroke-width="1"/>`;
      svg += `<text x="${L - 4}" y="${(y(v) + 4).toFixed(1)}" text-anchor="end" font-size="10" fill="var(--secondary-text-color)">${Math.round(v)}</text>`;
    }
    const hours = maxX / 60;
    svg += `<text x="${L}" y="${H - 6}" font-size="10" fill="var(--secondary-text-color)">0</text><text x="${W - R}" y="${H - 6}" text-anchor="end" font-size="10" fill="var(--secondary-text-color)">${hours >= 1 ? hours.toFixed(1) + " h" : Math.round(maxX) + " min"}</text>`;
    for (const c of columns) {
      let d = "", pen = false;
      for (const r of rows) {
        const v = conv(r[c.i + 1]);
        if (v == null) { pen = false; continue; }
        d += `${pen ? "L" : "M"}${x(r[0]).toFixed(1)} ${y(v).toFixed(1)}`;
        pen = true;
      }
      svg += `<path d="${d}" fill="none" stroke="${c.color}" stroke-width="2"/>`;
    }
    svg += "</svg><div class=\"sg-chips\">" + columns.map((c) => `<span class="sg-chip" style="border-color:${c.color};color:${c.color}">${esc(c.name === "Chamber" ? this._t("Chamber") : c.name === "Smoke" ? this._t("Smoke") : c.name.replace("Meat", this._t("Meat")))}</span>`).join("") + "</div>";
    return svg;
  }
  /* Translate a card label into the user's language, falling back to English. */
  _t(text) {
    const lang = String((this._hass && this._hass.language) || "en").slice(0, 2);
    return (I18N[lang] && I18N[lang][text]) || text;
  }
  _numC(key) {
    const v = this._num(key), s = this._state(key);
    if (v == null) return null;
    return s.attributes.unit_of_measurement === "°F" ? (v - 32) * 5 / 9 : v;
  }
  _state(key) { const id = this._entities[key]; return id ? this._hass.states[id] : undefined; }
  _num(key) {
    const s = this._state(key);
    if (!s || s.state === "unknown" || s.state === "unavailable") return null;
    const v = parseFloat(s.state);
    return Number.isFinite(v) ? v : null;
  }
  /* Gauges are drawn in °C, so convert readings from sensors that report °F. */
  _celsius(key) {
    const v = this._num(key), s = this._state(key);
    if (v == null) return { c: null, text: "—" };
    const f = s.attributes.unit_of_measurement === "°F";
    return { c: f ? (v - 32) * 5 / 9 : v, text: `${Math.round(v * 10) / 10}${s.attributes.unit_of_measurement || "°C"}` };
  }
  _render() {
    const hass = this._hass;
    const ids = Object.values(this._entities);
    const signature = JSON.stringify(ids.map((id) => hass.states[id] && [hass.states[id].state, hass.states[id].last_updated]));
    if (signature === this._signature) return;
    this._signature = signature;
    if (!ids.length) return this._message("Choose a smoker in the card settings.");

    const cold = !("meat_target" in this._entities);
    const device = (hass.devices || {})[this._config.device_id] || {};
    const devName = device.name_by_user || device.name || "Smoker";
    const stage = (this._state("cooking_stage") || {}).state || "unknown";
    const active = stage === "preheating" || stage === "smoking";
    const chamberTarget = cold ? null : this._numC("chamber_target");
    const smokeMax = this._numC("smoke_max");
    const smokeSource = (this._state("control") || { attributes: {} }).attributes.smoke_control_sensor;
    const setpoint = cold ? this._numC("smoke_setpoint") : null;
    const hasChamber = !!this._entities.chamber_sensor;
    const meatTarget = cold ? null : this._numC("meat_target");

    const card = document.createElement("ha-card");
    const root = document.createElement("div");
    root.className = "sg";
    const style = document.createElement("style");
    style.textContent = CSS;

    const head = document.createElement("div");
    head.className = "sg-head";
    const title = document.createElement("h2");
    title.style.cssText = "margin:12px 0 0;font-size:20px;font-weight:500";
    title.textContent = this._config.title || devName;
    const badge = document.createElement("span");
    badge.className = "sg-badge";
    badge.textContent = this._t(stage);
    head.append(title, badge);

    // Grill drawing with the chamber gauge on its door.
    const ch = this._celsius("chamber_sensor");
    const cmax = cold ? 50 : Math.max(200, Math.ceil(((chamberTarget || 110) * 1.6) / 50) * 50);
    const minimal = this._config.layout === "minimal";
    const chamberTick = cold ? (smokeSource === "chamber" && setpoint > 0 ? setpoint : null) : chamberTarget;
    const chamberArgs = {
      value: ch.c, min: 0, max: cmax, target: chamberTick,
      color: ch.c == null ? "#999" : chamberColor(ch.c, chamberTarget, cold),
      label: this._t("Chamber"), text: ch.text,
    };
    // A smoker without a chamber sensor shows the smoke gauge on its door instead.
    let smokeArgs = null;
    if (this._state("smoke_sensor")) {
      const sm = this._celsius("smoke_sensor");
      const tick = smokeSource === "smoke" && setpoint > 0 ? Math.min(setpoint, smokeMax ?? setpoint) : smokeMax;
      const color = sm.c == null ? "#999" : smokeMax == null ? "#42A5F5" : sm.c <= smokeMax * 0.85 ? "#43A047" : sm.c <= smokeMax ? "#FB8C00" : "#E53935";
      smokeArgs = { value: sm.c, min: 0, max: Math.max(60, Math.ceil(((smokeMax || 30) * 1.5) / 10) * 10), target: tick, color, label: this._t("Smoke"), text: sm.text };
    }
    const doorArgs = hasChamber || !smokeArgs ? chamberArgs : smokeArgs;
    const chamber = gauge({ ...doorArgs, light: true });
    const grill = document.createElement("div");
    grill.innerHTML = `<svg class="sg-grill ${active ? (this._config.disable_animation ? "sg-still" : "sg-on") : ""}" viewBox="0 0 360 345" role="img" aria-label="Smoker">
      <circle class="sg-puff" cx="268" cy="38" r="7" fill="#CFD8DC"/><circle class="sg-puff" cx="280" cy="24" r="9" fill="#CFD8DC"/><circle class="sg-puff" cx="264" cy="8" r="11" fill="#CFD8DC"/>
      <rect x="245" y="48" width="46" height="10" rx="4" fill="#263238"/><rect x="253" y="58" width="30" height="32" fill="#263238"/>
      <rect x="40" y="86" width="280" height="34" rx="14" fill="#263238"/>
      <rect x="50" y="112" width="260" height="210" rx="22" fill="#455A64"/>
      <rect x="66" y="130" width="228" height="178" rx="14" fill="#546E7A" stroke="#263238" stroke-width="4"/>
      <g transform="translate(80 134)">${chamber}</g>
      <rect x="70" y="322" width="40" height="14" rx="4" fill="#263238"/><rect x="250" y="322" width="40" height="14" rx="4" fill="#263238"/>
    </svg>`;

    // One gauge per meat probe.
    const probes = Object.keys(this._entities).filter((k) => /^meat_\d+$/.test(k)).sort();
    const gauges = document.createElement("div");
    gauges.className = "sg-gauges";
    gauges.innerHTML = probes.map((k, i) => {
      const m = this._celsius(k);
      return `<svg viewBox="0 0 200 170">${gauge({
        value: m.c, min: 0, max: cold ? 50 : 110, target: this._numC(`probe_target_${i + 1}`) ?? meatTarget,
        color: m.c == null ? "#999" : meatColor(m.c, this._numC(`probe_target_${i + 1}`) ?? meatTarget), label: `${this._t("Meat")} ${i + 1}`, text: m.text, light: false,
      })}</svg>`;
    }).join("");
    if (smokeArgs && hasChamber) gauges.innerHTML += `<svg viewBox="0 0 200 170">${gauge({ ...smokeArgs, light: false })}</svg>`;

    // The minimal layout has no grill drawing: the chamber is the first gauge.
    if (minimal) gauges.innerHTML = `<svg viewBox="0 0 200 170">${gauge({ ...doorArgs, light: false })}</svg>` + gauges.innerHTML;

    // Status chips.
    const chips = document.createElement("div");
    chips.className = "sg-chips";
    const chip = (text, on) => { const c = document.createElement("span"); c.className = "sg-chip" + (on ? " on" : ""); c.textContent = text; chips.append(c); };
    const control = this._state("control");
    if (control) chip(this._t(control.state === "on" ? "Automatic control" : "Monitoring only"), control.state === "on");
    if (control && control.attributes.smoke_control_sensor) {
      chip(this._t(control.attributes.smoke_control_sensor === "smoke" ? "Smoke relay: smoke sensor" : "Smoke relay: chamber sensor"), false);
    }
    for (const [key, label] of [["heater", "Heater"], ["smoke_relay", "Smoke"], ["fan", "Fan"]]) {
      const s = this._state(key);
      if (s) chip(`${this._t(label)} ${this._t(s.state === "on" ? "on" : "off")}`, s.state === "on");
    }
    const stall = this._state("meat_stall");
    if (stall && stall.state === "on") chip(this._t("Meat stall"), true);
    const lid = this._state("lid_open");
    if (lid && lid.state === "on") chip(this._t("Lid open"), true);
    const notif = this._state("notifications");
    if (notif && notif.state === "off") chip(this._t("Notifications off"), true);
    else if (notif && notif.attributes.snoozed) chip(this._t("Snoozed"), true);
    const trip = this._state("safety_trip");
    if (trip && trip.state === "on") chip(this._t("Safety trip"), true);

    root.append(style, head);
    const hiddenSections = this._config.hidden_sections || [];
    const sec = {};
    if (!minimal) {
      for (const [key, label] of SECTIONS) sec[key] = this._section(key, label);
      sec.gauges.body.append(grill, gauges, chips);
      if (!hiddenSections.includes("graph")) this._graph(sec.graph.body);
    }

    if (!minimal && this._config.show_entities !== false) {
      const prefix = devName + " ";
      for (const wanted of ROWS) {
        const keys = Object.keys(this._entities).filter((k) => (wanted instanceof RegExp ? wanted.test(k) : k === wanted));
        for (const key of keys.sort()) {
          if (cold && COLD_HIDDEN.includes(key)) continue;
          const state = this._state(key);
          if (!state) continue;
          const row = document.createElement("div");
          row.className = "sg-row";
          const name = document.createElement("span");
          const friendly = state.attributes.friendly_name || this._entities[key];
          name.textContent = friendly.startsWith(prefix) ? friendly.slice(prefix.length) : friendly;
          const value = document.createElement("span");
          value.textContent = hass.formatEntityState ? hass.formatEntityState(state) : state.state;
          row.append(name, value);
          row.addEventListener("click", () => this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: this._entities[key] } })));
          sec.sensors.body.append(row);
        }
      }
    }

    // Controls.
    const bar = document.createElement("div");
    bar.className = "sg-bar";
    const name = devName;
    const unit = (key) => { const st = this._state(key); return st ? st.attributes.unit_of_measurement || "°C" : "°C"; };
    const fmt = (key) => { const v = this._num(key); return v == null ? null : `${Math.round(v * 10) / 10}${unit(key)}`; };
    const profileName = () => { const p = this._state("recipe"); return p && p.state !== "unknown" ? p.state : "Custom"; };
    const minutes = () => {
      const started = (this._state("cooking_stage") || { attributes: {} }).attributes.started_at;
      return started ? Math.max(0, Math.round((Date.now() - Date.parse(started)) / 60000)) : 0;
    };
    const outputs = ["heater", "smoke_relay", "fan"].filter((k) => this._entities[k]).map((k) => ({ heater: "heater", smoke_relay: "smoke generator", fan: "fan" }[k]));
    const list = (items) => items.length > 1 ? items.slice(0, -1).join(", ") + " and " + items.at(-1) : items[0] || "";
    const running = stage === "preheating" || stage === "smoking" || stage === "resting";
    const controlOn = control && control.state === "on";
    const plans = {
      start_cook: () => {
        const source = cold && smokeSource === "smoke" ? "smoke_sensor" : "chamber_sensor";
        if (this._state(source) && this._num(source) == null) {
          return { skip: `Cannot start ${name}: the ${source === "smoke_sensor" ? "smoke" : "chamber"} sensor is unavailable. Check the sensor first.` };
        }
        const lines = [`Start cooking on ${name}?`, `${cold ? "Cold" : "Hot"} smoker, profile: ${profileName()}.`];
        if (cold) {
          const now = [];
          if (this._state("chamber_sensor")) now.push(`Chamber now ${fmt("chamber_sensor") || "unknown"}`);
          if (this._state("smoke_sensor")) now.push(`Smoke now ${fmt("smoke_sensor") || "unknown"}`);
          if (now.length) lines.push(now.join(". ") + ".");
          const limits = [];
          if (fmt("chamber_max")) limits.push(`chamber ${fmt("chamber_max")}`);
          if (fmt("smoke_max")) limits.push(`smoke ${fmt("smoke_max")}`);
          lines.push(`Limits: ${limits.join(", ") || "not set"}.`);
          if (this._num("smoke_setpoint") > 0) lines.push(`Smoke thermostat target: ${fmt("smoke_setpoint")}.`);
        } else {
          lines.push(`Chamber now ${fmt("chamber_sensor") || "unknown"}, target ${fmt("chamber_target") || "not set"}. Meat target ${fmt("meat_target") || "not set"}.`);
        }
        const smokeTime = this._num("smoke_duration");
        if (smokeTime > 0) lines.push(`Smoke time: ${smokeTime} min.`);
        lines.push(controlOn
          ? `Automatic control is on: Home Assistant will switch the ${list(outputs) || "outputs"}.`
          : "Monitoring only: nothing will be switched on.");
        if (running) lines.push(`A cook is already running (${stage}). It will be saved as stopped and a new one starts.`);
        return { question: lines.join("\n"), done: `Cooking started on ${name} (${profileName()}).`, failed: "start cooking" };
      },
      stop_cook: () => {
        if (!running) return { skip: `Nothing to stop: no cook is running on ${name}.` };
        return {
          question: `Stop the cook on ${name}?\nStage: ${stage}, running ${minutes()} min.\nIt is saved in the history.` +
            (controlOn ? `\nThe ${list(outputs)} will be switched off.` : "\nMonitoring only: nothing is switched."),
          done: `Cook stopped on ${name} after ${minutes()} min.`, failed: "stop the cook",
        };
      },
      reset_cook: () => {
        if (!running) return { skip: `Nothing to reset: no cook is running on ${name}.` };
        return {
          question: `Reset the cook on ${name}?\nStage: ${stage}, running ${minutes()} min.\nIt ends now and is saved in the history as reset.` +
            (controlOn ? `\nThe ${list(outputs)} will be switched off.` : ""),
          done: `Cook reset on ${name}.`, failed: "reset the cook",
        };
      },
      snooze_notifications: () => {
        const minutes = (notif && notif.attributes.snooze_minutes) || 15;
        return {
          question: `Snooze notifications on ${name} for ${minutes} min?\nOver-temperature, frozen-sensor and heater alerts still arrive.`,
          done: `Notifications snoozed for ${minutes} min.`, failed: "snooze notifications",
        };
      },
      test_notification: () => ({
        question: `Send a test notification from ${name}?`, done: `Test notification sent from ${name}.`, failed: "send the test notification",
      }),
      charcoal_added: () => ({
        question: `Mark fresh charcoal added on ${name}?\nThe charcoal timer restarts now.`,
        done: "Charcoal timer restarted.", failed: "restart the charcoal timer",
      }),
    };
    const toast = (message) => this.dispatchEvent(new CustomEvent("hass-notification", { bubbles: true, composed: true, detail: { message } }));
    const act = async (plan, call) => {
      if (plan.skip) return toast(plan.skip);
      if (!window.confirm(plan.question)) return;
      try { await call(); toast(plan.done); }
      catch (err) { toast(`Could not ${plan.failed}: ${(err && err.message) || err}`); }
    };
    const press = (key, label, cls, target = bar) => {
      const id = this._entities[key];
      if (!id) return;
      const button = document.createElement("button");
      button.className = "sg-btn " + (cls || "");
      button.textContent = this._t(label);
      const s = hass.states[id];
      if (s && s.state === "unavailable") button.disabled = true;
      button.addEventListener("click", () => act(plans[key](), () => hass.callService("button", "press", { entity_id: id })));
      target.append(button);
    };
    press("start_cook", "Start");
    press("stop_cook", "Stop", "warn");
    press("reset_cook", "Reset", "alt");
    if (!cold && !minimal) press("charcoal_added", "Charcoal added", "alt");
    if (!minimal && notif) {
      // Notifications section: status, snooze, test and the on/off switch.
      const body = sec.notifications.body;
      const info = (label, value) => {
        const r = document.createElement("div");
        r.className = "sg-row";
        r.style.cursor = "default";
        const n = document.createElement("span"), v = document.createElement("span");
        n.textContent = label;
        v.textContent = value;
        r.append(n, v);
        body.append(r);
      };
      const snoozed = notif.attributes.snoozed && notif.attributes.snoozed_until;
      info(this._t("Notifications"), this._t(notif.state === "on" ? "on" : "off"));
      if (snoozed) info(this._t("Snoozed until"), new Date(notif.attributes.snoozed_until).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }));
      info(this._t("Destinations"), String(notif.attributes.destinations ?? 0));
      const nbar = document.createElement("div");
      nbar.className = "sg-bar";
      press("snooze_notifications", "Snooze", "alt", nbar);
      if (snoozed) {
        const resume = document.createElement("button");
        resume.className = "sg-btn alt";
        resume.textContent = this._t("Resume");
        resume.addEventListener("click", () => act({
          question: `End the snooze on ${name}?`, done: `Notifications resumed on ${name}.`, failed: "end the snooze",
        }, () => hass.callService(DOMAIN, "snooze_notifications", { device_id: this._config.device_id, minutes: 0 })));
        nbar.append(resume);
      }
      press("test_notification", "Send test", "alt", nbar);
      const bell = document.createElement("button");
      bell.className = "sg-btn alt";
      bell.style.flexBasis = "100%";
      const bellOn = notif.state === "on";
      bell.textContent = this._t(bellOn ? "Turn notifications off" : "Turn notifications on");
      bell.addEventListener("click", () => act({
        question: bellOn ? `Turn off all notifications from ${name}?\nYou will not get alerts, including safety alerts, until you turn them on again.` : `Turn notifications on for ${name}?`,
        done: bellOn ? `Notifications from ${name} are off.` : `Notifications from ${name} are on.`, failed: "change notifications",
      }, () => hass.callService("switch", "toggle", { entity_id: this._entities.notifications })));
      nbar.append(bell);
      body.append(nbar);
    }
    if (control && !minimal) {
      const toggle = document.createElement("button");
      toggle.className = "sg-btn alt";
      toggle.style.flexBasis = "100%";
      toggle.textContent = this._t(controlOn ? "Switch to monitoring only" : "Switch to automatic control");
      toggle.addEventListener("click", () => act({
        question: controlOn
          ? `Switch ${name} to monitoring only?\nThe ${list(outputs) || "outputs"} will be switched off now. Alerts keep working.`
          : `Switch ${name} to automatic control?\nDuring a cook Home Assistant will switch the ${list(outputs) || "outputs"}.`,
        done: controlOn ? `${name} is now monitoring only.` : `${name} is now on automatic control.`,
        failed: "change the control mode",
      }, () => hass.callService("switch", "toggle", { entity_id: this._entities.control })));
      bar.append(toggle);
    }
    if (minimal) {
      root.append(gauges, chips, bar);
    } else {
      this._profile(sec.profile.body, cold, act, toast);
      sec.controls.body.append(bar);
      for (const [key] of SECTIONS) if (!hiddenSections.includes(key)) root.append(sec[key].wrap);
    }
    card.append(root);
    this.replaceChildren(card);
  }
}

/* The minimal card: the same card with the minimal layout as its default. */
class SmartGrillMiniCard extends SmartGrillCard {
  setConfig(config) { super.setConfig({ layout: "minimal", ...config }); }
}

class SmartGrillCardEditor extends HTMLElement {
  setConfig(config) { this._config = config; this._render(); }
  set hass(hass) { this._hass = hass; this._render(); }
  _render() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      const labels = { device_id: "Smoker", layout: "Layout", title: "Card title", collapsed_sections: "Start collapsed", hidden_sections: "Hide sections", disable_animation: "Disable animation" };
      const help = {
        layout: "Full shows every section. Minimal shows the gauges, status and the Start, Stop and Reset buttons.",
        device_id: "The hot or cold smoker this card shows and controls.",
        title: "Optional. Leave empty to use the smoker's name.",
        disable_animation: "Stop the moving smoke on the grill drawing. Always off when the device asks for reduced motion.",
        collapsed_sections: "Sections that start closed. You can still open or close each one on the card.",
        hidden_sections: "Sections that do not appear on the card at all. A hidden Gauges section also hides the status chips.",
      };
      this._form.computeLabel = (s) => labels[s.name] || s.name;
      this._form.computeHelper = (s) => help[s.name] || "";
      this._form.addEventListener("value-changed", (ev) => {
        this.dispatchEvent(new CustomEvent("config-changed", { bubbles: true, composed: true, detail: { config: ev.detail.value } }));
      });
      this.append(this._form);
    }
    this._form.hass = this._hass;
    const mini = String(this._config.type || "").includes("mini");
    this._form.data = { layout: mini ? "minimal" : "full", collapsed_sections: [], hidden_sections: [], ...this._config };
    this._form.schema = [
      { name: "device_id", required: true, selector: { device: { integration: DOMAIN } } },
      { name: "layout", selector: { select: { mode: "dropdown", options: [{ value: "full", label: "Full" }, { value: "minimal", label: "Minimal" }] } } },
      { name: "title", selector: { text: {} } },
      { name: "disable_animation", selector: { boolean: {} } },
      { name: "collapsed_sections", selector: { select: { multiple: true, options: SECTIONS.map(([value, label]) => ({ value, label })) } } },
      { name: "hidden_sections", selector: { select: { multiple: true, options: SECTIONS.map(([value, label]) => ({ value, label })) } } },
    ];
  }
}

if (!customElements.get("smart-grill-card")) {
  customElements.define("smart-grill-card", SmartGrillCard);
  customElements.define("smart-grill-mini-card", SmartGrillMiniCard);
  customElements.define("smart-grill-card-editor", SmartGrillCardEditor);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "smart-grill-card", name: "Smart Grill Manager", description: "Full card: grill, gauges, sensors, profile, graph, controls and notifications for one smoker." });
  window.customCards.push({ type: "smart-grill-mini-card", name: "Smart Grill Manager (minimal)", description: "Minimal card: gauges, status and Start, Stop and Reset buttons for one smoker." });
}
