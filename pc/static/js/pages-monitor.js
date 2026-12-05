// Dashboard and Station pages.
import { prefs, t, h, num, int, pad2, fmtTime, fmtDateTime, fmtDuration, ago, stationName, esc, download } from "./core.js?v=1.2.1";
import { icon } from "./icons.js?v=1.2.1";
import { api, live, onLive, isStale, linkState, stationLive, stationState, STATION_IDS } from "./store.js?v=1.2.1";
import { sparkline } from "./chart.js?v=1.2.1";
import { historyPanel, liveDetail, sharedTemperaturePanel, makeRange, resolveRange, statePill, cssVar } from "./components.js?v=1.2.1";

let selected = Number(sessionStorage.getItem("toughening.selected")) || 1;
function select(id) { selected = id; sessionStorage.setItem("toughening.selected", String(id)); }

// --------------------------------------------------------- status rail
function railHTML() {
  const p = live.last;
  const reporting = STATION_IDS.filter(id => stationState(id) !== "offline").length;
  const link = linkState();
  const linkTxt = t(`conn.${link}`);
  const alarm = p?.alarm_state || null, warn = p?.warning_state || null;
  const cell = (cls, ic, label, value, sub = "") =>
    `<div class="rail-cell ${cls}"><span class="rail-ic">${icon(ic, 18)}</span><div><span>${esc(label)}</span><b>${value}</b>${sub ? `<small>${sub}</small>` : ""}</div></div>`;
  return [
    cell(`link-${link}`, "link", t("kpi.link"), esc(linkTxt), live.lastAt ? esc(ago(live.lastAt)) : ""),
    cell("reporting", "layers", t("kpi.reporting"), `${int(reporting)}<small> / ${int(16)}</small>`),
    cell((p?.invalid_channel_count_now || 0) > 0 ? "warn" : "", "activity", t("kpi.invalid"), int(p ? p.invalid_channel_count_now ?? 0 : null)),
    cell(alarm === "active" ? "danger" : "", "alert", t("kpi.alarm"), esc(alarm ? t(`state.${alarm}`) : "—")),
    cell(warn === "active" ? "warn" : "", "events", t("kpi.warning"), esc(warn ? t(`state.${warn}`) : "—")),
    cell(p?.data_loss_pending ? "warn" : "", "database", t("kpi.dataloss"), esc(p ? (p.data_loss_pending ? t("state.pending") : t("state.none")) : "—")),
    cell("clock", "calendar", t("kpi.updated"), esc(live.lastAt ? fmtTime(live.lastAt) : "—")),
  ].join("");
}

// ------------------------------------------------------- station card
function cardHTML(id, ov) {
  const st = stationState(id);
  const s = stationLive(id);
  const nz = n => (s?.nozzles || []).find(z => Number(z.nozzle_id) === n);
  const row = n => {
    const z = nz(n);
    const label = t(n === 1 ? "nozzle.upper" : "nozzle.lower");
    const pressure = `<span class="sc-p">${num(z?.converted_pressure, 2)}<small>${esc(prefs.pUnit)}</small></span>`;
    return `<div class="sc-row pressure-only${n === 2 ? " minor" : ""}"><span class="sc-n">${esc(label)}</span>${pressure}</div>`;
  };
  const sparkPoints = Array.isArray(ov?.spark) ? ov.spark : [];
  const spark = prefs.spark && sparkPoints.length > 1
    ? `<div class="sc-spark">${sparkline(sparkPoints.map(x => x.p), { color: cssVar("--accent") })}</div>`
    : "";
  const hasCycleData = Number(ov?.cycle_count) > 0
    || (ov?.last_cycle_ms != null && Number.isFinite(Number(ov.last_cycle_ms)));
  const foot = hasCycleData
    ? `<div class="sc-foot"><span>${icon("layers", 13)} ${int(ov?.cycle_count ?? 0)} ${esc(t("stat.cycles"))}</span><span>${ov?.last_cycle_ms ? esc(ago(ov.last_cycle_ms)) : "—"}</span></div>`
    : "";
  return `<button class="station-card st-${st}${id === selected ? " selected" : ""}" data-id="${id}" aria-pressed="${id === selected}">
    <span class="sc-edge"></span>
    <div class="sc-top"><span class="sc-no">${pad2(id)}</span>${statePill(st)}</div>
    <div class="sc-name">${esc(stationName(id))}</div>
    <div class="sc-vals">${row(1)}${prefs.secondNozzle ? row(2) : ""}</div>
    ${spark}
    ${foot}
  </button>`;
}

export function dashboardPage(root) {
  const range = makeRange();
  let overview = null;
  root.innerHTML = `
    <section class="rail" id="rail"></section>
    <div id="shared-temperatures"></div>
    <section class="block">
      <div class="block-head"><div><p class="eyebrow">${esc(t("line.hint"))}</p><h2>${esc(t("grid.title"))}</h2></div>
        <div class="legend-states">${["healthy", "attention", "unconfigured", "offline"].map(statePill).join("")}</div></div>
      <div class="station-grid cols-${prefs.columns}" id="grid"></div>
    </section>
    <section class="split">
      <div class="card history-card" id="history"></div>
      <aside class="card live-card" id="live-detail"></aside>
    </section>`;
  const rail = root.querySelector("#rail"), grid = root.querySelector("#grid"), detail = root.querySelector("#live-detail");
  const sharedTemps = root.querySelector("#shared-temperatures");
  const ovFor = id => overview?.stations?.find(s => s.station_id === id);

  function drawGrid() { grid.innerHTML = STATION_IDS.map(id => cardHTML(id, ovFor(id))).join(""); }
  function drawSharedTemperatures() { sharedTemps.innerHTML = sharedTemperaturePanel(); }
  function drawDetail() {
    detail.innerHTML = liveDetail(selected, { includeSharedTemps: false }) +
      `<a class="btn btn-ghost btn-block" href="#/stations/${selected}">${icon("external", 16)} ${esc(t("detail.open"))}</a>`;
  }
  grid.addEventListener("click", e => {
    const card = e.target.closest(".station-card"); if (!card) return;
    select(Number(card.dataset.id)); drawGrid(); drawDetail(); panel.update(selected);
  });

  async function loadOverview() {
    const w = resolveRange({ key: "12h" });
    try { overview = await api.overview(w.since, w.until); } catch { overview = null; }
    drawGrid();
  }

  const panel = historyPanel(root.querySelector("#history"), { stationId: selected, range, height: 330 });
  rail.innerHTML = railHTML(); drawSharedTemperatures(); drawGrid(); drawDetail(); loadOverview();
  const off = onLive(() => { rail.innerHTML = railHTML(); drawSharedTemperatures(); drawGrid(); drawDetail(); panel.syncState(); });
  const timer = setInterval(() => { loadOverview(); panel.refresh(); }, prefs.refreshSec * 1000);
  return () => { off(); clearInterval(timer); panel.destroy(); };
}

// --------------------------------------------------------- station page
export function stationPage(root, params) {
  if (params[0]) select(Math.min(16, Math.max(1, Number(params[0]) || 1)));
  const range = makeRange();
  let page = 0; const PER = 12; let points = [];
  root.innerHTML = `
    <div class="station-layout">
      <nav class="card station-list" id="list"></nav>
      <div class="station-main">
        <div class="card history-card" id="history"></div>
        <div class="split narrow">
          <div class="card" id="cycles"></div>
          <aside class="card live-card" id="live-detail"></aside>
        </div>
      </div>
    </div>`;
  const list = root.querySelector("#list"), cycles = root.querySelector("#cycles"), detail = root.querySelector("#live-detail");

  function drawList() {
    list.innerHTML = STATION_IDS.map(id => {
      const st = stationState(id);
      return `<a href="#/stations/${id}" class="sl-item st-${st}${id === selected ? " on" : ""}"><span class="sl-no">${pad2(id)}</span><span class="sl-name">${esc(stationName(id))}</span><i class="dot dot-${st}"></i></a>`;
    }).join("");
  }
  function drawCycles() {
    const rows = points.slice().reverse();
    const pages = Math.max(1, Math.ceil(rows.length / PER));
    page = Math.min(page, pages - 1);
    const slice = rows.slice(page * PER, page * PER + PER);
    const nz = (p, n) => (p.nozzles || []).find(z => Number(z.nozzle_id) === n) || {};
    cycles.innerHTML = `
      <div class="card-head"><div class="title-block"><p class="eyebrow">${esc(t("type.cycle_summary"))}</p><h3>${int(rows.length)} ${esc(t("stat.cycles"))}</h3></div>
        <button class="btn btn-ghost btn-sm" id="exp">${icon("download", 15)} ${esc(t("action.exportStation"))}</button></div>
      <div class="table-wrap"><table class="table">
        <thead><tr><th>${esc(t("table.time"))}</th><th>${esc(t("table.duration"))}</th><th>${esc(t("pressure"))} N01</th><th>${esc(t("temperature.upper"))}</th>${prefs.secondNozzle ? `<th>${esc(t("pressure"))} N02</th>` : ""}<th>${esc(t("temperature.lower"))}</th><th>${esc(t("table.faults"))}</th></tr></thead>
        <tbody>${slice.length ? slice.map(p => {
          const a = nz(p, 1), b = nz(p, 2), temps = p.shared_temperatures || {};
          const upper = temps.upper || a, lower = temps.lower || b;
          const pressureCell = z => `<td class="num">${num(z.pressure_avg, 2)}<small>${num(z.pressure_min, 2)}–${num(z.pressure_max, 2)}</small></td>`;
          const temperatureCell = z => `<td class="num">${num(z.temperature_avg, 1)}<small>${num(z.temperature_min, 1)}–${num(z.temperature_max, 1)}</small></td>`;
          return `<tr><td>${esc(fmtDateTime(p.t))}</td><td class="num">${esc(fmtDuration(p.duration_ms))}</td>${pressureCell(a)}${temperatureCell(upper)}${prefs.secondNozzle ? pressureCell(b) : ""}${temperatureCell(lower)}<td class="num">${p.faulted_channel_count ? `<span class="pill pill-attention"><i></i>${int(p.faulted_channel_count)}</span>` : int(0)}</td></tr>`;
        }).join("") : `<tr><td colspan="${prefs.secondNozzle ? 7 : 6}" class="empty">${esc(t("table.empty"))}</td></tr>`}</tbody></table></div>
      <div class="pager"><button class="btn btn-ghost btn-sm" id="prev" ${page === 0 ? "disabled" : ""}>${esc(t("action.prev"))}</button><span>${int(page + 1)} / ${int(pages)}</span><button class="btn btn-ghost btn-sm" id="next" ${page >= pages - 1 ? "disabled" : ""}>${esc(t("action.next"))}</button></div>`;
    cycles.querySelector("#prev").onclick = () => { page--; drawCycles(); };
    cycles.querySelector("#next").onclick = () => { page++; drawCycles(); };
    cycles.querySelector("#exp").onclick = () => {
      const head = ["time_ms", "time_source", "duration_ms", "faulted_channel_count", "pressure_upper_avg", "pressure_upper_min", "pressure_upper_max", "pressure_lower_avg", "pressure_lower_min", "pressure_lower_max", "temperature_upper_avg", "temperature_upper_min", "temperature_upper_max", "temperature_lower_avg", "temperature_lower_min", "temperature_lower_max"];
      const lines = [head.join(",")];
      points.forEach(p => {
        const a = nz(p, 1), b = nz(p, 2), temps = p.shared_temperatures || {};
        const upper = temps.upper || a, lower = temps.lower || b;
        lines.push([p.t, p.time_source, p.duration_ms ?? "", p.faulted_channel_count ?? "",
          a.pressure_avg ?? "", a.pressure_min ?? "", a.pressure_max ?? "",
          b.pressure_avg ?? "", b.pressure_min ?? "", b.pressure_max ?? "",
          upper.temperature_avg ?? "", upper.temperature_min ?? "", upper.temperature_max ?? "",
          lower.temperature_avg ?? "", lower.temperature_min ?? "", lower.temperature_max ?? ""].join(","));
      });
      download(`station-${pad2(selected).replace(/[۰-۹]/g, d => "۰۱۲۳۴۵۶۷۸۹".indexOf(d))}-history.csv`, "\uFEFF" + lines.join("\n"), "text/csv");
    };
  }
  function drawDetail() { detail.innerHTML = liveDetail(selected); }

  const panel = historyPanel(root.querySelector("#history"), {
    stationId: selected, range, height: 380,
    onData: d => { points = d?.points || []; drawCycles(); },
  });
  drawList(); drawDetail(); drawCycles();
  const off = onLive(() => { drawList(); drawDetail(); panel.syncState(); });
  const timer = setInterval(() => panel.refresh(), prefs.refreshSec * 1000);
  return () => { off(); clearInterval(timer); panel.destroy(); };
}
