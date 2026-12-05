// Live state (from /ws/gui) and read-API helpers.
import { prefs } from "./core.js?v=1.2.1";

export const STATION_IDS = Array.from({ length: 16 }, (_, i) => i + 1);

export const live = {
  ws: "connecting",      // connecting | connected | disconnected  (browser <-> PC)
  last: null,            // last live_state payload
  lastAt: 0,             // PC time the last live_state arrived
  messages: 0,
  device: null,          // /api/device/status snapshot (ESP32 <-> PC link)
};

const subs = new Set();
export function onLive(fn) { subs.add(fn); return () => subs.delete(fn); }
function emit() { subs.forEach(fn => { try { fn(live); } catch (e) { console.error(e); } }); }

export function isStale() {
  return !live.lastAt || Date.now() - live.lastAt > prefs.staleSec * 1000;
}

// Combined link state shown everywhere in the console. Before this fix the
// console only knew whether ITS OWN socket to the PC was open, so it showed
// "connected" while the ESP32 was actually offline.
export function linkState() {
  if (live.ws !== "connected") return live.ws;
  if (live.device && !live.device.connected) return "nodevice";
  return isStale() ? "stale" : "connected";
}

async function pollDevice() {
  try {
    const r = await fetch("/api/device/status", { cache: "no-store" });
    if (r.ok) { live.device = await r.json(); emit(); }
  } catch { /* server unreachable: live.ws reports it */ }
}
pollDevice();
setInterval(pollDevice, 3000);

export function stationLive(id) {
  const s = live.last?.stations?.find(x => Number(x.station_id) === id);
  return s || null;
}

export function hasSharedTemperatureSensors() {
  const shared = live.last?.shared_temperatures;
  return !!shared && typeof shared.upper === "object" && shared.upper !== null
    && typeof shared.lower === "object" && shared.lower !== null;
}

export function sharedTemperatureForSide(side) {
  if (side !== "upper" && side !== "lower") return null;
  const current = live.last?.shared_temperatures?.[side];
  if (current && typeof current === "object") return current;

  // Legacy v1.1.1 exposed one temperature reading per station/nozzle.
  // Keep the new two-sensor UI while presenting a transparent side average
  // until the device starts sending the v1.2.0 shared_temperatures object.
  const nozzleId = side === "upper" ? 1 : 2;
  const records = (Array.isArray(live.last?.stations) ? live.last.stations : [])
    .map(station => (station.nozzles || []).find(n => Number(n.nozzle_id) === nozzleId))
    .filter(Boolean);
  const readings = records
    .filter(record => record.converted_temperature != null && Number.isFinite(Number(record.converted_temperature)))
    .map(record => Number(record.converted_temperature));
  const voltages = records
    .filter(record => record.raw_temperature_voltage != null && Number.isFinite(Number(record.raw_temperature_voltage)))
    .map(record => Number(record.raw_temperature_voltage));
  const average = values => values.length
    ? values.reduce((sum, value) => sum + value, 0) / values.length
    : null;
  const channelState = records.some(record => record.channel_state === "out_of_range")
    ? "out_of_range"
    : readings.length
      ? "valid"
      : records.length && records.every(record => record.channel_state === "unconfigured")
        ? "unconfigured" : "offline";

  return {
    channel_state: channelState,
    converted_temperature: average(readings),
    raw_temperature_voltage: average(voltages),
    temperature_avg: average(readings),
    temperature_min: readings.length ? Math.min(...readings) : null,
    temperature_max: readings.length ? Math.max(...readings) : null,
    legacy_fallback: true,
    source_station_count: records.length,
    valid_station_count: readings.length,
  };
}

export function stationState(id) {
  const s = stationLive(id);
  if (!s || isStale()) return "offline";
  const ns = Array.isArray(s.nozzles) ? s.nozzles : [];
  if (!ns.length) return "offline";

  const nozzleStates = ns.map(n => n.channel_state);
  const states = [...nozzleStates];
  if (hasSharedTemperatureSensors()) {
    const shared = live.last.shared_temperatures;
    states.push(shared.upper.channel_state, shared.lower.channel_state);
  }
  if (states.includes("out_of_range")) return "attention";
  if (nozzleStates.every(state => state === "unconfigured")) return "unconfigured";
  return "healthy";
}

let reconnectMs = 1000;
export function connectLive() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  let sock;
  try { sock = new WebSocket(`${proto}://${location.host}/ws/gui`); }
  catch { live.ws = "disconnected"; emit(); return; }
  live.ws = "connecting"; emit();
  sock.onopen = () => { live.ws = "connected"; reconnectMs = 1000; emit(); };
  sock.onmessage = ev => {
    try {
      const m = JSON.parse(ev.data);
      if (m.type === "live_state") {
        live.last = m.payload || m;
        live.lastAt = Date.now();
        live.messages += 1;
        emit();
      }
    } catch { /* ignore malformed frame */ }
  };
  sock.onclose = () => {
    live.ws = "disconnected"; emit();
    setTimeout(connectLive, reconnectMs);
    reconnectMs = Math.min(reconnectMs * 2, 15000);
  };
}

// Re-render "stale" transitions even when no frame arrives.
setInterval(emit, 2000);

async function getJSON(url) {
  const r = await fetch(url, { cache: "no-store" });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}

export function windowQS(since, until) {
  return `since=${Math.round(since)}&until=${Math.round(until)}`;
}

export const api = {
  health: () => getJSON("/health"),
  device: () => getJSON("/api/device/status"),
  overview: (since, until) => getJSON(`/api/stations/overview?${windowQS(since, until)}`),
  history: (id, since, until) => getJSON(`/api/stations/${id}/history?${windowQS(since, until)}`),
  events: (since, until, types) =>
    getJSON(`/api/events?${windowQS(since, until)}${types?.length ? `&types=${types.join(",")}` : ""}&limit=2000`),
  summary: (since, until) => getJSON(`/api/summary?${windowQS(since, until)}`),
  exportJSON: () => getJSON("/api/export/json"),
};
