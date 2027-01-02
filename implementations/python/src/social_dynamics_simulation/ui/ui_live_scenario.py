"""Small browser client for the local runtime-control API.

The page contains presentation logic only. Every mutation is sent to the
loopback API and the display is rebuilt from the runtime's returned snapshot.
"""

from __future__ import annotations


def render_live_scenario_app() -> str:
    """Return a self-contained, same-origin browser client."""
    return r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Social Dynamics Simulation — live scenario controls</title>
<style>
:root { color-scheme: light dark; font-family: system-ui, sans-serif; }
body { max-width: 1180px; margin: 0 auto; padding: 1rem; }
header, section { margin-bottom: 1rem; }
.toolbar, .controls { display: flex; flex-wrap: wrap; gap: .65rem; align-items: center; }
button, input, select { font: inherit; }
button { padding: .35rem .7rem; }
button:disabled { opacity: .5; cursor: not-allowed; }
#status { font-weight: 650; }
#message { min-height: 1.5em; }
.layout { display: grid; grid-template-columns: minmax(0, 2fr) minmax(260px, 1fr); gap: 1rem; }
.panel { border: 1px solid #8888; border-radius: .5rem; padding: .8rem; min-width: 0; }
#grid { display: grid; gap: 2px; overflow: auto; }
.cell { min-width: 0; aspect-ratio: 1; border: 1px solid #8888; padding: 2px; font-size: .72rem; cursor: pointer; }
.cell[aria-pressed="true"] { outline: 3px solid currentColor; outline-offset: -3px; }
.cell.no-data { background: repeating-linear-gradient(135deg, #8884 0 4px, transparent 4px 8px); }
dl { display: grid; grid-template-columns: 1fr auto; gap: .35rem .8rem; }
dt { opacity: .8; } dd { margin: 0; text-align: right; font-variant-numeric: tabular-nums; }
ol, ul { padding-left: 1.4rem; }
li { margin: .3rem 0; }
.muted { opacity: .75; }
@media (max-width: 760px) { .layout { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<header>
<h1>Terrain and environment simulator</h1>
<p class="muted">Live controls submit commands to the local simulation runtime. The runtime is the sole authority for state and time.</p>
<p id="status" aria-live="polite">No run created</p>
<p id="tick">Tick boundary: —</p>
<p id="run-id" class="muted"></p>
<p id="message" role="status" aria-live="polite">Create a demo run to begin.</p>
</header>
<div class="toolbar" aria-label="Scenario selection">
<label for="scenario">Scenario</label>
<select id="scenario">
<option value="valley_storm">Valley and storm</option>
<option value="river_floodplain">Rainfall → river → floodplain</option>
<option value="spatial_soil">Spatial soil properties</option>
</select>
<div id="runoff-options">
<label><input id="route-runoff" type="checkbox"> Enable D8 surface-runoff routing</label>
<label><input id="boundary-outlets" type="checkbox" disabled> Treat boundary cells as runoff outlets</label>
<p class="muted">These options apply to the valley and spatial-soil scenarios. The river/floodplain scenario uses its channel and floodplain coupling instead.</p>
</div>
<label for="storm-composition-policy">Overlapping storm rainfall</label>
<select id="storm-composition-policy">
<option value="additive">Add rainfall fields</option>
<option value="maximum">Use cell-wise maximum</option>
</select>
<span class="muted">This is a forcing-composition rule, not a model of physical storm interaction.</span>
<p class="muted">Spatial soil properties uses two contrasting illustrative soil zones. Infiltration capacity is millimetres per model tick interval; soil-water capacity is millimetres of stored water depth. Select either layer to inspect the configured values at each cell, then advance the storm to see their effects.</p>
</div>
<section class="panel" aria-label="Environmental event authoring">
<h2>Environmental events</h2>
<p class="muted">Build a mixed event plan using the registered handlers below. Events may share a tick; their displayed order is the dispatch order. Unsupported hazard families are not offered as runnable events.</p>
<div class="event-builder">
<div><label for="event-type">Event</label><select id="event-type">
<option value="storm_start">Start storm lifecycle</option>
<option value="storm_intensity">Change storm intensity</option>
<option value="storm_track">Update storm track (grid coordinates)</option>
<option value="rainfall">Uniform rainfall pulse</option>
<option value="spatial_rainfall">Spatial rainfall pulse (grid)</option>
<option value="drought_start">Start drought forcing</option>
<option value="drought_intensity">Change drought forcing</option>
<option value="drought_end">End drought forcing</option>
<option value="storm_end">End storm lifecycle</option>
</select></div>
<div><label for="event-id">Event ID</label><input id="event-id" type="text" maxlength="128" value="event-1"></div>
<div><label for="event-tick">Tick</label><input id="event-tick" type="number" min="0" step="1" value="0"></div>
<div class="event-field" id="field-storm-identity"><label for="event-storm-id">Storm ID</label><input id="event-storm-id" type="text" maxlength="128" value="demo-storm"><p class="muted">Events with the same storm ID belong to one independent storm lifecycle and track.</p></div>
<div class="event-field" id="field-storm-initial">
<label for="storm-centre-row">Initial centre row (grid cells)</label><input id="storm-centre-row" type="number" step="any" value="4">
<label for="storm-centre-column">Initial centre column (grid cells)</label><input id="storm-centre-column" type="number" step="any" value="5">
<label for="storm-radius">Initial radius (cells)</label><input id="storm-radius" type="number" min="0.000001" step="any" value="3">
<label for="storm-peak-rainfall">Peak rainfall (mm/tick)</label><input id="storm-peak-rainfall" type="number" min="0" step="any" value="8">
<label for="storm-row-velocity">Initial row velocity (cells/tick)</label><input id="storm-row-velocity" type="number" step="any" value="0">
<label for="storm-column-velocity">Initial column velocity (cells/tick)</label><input id="storm-column-velocity" type="number" step="any" value="0.5">
<label for="storm-initial-intensity">Initial intensity multiplier</label><input id="storm-initial-intensity" type="number" min="0" step="any" value="1">
</div>
<div class="event-field" id="field-intensity"><label for="event-intensity">Intensity multiplier</label><input id="event-intensity" type="number" min="0" step="any" value="1.5"></div>
<div class="event-field" id="field-track">
<label for="track-row">Centre row (grid cells)</label><input id="track-row" type="number" step="any" value="0">
<label for="track-column">Centre column (grid cells)</label><input id="track-column" type="number" step="any" value="0">
<label for="track-row-velocity">Row velocity (cells/tick)</label><input id="track-row-velocity" type="number" step="any" value="0">
<label for="track-column-velocity">Column velocity (cells/tick)</label><input id="track-column-velocity" type="number" step="any" value="0">
<p class="muted">These are model-grid cell coordinates, not latitude/longitude. Geographic tracks require an explicit CRS/grid transformation first.</p>
</div>
<div class="event-field" id="field-rainfall"><label for="event-rainfall">Rainfall (mm/tick)</label><input id="event-rainfall" type="number" min="0" step="any" value="8"></div>
<div class="event-field" id="field-spatial-rainfall"><label for="event-rainfall-grid">Rainfall grid (JSON; mm/tick; null = no data)</label><textarea id="event-rainfall-grid" rows="3" placeholder="[[0, 2.5], [null, 5]]"></textarea><p class="muted">The grid must exactly match the selected demo-world dimensions and no-data mask.</p></div>
<div class="event-field" id="field-drought"><label for="drought-precipitation-multiplier">Precipitation multiplier (0–1)</label><input id="drought-precipitation-multiplier" type="number" min="0" max="1" step="any" value="0.2"><label for="drought-et-demand">Evapotranspiration demand (mm/tick)</label><input id="drought-et-demand" type="number" min="0" step="any" value="2"><p class="muted">Prescribed drought forcing scales the existing storm-rainfall field and applies uniform soil-water evapotranspiration demand. It is not a drought index or observed drought reconstruction.</p></div>
</div>
<div class="toolbar"><button id="add-event" type="button">Add event to plan</button><button id="cancel-event-edit" type="button" hidden>Cancel edit</button><button id="clear-events" type="button">Clear event plan</button><label for="scenario-template">Scenario template</label><select id="scenario-template"><option value="compound">Two storms + drought + rainfall</option><option value="single">Single-storm control</option><option value="overlap">Two overlapping storms</option><option value="sequential">Two sequential storms</option></select><button id="load-scenario-template" type="button">Load template</button><button id="load-interaction-example" type="button">Load mixed-event example</button></div>
<p class="muted">The example combines two independently tracked storms, a prescribed drought interval and additional rainfall. It demonstrates event/process composition, not atmospheric interaction between storms.</p>
<p id="event-builder-status" class="muted" role="status" aria-live="polite">No custom events added. The built-in scenario will be used unless you add events.</p>
<div class="event-diagnostics" aria-label="Scenario interaction analysis"><strong>Scenario interaction checks</strong><ul id="event-plan-diagnostics"><li>Add events to inspect lifecycle and overlap relationships.</li></ul></div>
<div id="event-plan-timeline" class="event-timeline" role="list" aria-label="Configured event timeline"></div>
<ol id="event-plan-list" aria-label="Configured event plan"></ol>
<details><summary>Advanced: inspect or edit event-plan JSON</summary>
<label for="event-plan">Event-plan JSON</label><textarea id="event-plan" rows="7" style="display:block;width:100%;font-family:monospace" placeholder="The structured event builder will populate this JSON. You may also edit it directly."></textarea>
<p class="muted">Registered handlers: storm_lifecycle, storm_track_update, rainfall_pulse, spatial_rainfall_pulse and drought_lifecycle. Storms are independently identified by storm ID. Overlapping rainfall fields use the backend's explicitly selected composition policy; this is a forcing rule, not a physical storm-interaction model. Drought forcing currently supports one prescribed interval per run; it is not index-derived or empirically validated.</p>
</details>
<style>
.event-builder{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:.75rem;align-items:start}
.event-builder label{display:block;margin:.25rem 0;font-weight:600}
.event-builder input,.event-builder select,.event-builder textarea{box-sizing:border-box;width:100%;max-width:100%;font:inherit}
.event-field{border-left:2px solid #8888;padding-left:.6rem}
#event-plan-list li{margin:.5rem 0}
#event-plan-list button{margin-left:.4rem}
.event-timeline{display:flex;gap:.6rem;overflow-x:auto;padding:.6rem 0}
.event-tick-group{min-width:150px;max-width:240px;border:1px solid #8888;border-radius:.4rem;padding:.5rem}
.event-tick-group h3{font-size:.95rem;margin:.1rem 0 .4rem}
.event-tick-group ol{margin:.2rem 0;padding-left:1.3rem}
.event-tick-group li{overflow-wrap:anywhere}
.event-diagnostics{border:1px solid #8888;border-radius:.4rem;padding:.55rem;margin:.5rem 0}
.event-diagnostics ul{margin:.35rem 0;padding-left:1.3rem}
.event-diagnostics li{margin:.2rem 0}
.event-diagnostics .warning{font-weight:600}
#compare-table{width:100%;border-collapse:collapse;margin-top:.5rem}
#process-summary-table{width:100%;border-collapse:collapse;margin:.5rem 0}
#compare-table th,#compare-table td{text-align:left;padding:.45rem;border-bottom:1px solid #8885;font-variant-numeric:tabular-nums}
#process-summary-table th,#process-summary-table td{text-align:left;padding:.45rem;border-bottom:1px solid #8885;font-variant-numeric:tabular-nums}
#compare-table td:not(:first-child),#compare-table th:not(:first-child){text-align:right}
.cell{position:relative}
.cell.event-track-preview{outline:2px dashed currentColor;outline-offset:-3px}
.cell.event-track-preview::after{content:attr(data-track-label);position:absolute;right:1px;top:1px;font-size:.6rem;font-weight:700;background:Canvas;color:CanvasText;border:1px solid currentColor;border-radius:2px;padding:0 2px}
</style>
</section>
<div class="toolbar" aria-label="Retained simulation runs">
<label for="run-select">Select retained run</label>
<select id="run-select" disabled><option value="">No runs available</option></select>
<button id="refresh-runs" type="button">Refresh run list</button>
</div>
<section class="panel" aria-label="Compare retained runs">
<h2>Compare retained runs</h2>
<p class="muted">Compare the latest recorded water-process diagnostics from two retained runs. This is a read-only comparison; it does not change either simulation.</p>
<div class="toolbar">
<label for="compare-run-a">Run A</label><select id="compare-run-a" disabled></select>
<label for="compare-run-b">Run B</label><select id="compare-run-b" disabled></select>
<button id="compare-runs" type="button" disabled>Compare runs</button>
</div>
<p id="compare-status" class="muted" role="status" aria-live="polite">Create at least two runs to compare them.</p>
<div style="overflow-x:auto">
<table id="compare-table" hidden>
<thead><tr><th>Measure</th><th>Run A</th><th>Run B</th><th>B − A</th></tr></thead>
<tbody id="compare-results"></tbody>
</table>
</div>
</section>
<section class="panel controls" aria-label="Runtime controls">
<button id="create" type="button">Create demo run</button>
<button id="start" type="button" disabled>Start</button>
<button id="pause" type="button" disabled>Pause</button>
<button id="resume" type="button" disabled>Resume</button>
<label for="target-tick">Advance to exclusive tick boundary</label>
<input id="target-tick" type="number" min="0" max="500" step="1" value="1" style="width:6rem" disabled>
<button id="advance" type="button" disabled>Advance</button>
<button id="stop" type="button" disabled>Stop</button>
<button id="refresh" type="button" disabled>Refresh</button>
</section>
<div class="toolbar">
<label for="layer">Visible environmental layer</label>
<select id="layer" disabled></select>
<span id="layer-meta" class="muted"></span>
</div>
<main class="layout">
<section aria-label="Terrain grid">
<div id="grid" role="group" aria-label="Select a grid cell"></div>
</section>
<aside class="panel" aria-live="polite">
<h2>Selected cell</h2>
<p id="cell-position">Create a run and choose a cell.</p>
<dl id="readings"></dl>
<h3>Geographic features</h3>
<ul id="features"></ul>
</aside>
</main>
<section class="panel" aria-live="polite">
<h2>Storm and water conditions</h2>
<p id="conditions-tick" class="muted">No completed environmental interval observed yet.</p>
<dl id="conditions"></dl>
<p class="muted">Values are reported by the runtime. Cell-depth sums are not water volumes; the interval tick is distinct from the current exclusive run boundary.</p>
</section>
<section class="panel" aria-label="Scenario process composition">
<h2>Scenario process composition</h2>
<p id="process-composition-meta" class="muted">Create a run to inspect its declared process dependencies.</p>
<ol id="process-composition-list"></ol>
</section>
<section class="panel">
<h2>Runtime event timeline</h2>
<p class="muted">Discrete events are separate from recurring process observations. All entries carry runtime ticks.</p>
<h3>Events</h3>
<ol id="events"></ol>
<h3>Observed process activity</h3>
<p class="muted">Summary of process observations in the currently loaded history window; absence here does not prove a process is disabled.</p>
<div style="overflow-x:auto"><table id="process-summary-table"><thead><tr><th>Process</th><th>Observations</th><th>Tick span</th></tr></thead><tbody id="process-summary"></tbody></table></div>
<ul id="processes"></ul>
<p id="history-status" class="muted" aria-live="polite"></p>
<button id="load-older" type="button" hidden disabled>Load older history</button>
</section>
<script>
"use strict";
const byId = id => document.getElementById(id);
let currentView = null;
let selectedCell = [0, 0];
let selectedLayer = null;
let historyRecords = [];
let historyCursor = null;
let loadingHistory = false;
function requestId() {
  if (window.crypto && typeof window.crypto.randomUUID === "function") return window.crypto.randomUUID();
  return "req-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2);
}
async function api(path, method = "GET", payload = null) {
  const options = { method, cache: "no-store", credentials: "same-origin", headers: {} };
  if (payload !== null) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(payload);
  }
  const response = await fetch(path, options);
  const body = await response.json();
  if (!response.ok) {
    if (body.view) render(body.view);
    throw new Error(body.message || body.error || ("HTTP " + response.status));
  }
  return body;
}
function commandPayload(command, extra = {}) {
  return {
    request_id: requestId(),
    command,
    expected_tick: currentView.run.tick,
    expected_revision: currentView.run.revision,
    ...extra
  };
}
function setMessage(message) { byId("message").textContent = message; }
function currentRaster() {
  if (!currentView) return null;
  return currentView.environment.rasters.find(item => item.layer_id === selectedLayer) ||
    currentView.environment.rasters[0];
}
function addText(parent, tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  parent.append(node);
  return node;
}
function showCell(row, column) {
  selectedCell = [row, column];
  const env = currentView.environment;
  const world = env.world;
  byId("cell-position").textContent =
    "Row " + row + ", column " + column + " · centre (" +
    (world.origin_x_m + (column + .5) * world.cell_size_m) + " m, " +
    (world.origin_y_m + (row + .5) * world.cell_size_m) + " m) · tick " + env.tick;
  const readings = byId("readings");
  readings.replaceChildren();
  for (const raster of env.rasters) {
    const value = raster.values[row][column];
    addText(readings, "dt", raster.semantic + " (" + raster.unit + ")");
    addText(readings, "dd", value === null ? "No data" : String(value));
  }
  const features = byId("features");
  features.replaceChildren();
  const found = world.features.filter(feature =>
    feature.cells.some(cell => cell[0] === row && cell[1] === column));
  for (const feature of found) addText(features, "li", feature.feature_type + ": " + feature.feature_id);
  if (!found.length) addText(features, "li", "None");
  for (const button of byId("grid").querySelectorAll("button")) {
    button.setAttribute("aria-pressed",
      String(Number(button.dataset.row) === row && Number(button.dataset.column) === column));
  }
}
function renderGrid() {
  const env = currentView.environment;
  const world = env.world;
  const raster = currentRaster();
  if (!raster) return;
  const grid = byId("grid");
  grid.style.gridTemplateColumns = "repeat(" + world.columns + ", minmax(28px, 1fr))";
  grid.replaceChildren();
  byId("layer-meta").textContent = raster.semantic + " · " + raster.unit + " · tick " + env.tick;
  const plannedTracks = new Map();
  try {
    const plan = JSON.parse(byId("event-plan").value || "[]");
    if (Array.isArray(plan)) plan.filter(event => event.event_type === "storm_track_update").forEach((event, index) => {
      const payload = event.payload || {};
      const row = Math.round(payload.centre_row);
      const column = Math.round(payload.centre_column);
      if (Number.isInteger(row) && Number.isInteger(column) && row >= 0 && row < world.rows && column >= 0 && column < world.columns) {
        const key = row + "," + column;
        if (!plannedTracks.has(key)) plannedTracks.set(key, []);
        plannedTracks.get(key).push(payload.storm_id || ("Storm " + (index + 1)));
      }
    });
  } catch { /* The runtime/API reports malformed advanced JSON on submission. */ }
  for (let row = 0; row < world.rows; row++) {
    for (let column = 0; column < world.columns; column++) {
      const value = raster.values[row][column];
      const button = document.createElement("button");
      button.type = "button";
      const trackLabels = plannedTracks.get(row + "," + column) || [];
      button.className = "cell" + (value === null ? " no-data" : "") + (trackLabels.length ? " event-track-preview" : "");
      if (trackLabels.length) {
        button.dataset.trackLabel = trackLabels.join("·");
        button.title = "Row " + row + ", column " + column + " · planned storm track " + trackLabels.join(", ");
      } else button.title = "Row " + row + ", column " + column;
      button.textContent = value === null ? "—" : String(value);
      button.dataset.row = row;
      button.dataset.column = column;
      button.addEventListener("click", () => showCell(row, column));
      grid.append(button);
    }
  }
  selectedCell[0] = Math.min(selectedCell[0], world.rows - 1);
  selectedCell[1] = Math.min(selectedCell[1], world.columns - 1);
  showCell(selectedCell[0], selectedCell[1]);
}
function renderProcessComposition() {
  const target = byId("process-composition-list");
  target.replaceChildren();
  const composition = currentView && currentView.process_composition;
  if (!composition || !Array.isArray(composition.components)) {
    byId("process-composition-meta").textContent =
      "Process composition metadata is unavailable for this run.";
    return;
  }
  byId("process-composition-meta").textContent =
    "Declared process plan · SHA-256 " + composition.fingerprint;
  for (const component of composition.components) {
    const item = document.createElement("li");
    const dependencies = component.dependencies && component.dependencies.length
      ? component.dependencies.join(", ") : "None";
    const activeUntil = component.active_until_tick === null
      ? "run end" : String(component.active_until_tick);
    const activeNow = currentView.run.tick >= component.active_from_tick &&
      (component.active_until_tick === null ||
        currentView.run.tick < component.active_until_tick);
    item.textContent = component.component_id + " · version " +
      component.version + " · stage " + component.stage +
      " · depends on: " + dependencies +
      " · active ticks [" + component.active_from_tick + ", " +
      activeUntil + ") · " + (activeNow ? "active at current tick" : "inactive at current tick");
    target.append(item);
  }
}
function renderProcessSummary() {
  const body = byId("process-summary");
  body.replaceChildren();
  const summary = new Map();
  for (const record of historyRecords) {
    if (record.kind !== "process") continue;
    const item = record.observation;
    const id = item.process_id || item.process_name || "unknown-process";
    if (!summary.has(id)) {
      summary.set(id, {
        name: item.process_name || id,
        count: 0,
        first: item.tick,
        last: item.tick
      });
    }
    const entry = summary.get(id);
    entry.count += 1;
    entry.first = Math.min(entry.first, item.tick);
    entry.last = Math.max(entry.last, item.tick);
  }
  if (!summary.size) {
    const row = document.createElement("tr");
    const empty = addText(
      row,
      "td",
      "No process observations in the loaded history window."
    );
    empty.colSpan = 3;
    body.append(row);
    return;
  }
  for (const [id, item] of summary) {
    const row = document.createElement("tr");
    addText(row, "th", item.name + " (" + id + ")");
    addText(row, "td", String(item.count));
    addText(row, "td", item.first === item.last
      ? String(item.first) : item.first + "–" + item.last);
    body.append(row);
  }
}
function renderHistory() {
  const events = byId("events");
  const processes = byId("processes");
  events.replaceChildren();
  processes.replaceChildren();
  renderProcessSummary();
  for (const record of historyRecords) {
    const item = record.observation;
    const label = "Tick " + item.tick + " · " + item.label;
    if (record.kind === "event") {
      const detail = addText(events, "li", label);
      if (item.event_type) detail.title = item.event_type;
    } else {
      const detail = document.createElement("li");
      const disclosure = document.createElement("details");
      const summary = addText(disclosure, "summary", label);
      summary.title = item.process_name || item.process_id || "Process observation";
      const metadata = addText(
        disclosure,
        "p",
        (item.process_name || item.process_id || "Process") +
          " · observation sequence " + record.sequence
      );
      metadata.className = "muted";
      if (typeof item.diagnostics_json === "string" && item.diagnostics_json) {
        const pre = document.createElement("pre");
        try {
          pre.textContent = JSON.stringify(JSON.parse(item.diagnostics_json), null, 2);
        } catch {
          pre.textContent = "Diagnostics unavailable: malformed JSON.";
        }
        pre.style.maxHeight = "14rem";
        pre.style.overflow = "auto";
        pre.style.whiteSpace = "pre-wrap";
        disclosure.append(pre);
      }
      detail.append(disclosure);
      processes.append(detail);
    }
  }
  if (!events.childElementCount) addText(events, "li", "No events recorded yet.");
  if (!processes.childElementCount) addText(processes, "li", "No process observations recorded yet.");
  const loadOlder = byId("load-older");
  loadOlder.hidden = !historyCursor;
  loadOlder.disabled = !historyCursor || loadingHistory;
  byId("history-status").textContent = historyRecords.length +
    " records shown from a stable history snapshot" +
    (historyCursor ? " · older records available" : " · beginning reached");
}
function renderConditions() {
  const panel = byId("conditions");
  panel.replaceChildren();
  const latest = historyRecords.slice().reverse().find(record =>
    record.kind === "process" &&
    record.observation.process_id === "environmental-water-step"
  );
  if (!latest) {
    byId("conditions-tick").textContent =
      "No completed environmental interval has been observed yet.";
    addText(panel, "dt", "Storm and water diagnostics");
    addText(panel, "dd", "Unavailable");
    return;
  }

  const observation = latest.observation;
  let diagnostics;
  try {
    diagnostics = JSON.parse(observation.diagnostics_json);
    if (!diagnostics || typeof diagnostics !== "object" || Array.isArray(diagnostics)) {
      throw new Error("diagnostics must be an object");
    }
  } catch {
    byId("conditions-tick").textContent =
      "The latest environmental diagnostics could not be read.";
    addText(panel, "dt", "Diagnostics");
    addText(panel, "dd", "Unavailable or malformed");
    return;
  }

  byId("conditions-tick").textContent =
    "Latest completed environmental interval: [" + observation.tick + ", " +
    (observation.tick + 1) + ") · current exclusive run boundary: " +
    currentView.run.tick;

  const centre = value => value && Number.isFinite(value.row) &&
    Number.isFinite(value.column)
    ? "row " + value.row + ", column " + value.column
    : "Unavailable";
  const number = (value, unit = "") => typeof value === "number" &&
    Number.isFinite(value)
    ? String(Number(value.toFixed(4))) + (unit ? " " + unit : "")
    : "Unavailable";
  const rows = [
    ["Storm status", diagnostics.storm_active === true ? "Active" :
      diagnostics.storm_active === false ? "Inactive" : "Unavailable"],
    ["Storm intensity multiplier", number(diagnostics.storm_intensity_multiplier)],
    ["Storm centre before interval", centre(diagnostics.storm_centre_before)],
    ["Storm centre after interval", centre(diagnostics.storm_centre_after)],
    ["Rainfall input (cell-depth sum)", number(diagnostics.rainfall_input_mm, "mm")],
    ["Runoff cell-depth sum", number(diagnostics.runoff_cell_depth_sum_mm, "mm")],
    ["Evapotranspiration demand (cell-depth sum)",
      number(diagnostics.evapotranspiration_demand_mm, "mm")],
    ["Actual evapotranspiration (cell-depth sum)",
      number(diagnostics.actual_evapotranspiration_mm, "mm")],
    ["Deep percolation (cell-depth sum)",
      number(diagnostics.deep_percolation_mm, "mm")],
    ["Reported water-balance error", number(diagnostics.water_balance_error_mm, "mm")],
    ["D8 runoff routing", diagnostics.runoff_routing_enabled === true ? "Enabled" :
      diagnostics.runoff_routing_enabled === false ? "Disabled" : "Unavailable"]
  ];
  for (const [label, value] of rows) {
    addText(panel, "dt", label);
    addText(panel, "dd", value);
  }
}
function render(view) {
  currentView = view;
  renderProcessComposition();
  historyRecords = view.history.records.slice();
  historyCursor = view.history.next_cursor;
  loadingHistory = false;
  const run = view.run;
  byId("status").textContent = "Run status: " + run.state;
  byId("tick").textContent = "Authoritative exclusive tick boundary: " + run.tick;
  byId("run-id").textContent = "Run ID: " + run.run_id;
  const created = run.state === "created";
  const running = run.state === "running";
  const paused = run.state === "paused";
  const terminal = ["completed", "failed", "stopped"].includes(run.state);
  byId("start").disabled = !created;
  byId("pause").disabled = !running;
  byId("resume").disabled = !paused;
  byId("target-tick").disabled = !running;
  byId("advance").disabled = !running;
  byId("stop").disabled = !(created || running || paused);
  byId("refresh").disabled = false;
  byId("create").disabled = false;
  byId("layer").disabled = false;
  const target = byId("target-tick");
  target.min = String(run.tick);
  if (Number(target.value) < run.tick) target.value = String(run.tick + 1);
  const layerSelect = byId("layer");
  const ids = view.environment.rasters.map(item => item.layer_id);
  if (!ids.includes(selectedLayer)) selectedLayer = ids[0];
  layerSelect.replaceChildren();
  for (const layer of view.environment.rasters) {
    const option = document.createElement("option");
    option.value = layer.layer_id;
    option.textContent = layer.semantic + " (" + layer.unit + ")";
    option.selected = layer.layer_id === selectedLayer;
    layerSelect.append(option);
  }
  renderGrid();
  if (view.history.has_more) setMessage("Older history is available; load it explicitly.");
  byId("run-select").value = run.run_id;
  renderHistory();
  renderConditions();
  void terminal;
}
const eventEntries = [];
let lastRenderedPlanJson = "";
let editingEventIndex = null;
let nextEventOrder = 0;
function eventBuilderStatus(message) { byId("event-builder-status").textContent = message; }
function describePlannedEvent(event) {
  const payload = event.payload || {};
  const storm = payload.storm_id ? "Storm " + payload.storm_id : null;
  const action = payload.action || null;
  return [event.event_type, storm, action, event.event_id].filter(Boolean).join(" · ");
}
function updateScenarioControls() {
  const river = byId("scenario").value === "river_floodplain";
  const route = byId("route-runoff");
  const outlets = byId("boundary-outlets");
  byId("runoff-options").hidden = river;
  if (river) route.checked = false;
  outlets.disabled = river || !route.checked;
  if (outlets.disabled) outlets.checked = false;
}
function updateEventFields() {
  const type = byId("event-type").value;
  const isStormEvent = type === "storm_start" || type === "storm_intensity" ||
    type === "storm_end" || type === "storm_track";
  byId("field-storm-identity").hidden = !isStormEvent;
  byId("field-storm-initial").hidden = type !== "storm_start";
  byId("field-intensity").hidden = type !== "storm_intensity";
  byId("field-track").hidden = type !== "storm_track";
  byId("field-rainfall").hidden = type !== "rainfall";
  byId("field-spatial-rainfall").hidden = type !== "spatial_rainfall";
  byId("field-drought").hidden = type !== "drought_start" && type !== "drought_intensity";
}
function finiteInput(id, label, minimum = -Infinity) {
  const raw = byId(id).value.trim();
  if (!raw) throw new Error(label + " is required.");
  const value = Number(raw);
  if (!Number.isFinite(value) || value < minimum) throw new Error(label + " must be a finite number" + (minimum === 0 ? " greater than or equal to zero." : "."));
  return value;
}
function eventFromForm() {
  const eventId = byId("event-id").value.trim();
  if (!eventId || eventId.length > 128) throw new Error("Event ID must contain 1–128 characters.");
  const tick = finiteInput("event-tick", "Tick", 0);
  if (!Number.isSafeInteger(tick)) throw new Error("Tick must be a whole number.");
  const type = byId("event-type").value;
  let eventType, payload;
  if (type === "storm_start" || type === "storm_end") {
    eventType = "storm_lifecycle";
    payload = {
      action: type === "storm_start" ? "start" : "end",
      storm_id: byId("event-storm-id").value.trim()
    };
    if (type === "storm_start") {
      payload.centre_row = finiteInput("storm-centre-row", "Initial centre row");
      payload.centre_column = finiteInput("storm-centre-column", "Initial centre column");
      payload.radius_cells = finiteInput("storm-radius", "Initial radius", 0);
      if (payload.radius_cells <= 0) throw new Error("Initial storm radius must be positive.");
      payload.peak_rainfall_mm_per_tick = finiteInput("storm-peak-rainfall", "Peak rainfall", 0);
      payload.velocity_rows_per_tick = finiteInput("storm-row-velocity", "Initial row velocity");
      payload.velocity_columns_per_tick = finiteInput("storm-column-velocity", "Initial column velocity");
      payload.initial_intensity_multiplier = finiteInput("storm-initial-intensity", "Initial intensity", 0);
    }
  } else if (type === "storm_intensity") {
    eventType = "storm_lifecycle";
    payload = {
      action: "intensity_change",
      intensity_multiplier: finiteInput("event-intensity", "Intensity multiplier", 0),
      storm_id: byId("event-storm-id").value.trim()
    };
  } else if (type === "storm_track") {
    eventType = "storm_track_update";
    payload = {
      centre_row: finiteInput("track-row", "Centre row"),
      centre_column: finiteInput("track-column", "Centre column"),
      velocity_rows_per_tick: finiteInput("track-row-velocity", "Row velocity"),
      velocity_columns_per_tick: finiteInput("track-column-velocity", "Column velocity"),
      storm_id: byId("event-storm-id").value.trim()
    };
  } else if (type === "rainfall") {
    eventType = "rainfall_pulse";
    payload = { rainfall_mm: finiteInput("event-rainfall", "Rainfall", 0) };
  } else if (type === "spatial_rainfall") {
    eventType = "spatial_rainfall_pulse";
    try { payload = { rainfall_mm_grid: JSON.parse(byId("event-rainfall-grid").value) }; }
    catch { throw new Error("Spatial rainfall must be a valid JSON grid."); }
    if (!Array.isArray(payload.rainfall_mm_grid) || !payload.rainfall_mm_grid.length) throw new Error("Spatial rainfall must be a non-empty grid.");
  } else if (type === "drought_start" || type === "drought_intensity") {
    eventType = "drought_lifecycle";
    payload = { action: type === "drought_start" ? "start" : "intensity_change", precipitation_multiplier: finiteInput("drought-precipitation-multiplier", "Precipitation multiplier", 0), evapotranspiration_mm_per_tick: finiteInput("drought-et-demand", "Evapotranspiration demand", 0) };
    if (payload.precipitation_multiplier > 1) throw new Error("Precipitation multiplier must not exceed 1.");
  } else if (type === "drought_end") {
    eventType = "drought_lifecycle"; payload = { action: "end" };
  } else { throw new Error("Unsupported event type."); }
  if ((eventType === "storm_lifecycle" || eventType === "storm_track_update") &&
      (!payload.storm_id || payload.storm_id.length > 128)) {
    throw new Error("Storm ID must be a non-empty value of at most 128 characters.");
  }
  return { event_id: eventId, event_type: eventType, tick, payload };
}
function analyseEventPlan(plan) {
  const warnings = [];
  const storms = new Map();
  const droughts = [];
  let activeDrought = null;
  const ordered = plan.map((event, index) => ({ event, index }))
    .sort((a, b) => a.event.tick - b.event.tick || a.index - b.index);
  for (const { event } of ordered) {
    const payload = event.payload || {};
    if (event.event_type === "storm_lifecycle") {
      const id = payload.storm_id;
      if (!id) continue;
      if (!storms.has(id)) storms.set(id, { start: null, end: null, tracks: [] });
      const phase = storms.get(id);
      if (payload.action === "start") {
        if (phase.start !== null && phase.end === null) {
          warnings.push("Storm " + id + " is started again before its previous lifecycle ends.");
        }
        if (phase.start !== null && phase.end !== null) {
          warnings.push("Storm " + id + " has more than one lifecycle; review the event ordering.");
        }
        phase.start = event.tick;
        phase.end = null;
      } else if (payload.action === "end") {
        if (phase.start === null || phase.end !== null) {
          warnings.push("Storm " + id + " ends without one active lifecycle.");
        } else if (event.tick < phase.start) {
          warnings.push("Storm " + id + " ends before it starts.");
        } else phase.end = event.tick;
      } else if (payload.action === "intensity_change" &&
          (phase.start === null || phase.end !== null || event.tick < phase.start)) {
        warnings.push("Storm " + id + " intensity changes outside its active interval.");
      }
    } else if (event.event_type === "storm_track_update") {
      const id = payload.storm_id;
      const phase = storms.get(id);
      if (!phase || phase.start === null || phase.end !== null ||
          event.tick < phase.start || (phase.end !== null && event.tick >= phase.end)) {
        warnings.push("Track update for storm " + id + " may occur outside its active interval.");
      } else phase.tracks.push(event.tick);
    } else if (event.event_type === "drought_lifecycle") {
      if (payload.action === "start") {
        if (activeDrought) {
          warnings.push("A second drought starts before the first drought ends; the backend currently supports one drought interval per run.");
        } else if (droughts.length) {
          warnings.push("A second drought interval is scheduled; the backend currently supports one drought interval per run.");
          activeDrought = { start: event.tick, end: null };
        } else activeDrought = { start: event.tick, end: null };
      } else if (payload.action === "intensity_change" && !activeDrought) {
        warnings.push("Drought intensity changes before a drought starts.");
      } else if (payload.action === "end") {
        if (!activeDrought) warnings.push("Drought ends without an active drought interval.");
        else {
          activeDrought.end = event.tick;
          droughts.push(activeDrought);
          activeDrought = null;
        }
      }
    }
  }
  for (const [id, phase] of storms) {
    if (phase.start !== null && phase.end === null) {
      warnings.push("Storm " + id + " has no end event; the backend requires lifecycle closure within the run horizon.");
    }
  }
  if (activeDrought) {
    warnings.push("Drought has no end event; the backend requires lifecycle closure within the run horizon.");
  }
  const stormIntervals = [...storms.entries()]
    .filter(([, phase]) => phase.start !== null && phase.end !== null)
    .map(([id, phase]) => ({ id, start: phase.start, end: phase.end }));
  const stormPairs = [];
  for (let i = 0; i < stormIntervals.length; i++) {
    for (let j = i + 1; j < stormIntervals.length; j++) {
      const a = stormIntervals[i], b = stormIntervals[j];
      if (Math.max(a.start, b.start) < Math.min(a.end, b.end)) {
        stormPairs.push(a.id + " + " + b.id);
      }
    }
  }
  const stormDroughtPairs = [];
  for (const storm of stormIntervals) for (const drought of droughts) {
    if (Math.max(storm.start, drought.start) < Math.min(storm.end, drought.end)) {
      stormDroughtPairs.push(storm.id);
    }
  }
  const pulseDuringDrought = plan.filter(event =>
    (event.event_type === "rainfall_pulse" ||
      event.event_type === "spatial_rainfall_pulse") &&
    droughts.some(drought => event.tick >= drought.start && event.tick < drought.end)
  ).length;
  return {
    warnings,
    stormPairs,
    stormDroughtPairs,
    pulseDuringDrought,
    stormCount: stormIntervals.length,
    droughtCount: droughts.length
  };
}
function renderEventPlanDiagnostics(plan) {
  const target = byId("event-plan-diagnostics");
  target.replaceChildren();
  const analysis = analyseEventPlan(plan);
  const lines = [
    analysis.stormCount + " closed storm lifecycle(s); " +
      analysis.droughtCount + " closed drought interval(s).",
    analysis.stormPairs.length
      ? "Concurrent storm intervals: " + analysis.stormPairs.join("; ") +
        ". This describes overlapping forcing windows, not atmospheric interaction."
      : "No overlapping storm intervals detected.",
    analysis.stormDroughtPairs.length
      ? "Storm–drought overlap: " + [...new Set(analysis.stormDroughtPairs)].join(", ") +
        ". Drought forcing scales precipitation and ET demand; this is not a coupled drought-feedback model."
      : "No storm–drought interval overlap detected.",
    analysis.pulseDuringDrought
      ? analysis.pulseDuringDrought + " rainfall pulse(s) occur during a drought interval; check that this is intentional."
      : "No additional rainfall pulses occur during a drought interval."
  ];
  for (const line of lines) addText(target, "li", line);
  for (const warning of analysis.warnings) {
    const item = addText(target, "li", "Review: " + warning);
    item.className = "warning";
  }
}
function syncEventPlanEditor() {
  const plan = eventEntries.map(entry => ({ event: entry.event, order: entry.order }))
    .sort((a, b) => a.event.tick - b.event.tick || a.order - b.order)
    .map(entry => entry.event);
  byId("event-plan").value = plan.length ? JSON.stringify(plan, null, 2) : "";
  lastRenderedPlanJson = byId("event-plan").value;
  const timeline = byId("event-plan-timeline");
  timeline.replaceChildren();
  const groups = new Map();
  plan.forEach((event, index) => {
    if (!groups.has(event.tick)) groups.set(event.tick, []);
    groups.get(event.tick).push({ event, index: plan.indexOf(event) });
  });
  for (const [tick, entries] of groups) {
    const group = document.createElement("div"); group.className = "event-tick-group"; group.setAttribute("role", "listitem");
    addText(group, "h3", "Tick " + tick);
    const ordered = document.createElement("ol");
    for (const entry of entries) addText(ordered, "li", describePlannedEvent(entry.event));
    group.append(ordered); timeline.append(group);
  }
  const list = byId("event-plan-list");
  list.replaceChildren();
  plan.forEach((event, index) => {
    const item = document.createElement("li");
    const summary = document.createElement("span");
    summary.textContent = "Tick " + event.tick + " · " + describePlannedEvent(event);
    item.append(summary);
    const edit = document.createElement("button"); edit.type = "button"; edit.textContent = "Edit";
    edit.addEventListener("click", () => editEvent(index)); item.append(edit);
    const duplicate = document.createElement("button"); duplicate.type = "button"; duplicate.textContent = "Duplicate";
    duplicate.addEventListener("click", () => duplicateEvent(index)); item.append(duplicate);
    const remove = document.createElement("button"); remove.type = "button"; remove.textContent = "Remove";
    remove.addEventListener("click", () => removeEvent(index)); item.append(remove);
    list.append(item);
  });
  const eventTypes = new Set(plan.map(event => event.event_type));
  const concurrentTicks = [...groups.values()].filter(entries =>
    new Set(entries.map(entry => entry.event.event_type)).size > 1
  ).length;
  renderEventPlanDiagnostics(plan);
  eventBuilderStatus(plan.length
    ? plan.length + " events · " + groups.size + " active ticks · " +
      eventTypes.size + " event types · " + concurrentTicks +
      " ticks contain different event types. Same-tick order is preserved."
    : "No custom events added. The built-in scenario will be used unless you add events.");
  if (currentView) renderGrid();
}
function loadPlanFromEditor() {
  const raw = byId("event-plan").value.trim();
  if (!raw) { eventEntries.length = 0; editingEventIndex = null; return; }
  const plan = JSON.parse(raw);
  if (!Array.isArray(plan)) throw new Error("Event-plan JSON must be an array.");
  eventEntries.length = 0;
  editingEventIndex = null;
  for (const event of plan) {
    if (!event || typeof event !== "object" || typeof event.event_id !== "string" || !Number.isSafeInteger(event.tick) || event.tick < 0 || typeof event.event_type !== "string" || !event.payload || typeof event.payload !== "object" || Array.isArray(event.payload)) throw new Error("Each event must have an ID, non-negative integer tick, event type and payload object.");
    eventEntries.push({ event, order: nextEventOrder++ });
  }
  lastRenderedPlanJson = raw;
}
function ensureEventEntriesCurrent() {
  if (byId("event-plan").value !== lastRenderedPlanJson) loadPlanFromEditor();
}
function resetEventForm() {
  editingEventIndex = null;
  byId("add-event").textContent = "Add event to plan";
  byId("cancel-event-edit").hidden = true;
  byId("event-id").value = "event-" + (nextEventOrder + 1);
}
function loadInteractionExample() {
  const events = [
    { event_id: "storm-west-start", event_type: "storm_lifecycle", tick: 0, payload: {
      action: "start", storm_id: "storm-west", centre_row: 3, centre_column: 3,
      radius_cells: 2.5, peak_rainfall_mm_per_tick: 6,
      velocity_rows_per_tick: 0, velocity_columns_per_tick: 0.25,
      initial_intensity_multiplier: 1
    } },
    { event_id: "storm-east-start", event_type: "storm_lifecycle", tick: 2, payload: {
      action: "start", storm_id: "storm-east", centre_row: 7, centre_column: 8,
      radius_cells: 2, peak_rainfall_mm_per_tick: 5,
      velocity_rows_per_tick: -0.2, velocity_columns_per_tick: -0.25,
      initial_intensity_multiplier: 1
    } },
    { event_id: "drought-start", event_type: "drought_lifecycle", tick: 3, payload: {
      action: "start", precipitation_multiplier: 0.35,
      evapotranspiration_mm_per_tick: 1.5
    } },
    { event_id: "storm-west-intensify", event_type: "storm_lifecycle", tick: 4, payload: {
      action: "intensity_change", storm_id: "storm-west", intensity_multiplier: 1.4
    } },
    { event_id: "rainfall-pulse", event_type: "rainfall_pulse", tick: 5, payload: {
      rainfall_mm: 3.5
    } },
    { event_id: "storm-east-track", event_type: "storm_track_update", tick: 6, payload: {
      storm_id: "storm-east", centre_row: 6, centre_column: 7,
      velocity_rows_per_tick: -0.2, velocity_columns_per_tick: -0.25
    } },
    { event_id: "drought-intensify", event_type: "drought_lifecycle", tick: 8, payload: {
      action: "intensity_change", precipitation_multiplier: 0.2,
      evapotranspiration_mm_per_tick: 2
    } },
    { event_id: "storm-west-end", event_type: "storm_lifecycle", tick: 10, payload: {
      action: "end", storm_id: "storm-west"
    } },
    { event_id: "storm-east-end", event_type: "storm_lifecycle", tick: 12, payload: {
      action: "end", storm_id: "storm-east"
    } },
    { event_id: "drought-end", event_type: "drought_lifecycle", tick: 13, payload: {
      action: "end"
    } }
  ];
  eventEntries.length = 0;
  editingEventIndex = null;
  for (const event of events) eventEntries.push({ event, order: nextEventOrder++ });
  byId("scenario").value = "river_floodplain";
  updateScenarioControls();
  byId("storm-composition-policy").value = "additive";
  resetEventForm();
  syncEventPlanEditor();
  eventBuilderStatus("Mixed-event example loaded: 2 independent storms, 1 drought interval and 1 rainfall pulse across 14 ticks. Review or edit the plan before creating the run.");
}
function loadScenarioTemplate() {
  const selected = byId("scenario-template").value;
  loadInteractionExample();
  if (selected === "single") {
    for (let index = eventEntries.length - 1; index >= 0; index--) {
      const event = eventEntries[index].event;
      if (event.payload.storm_id === "storm-east" ||
          event.event_type === "drought_lifecycle" ||
          event.event_type === "rainfall_pulse") eventEntries.splice(index, 1);
    }
  } else if (selected === "overlap") {
    for (let index = eventEntries.length - 1; index >= 0; index--) {
      const event = eventEntries[index].event;
      if (event.event_type === "drought_lifecycle" ||
          event.event_type === "rainfall_pulse") eventEntries.splice(index, 1);
    }
  } else if (selected === "sequential") {
    for (const entry of eventEntries) {
      const event = entry.event;
      if (event.payload.storm_id === "storm-east" &&
          event.event_type === "storm_lifecycle" &&
          event.payload.action === "start") event.tick = 12;
      if (event.payload.storm_id === "storm-east" &&
          event.event_type === "storm_track_update") event.tick = 16;
      if (event.payload.storm_id === "storm-east" &&
          event.event_type === "storm_lifecycle" &&
          event.payload.action === "end") event.tick = 22;
      if (event.event_type === "drought_lifecycle" ||
          event.event_type === "rainfall_pulse") entry.remove = true;
    }
    for (let index = eventEntries.length - 1; index >= 0; index--) {
      if (eventEntries[index].remove) eventEntries.splice(index, 1);
    }
  }
  syncEventPlanEditor();
  const descriptions = {
    compound: "Compound template loaded: two overlapping storms, prescribed drought and an additional rainfall pulse.",
    single: "Single-storm control loaded: one storm lifecycle with an intensity change.",
    overlap: "Overlapping-storm template loaded: two independent storms share part of the run horizon.",
    sequential: "Sequential-storm template loaded: the second storm begins after the first storm ends."
  };
  eventBuilderStatus(descriptions[selected] || "Scenario template loaded.");
}
function addOrSaveEvent() {
  try {
    ensureEventEntriesCurrent();
    const event = eventFromForm();
    const duplicate = eventEntries.findIndex((entry, index) => entry.event.event_id === event.event_id && index !== editingEventIndex);
    if (duplicate !== -1) throw new Error("Event IDs must be unique.");
    if (editingEventIndex === null) eventEntries.push({ event, order: nextEventOrder++ });
    else eventEntries[editingEventIndex] = { event, order: eventEntries[editingEventIndex].order };
    resetEventForm(); syncEventPlanEditor();
  } catch (error) { eventBuilderStatus(error.message); }
}
function editEvent(sortedIndex) {
  try {
    ensureEventEntriesCurrent();
    const ordered = eventEntries.slice().sort((a, b) => a.event.tick - b.event.tick || a.order - b.order);
    const selected = ordered[sortedIndex];
    if (!selected) return;
    const event = selected.event;
    editingEventIndex = eventEntries.indexOf(selected);
    byId("event-id").value = event.event_id;
    byId("event-tick").value = String(event.tick);
    byId("event-storm-id").value = String(event.payload.storm_id || "demo-storm");
    const mapping = { storm_start: ["storm_lifecycle", "start"], storm_intensity: ["storm_lifecycle", "intensity_change"], storm_end: ["storm_lifecycle", "end"], storm_track: ["storm_track_update"], rainfall: ["rainfall_pulse"], spatial_rainfall: ["spatial_rainfall_pulse"], drought_start: ["drought_lifecycle", "start"], drought_intensity: ["drought_lifecycle", "intensity_change"], drought_end: ["drought_lifecycle", "end"] };
    const type = Object.keys(mapping).find(key => mapping[key][0] === event.event_type && (!mapping[key][1] || mapping[key][1] === event.payload.action));
    if (!type) throw new Error("This event type cannot be edited by the structured builder; edit its JSON directly.");
    byId("event-type").value = type; updateEventFields();
    if (type === "storm_start") {
      byId("storm-centre-row").value = String(event.payload.centre_row ?? 4);
      byId("storm-centre-column").value = String(event.payload.centre_column ?? 5);
      byId("storm-radius").value = String(event.payload.radius_cells ?? 3);
      byId("storm-peak-rainfall").value = String(event.payload.peak_rainfall_mm_per_tick ?? 8);
      byId("storm-row-velocity").value = String(event.payload.velocity_rows_per_tick ?? 0);
      byId("storm-column-velocity").value = String(event.payload.velocity_columns_per_tick ?? 0.5);
      byId("storm-initial-intensity").value = String(event.payload.initial_intensity_multiplier ?? 1);
    }
    if (type === "storm_intensity") byId("event-intensity").value = String(event.payload.intensity_multiplier);
    if (type === "storm_track") { byId("track-row").value = String(event.payload.centre_row); byId("track-column").value = String(event.payload.centre_column); byId("track-row-velocity").value = String(event.payload.velocity_rows_per_tick); byId("track-column-velocity").value = String(event.payload.velocity_columns_per_tick); }
    if (type === "rainfall") byId("event-rainfall").value = String(event.payload.rainfall_mm);
    if (type === "spatial_rainfall") byId("event-rainfall-grid").value = JSON.stringify(event.payload.rainfall_mm_grid);
    if (type === "drought_start" || type === "drought_intensity") { byId("drought-precipitation-multiplier").value = String(event.payload.precipitation_multiplier); byId("drought-et-demand").value = String(event.payload.evapotranspiration_mm_per_tick); }
    byId("add-event").textContent = "Save event"; byId("cancel-event-edit").hidden = false;
    eventBuilderStatus("Editing " + event.event_id + ". Save to update it.");
  } catch (error) { eventBuilderStatus(error.message); }
}
function duplicateEvent(sortedIndex) {
  try {
    ensureEventEntriesCurrent();
    const ordered = eventEntries.slice().sort((a, b) => a.event.tick - b.event.tick || a.order - b.order);
    const selected = ordered[sortedIndex];
    if (!selected) return;
    const duplicate = JSON.parse(JSON.stringify(selected.event));
    const base = duplicate.event_id + "-copy";
    let candidate = base, suffix = 2;
    while (eventEntries.some(entry => entry.event.event_id === candidate)) candidate = base + "-" + suffix++;
    duplicate.event_id = candidate;
    eventEntries.push({ event: duplicate, order: nextEventOrder++ });
    syncEventPlanEditor();
  } catch (error) { eventBuilderStatus(error.message); }
}

function removeEvent(sortedIndex) {
  try {
    ensureEventEntriesCurrent();
    const ordered = eventEntries.slice().sort((a, b) => a.event.tick - b.event.tick || a.order - b.order);
    const selected = ordered[sortedIndex];
    if (!selected) return;
    eventEntries.splice(eventEntries.indexOf(selected), 1);
    if (editingEventIndex !== null) resetEventForm();
    syncEventPlanEditor();
  } catch (error) { eventBuilderStatus(error.message); }
}
byId("event-type").addEventListener("change", updateEventFields);
byId("event-plan").addEventListener("change", () => {
  try { ensureEventEntriesCurrent(); syncEventPlanEditor(); }
  catch (error) { eventBuilderStatus("Advanced event-plan JSON is invalid: " + error.message); }
});
byId("add-event").addEventListener("click", addOrSaveEvent);
byId("load-interaction-example").addEventListener("click", loadInteractionExample);
byId("load-scenario-template").addEventListener("click", loadScenarioTemplate);
byId("cancel-event-edit").addEventListener("click", () => { resetEventForm(); eventBuilderStatus("Edit cancelled."); });
byId("clear-events").addEventListener("click", () => { eventEntries.length = 0; byId("event-plan").value = ""; lastRenderedPlanJson = ""; resetEventForm(); syncEventPlanEditor(); });
updateEventFields();

async function createRun() {
  try {
    byId("create").disabled = true;
    const payload = {
      request_id: requestId(),
      rng_seed: 42,
      scenario_id: byId("scenario").value,
      storm_composition_policy: byId("storm-composition-policy").value,
      route_runoff: byId("route-runoff").checked,
      boundary_cells_are_outlets: byId("boundary-outlets").checked
    };
    const eventPlanText = byId("event-plan").value.trim();
    if (eventPlanText) payload.event_plan = JSON.parse(eventPlanText);
    const result = await api("/api/runs", "POST", payload);
    render(result.view);
    await refreshRunList(result.run_id);
    setMessage(result.message);
  } catch (error) { setMessage(error.message); }
  finally { byId("create").disabled = false; }
}
async function sendCommand(command, extra = {}) {
  if (!currentView) return;
  const runId = currentView.run.run_id;
  try {
    const result = await api("/api/runs/" + encodeURIComponent(runId) + "/commands",
      "POST", commandPayload(command, extra));
    render(result.view);
    await refreshRunList(runId);
    setMessage(result.message);
  } catch (error) { setMessage(error.message); }
}
async function refresh() {
  if (!currentView) return;
  try {
    const view = await api("/api/runs/" + encodeURIComponent(currentView.run.run_id));
    render(view);
    setMessage("Refreshed from the runtime.");
  } catch (error) { setMessage(error.message); }
}
byId("scenario").addEventListener("change", updateScenarioControls);
byId("route-runoff").addEventListener("change", updateScenarioControls);
updateScenarioControls();
byId("create").addEventListener("click", createRun);
byId("start").addEventListener("click", () => sendCommand("start"));
byId("pause").addEventListener("click", () => sendCommand("pause"));
byId("resume").addEventListener("click", () => sendCommand("resume"));
byId("stop").addEventListener("click", () => sendCommand("stop"));
byId("advance").addEventListener("click", () => {
  const target = Number(byId("target-tick").value);
  if (!Number.isSafeInteger(target) || target < currentView.run.tick || target > 500) {
    setMessage("Enter a whole-number target tick from the current tick through the 500-tick demo horizon.");
    return;
  }
  sendCommand("advance_to_tick", { target_tick: target });
});
byId("refresh").addEventListener("click", refresh);
byId("layer").addEventListener("change", event => {
  selectedLayer = event.target.value;
  renderGrid();
});
function populateCompareSelectors(runs) {
  const selects = [byId("compare-run-a"), byId("compare-run-b")];
  const previous = selects.map(select => select.value);
  for (let index = 0; index < selects.length; index++) {
    const select = selects[index];
    select.replaceChildren();
    for (const run of runs) {
      const option = document.createElement("option");
      option.value = run.run_id;
      option.textContent = "Tick " + run.tick + " · " + run.state + " · " + run.run_id;
      select.append(option);
    }
    select.disabled = runs.length < 2;
    if (previous[index] && runs.some(run => run.run_id === previous[index])) {
      select.value = previous[index];
    } else if (runs.length) {
      select.value = index === 0 ? runs[0].run_id : runs[runs.length - 1].run_id;
    }
  }
  if (runs.length > 1 && selects[0].value === selects[1].value) {
    selects[1].value = runs[runs.length - 1].run_id;
    if (selects[0].value === selects[1].value) {
      selects[0].value = runs[0].run_id;
    }
  }
  updateCompareButton();
}
function updateCompareButton() {
  const a = byId("compare-run-a").value;
  const b = byId("compare-run-b").value;
  byId("compare-runs").disabled = !a || !b || a === b;
}
function latestWaterDiagnostics(view) {
  const records = view.history && Array.isArray(view.history.records)
    ? view.history.records : [];
  for (let index = records.length - 1; index >= 0; index--) {
    const record = records[index];
    if (record.kind !== "process" ||
        record.observation.process_id !== "environmental-water-step") continue;
    try {
      const value = JSON.parse(record.observation.diagnostics_json);
      if (value && typeof value === "object" && !Array.isArray(value)) {
        return { tick: record.observation.tick, values: value };
      }
    } catch { return null; }
  }
  return null;
}
function renderRunComparison(viewA, viewB) {
  const a = latestWaterDiagnostics(viewA);
  const b = latestWaterDiagnostics(viewB);
  const table = byId("compare-table");
  const body = byId("compare-results");
  body.replaceChildren();
  if (!a || !b) {
    table.hidden = true;
    byId("compare-status").textContent =
      "At least one run has no readable environmental water-process diagnostics yet.";
    return;
  }
  const metrics = [
    ["Rainfall input (cell-depth sum)", "rainfall_input_mm", "mm"],
    ["Runoff cell-depth sum", "runoff_cell_depth_sum_mm", "mm"],
    ["Actual evapotranspiration (cell-depth sum)", "actual_evapotranspiration_mm", "mm"],
    ["Water-balance error", "water_balance_error_mm", "mm"]
  ];
  const format = value => typeof value === "number" && Number.isFinite(value)
    ? String(Number(value.toFixed(5))) : "Unavailable";
  for (const [label, key, unit] of metrics) {
    const row = document.createElement("tr");
    addText(row, "th", label + " (" + unit + ")");
    const valueA = a.values[key];
    const valueB = b.values[key];
    addText(row, "td", format(valueA));
    addText(row, "td", format(valueB));
    addText(row, "td", typeof valueA === "number" &&
      Number.isFinite(valueA) && typeof valueB === "number" &&
      Number.isFinite(valueB) ? format(valueB - valueA) : "Unavailable");
    body.append(row);
  }
  table.hidden = false;
  byId("compare-status").textContent =
    "Run A " + viewA.run.run_id + " · tick " + a.tick +
    " | Run B " + viewB.run.run_id + " · tick " + b.tick +
    ". Values are cell-depth sums, not water volumes; B − A is a diagnostic difference, not a causal attribution.";
}
async function compareRetainedRuns() {
  const idA = byId("compare-run-a").value;
  const idB = byId("compare-run-b").value;
  if (!idA || !idB || idA === idB) return;
  byId("compare-runs").disabled = true;
  byId("compare-status").textContent = "Loading both retained run snapshots…";
  try {
    const [viewA, viewB] = await Promise.all([
      api("/api/runs/" + encodeURIComponent(idA)),
      api("/api/runs/" + encodeURIComponent(idB))
    ]);
    renderRunComparison(viewA, viewB);
  } catch (error) {
    byId("compare-status").textContent = "Comparison unavailable: " + error.message;
  } finally {
    updateCompareButton();
  }
}
async function refreshRunList(selectedRunId = null) {
  const result = await api("/api/runs");
  const select = byId("run-select");
  select.replaceChildren();
  for (const run of result.runs) {
    const option = document.createElement("option");
    option.value = run.run_id;
    option.textContent = "Tick " + run.tick + " · " + run.state + " · " + run.run_id;
    select.append(option);
  }
  select.disabled = result.runs.length === 0;
  if (selectedRunId && result.runs.some(run => run.run_id === selectedRunId)) {
    select.value = selectedRunId;
  } else if (currentView && result.runs.some(run => run.run_id === currentView.run.run_id)) {
    select.value = currentView.run.run_id;
  } else if (result.runs.length) {
    select.value = result.runs[result.runs.length - 1].run_id;
  }
  populateCompareSelectors(result.runs);
  return result.runs;
}
async function selectRun(runId) {
  if (!runId) return;
  try {
    render(await api("/api/runs/" + encodeURIComponent(runId)));
    setMessage("Selected retained run " + runId + ".");
  } catch (error) { setMessage(error.message); }
}
async function loadOlderHistory() {
  if (!currentView || !historyCursor || loadingHistory) return;
  loadingHistory = true;
  renderHistory();
  try {
    const path = "/api/runs/" + encodeURIComponent(currentView.run.run_id) +
      "?cursor=" + encodeURIComponent(historyCursor);
    const page = await api(path);
    const known = new Set(historyRecords.map(record => record.sequence));
    for (const record of page.history.records) {
      if (!known.has(record.sequence)) historyRecords.push(record);
    }
    historyCursor = page.history.next_cursor;
    loadingHistory = false;
    renderHistory();
  } catch (error) {
    loadingHistory = false;
    renderHistory();
    setMessage(error.message);
  }
}
async function restoreLatestRun() {
  try {
    const runs = await refreshRunList();
    if (runs.length) {
      const latest = runs[runs.length - 1];
      render(await api("/api/runs/" + encodeURIComponent(latest.run_id)));
      await refreshRunList(latest.run_id);
      setMessage("Restored the latest in-memory run from the runtime.");
    }
  } catch (error) {
    setMessage(error.message);
  }
}
byId("run-select").addEventListener("change", event => selectRun(event.target.value));
byId("compare-run-a").addEventListener("change", updateCompareButton);
byId("compare-run-b").addEventListener("change", updateCompareButton);
byId("compare-runs").addEventListener("click", compareRetainedRuns);
byId("refresh-runs").addEventListener("click", async () => {
  try { await refreshRunList(); setMessage("Run list refreshed."); }
  catch (error) { setMessage(error.message); }
});
byId("load-older").addEventListener("click", loadOlderHistory);
restoreLatestRun();
</script>
</body>
</html>"""
