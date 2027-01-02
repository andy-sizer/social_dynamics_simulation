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
<section class="panel" aria-label="Run reproducibility provenance">
<h2>Run provenance</h2>
<p class="muted">Immutable manifest captured by the runtime. This describes the run configuration; it is not a live model-state diagnostic.</p>
<dl id="run-manifest"></dl>
</section>
<div class="toolbar" aria-label="Scenario selection">
<label for="scenario">Scenario</label>
<select id="scenario">
<option value="valley_storm">Valley and storm</option>
<option value="river_floodplain">Rainfall → river → floodplain</option>
<option value="spatial_soil">Spatial soil properties</option>
</select>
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
<option value="storm_start">Start typhoon / tropical cyclone</option>
<option value="storm_intensity">Change tropical cyclone intensity</option>
<option value="storm_track">Update tropical cyclone track (grid coordinates)</option>
<option value="rainfall">Uniform rainfall pulse</option>
<option value="spatial_rainfall">Spatial rainfall pulse (grid)</option>
<option value="drought_start">Start drought forcing</option>
<option value="drought_intensity">Change drought forcing</option>
<option value="drought_end">End drought forcing</option>
<option value="storm_end">End typhoon / tropical cyclone</option>
<option value="river_flood">River flood event</option>
<option value="tsunami">Tsunami event</option>
<option value="storm_surge">Storm surge / coastal inundation</option>
<option value="volcano">Volcanic eruption product</option>
<option value="earthquake">Earthquake event</option>
<option value="wildfire">Wildfire event</option>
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
<div class="event-field" id="field-hazard-common">
<label for="hazard-action">Event phase</label><select id="hazard-action"></select>
<label for="hazard-cells">Affected world-grid cells (JSON [[row,column], ...])</label><textarea id="hazard-cells" rows="3">[[1,1]]</textarea>
<label for="hazard-source-id">Source / event identifier (optional)</label><input id="hazard-source-id" type="text" maxlength="128">
<p class="muted">Cells use the active world's row/column indices. With a run world visible below, click grid cells to toggle the affected footprint. This is a prescribed or observed event footprint, not an implicit physical propagation model.</p>
</div>
<div class="event-field" id="field-river-flood"><label for="hazard-water-level">Water level / stage (m)</label><input id="hazard-water-level" type="number" min="0" step="any" value="2"><label for="hazard-discharge">Discharge (m³/s, optional)</label><input id="hazard-discharge" type="number" min="0" step="any" value="0"></div>
<div class="event-field" id="field-tsunami"><label for="hazard-wave-height">Wave height (m)</label><input id="hazard-wave-height" type="number" min="0" step="any" value="3"></div>
<div class="event-field" id="field-storm-surge"><label for="hazard-surge-height">Surge height (m)</label><input id="hazard-surge-height" type="number" min="0" step="any" value="1.5"><label for="hazard-tide-level">Tide level (m, optional)</label><input id="hazard-tide-level" type="number" step="any" value="0"></div>
<div class="event-field" id="field-volcano"><label for="volcano-product">Eruption product</label><select id="volcano-product"><option value="ashfall">Ashfall</option><option value="lava">Lava</option><option value="pyroclastic_flow">Pyroclastic density current</option><option value="gas">Volcanic gas</option></select><label for="volcano-intensity">Product intensity</label><input id="volcano-intensity" type="number" min="0" step="any" value="1"><label for="volcano-unit">Intensity unit</label><input id="volcano-unit" type="text" value="custom"></div>
<div class="event-field" id="field-earthquake"><label for="earthquake-row">Epicentre row (grid cells)</label><input id="earthquake-row" type="number" min="0" step="1" value="1"><label for="earthquake-column">Epicentre column (grid cells)</label><input id="earthquake-column" type="number" min="0" step="1" value="1"><label for="earthquake-magnitude">Magnitude</label><input id="earthquake-magnitude" type="number" min="0" step="any" value="5"><label for="earthquake-depth">Depth (km)</label><input id="earthquake-depth" type="number" min="0" step="any" value="10"><label for="earthquake-shaking">Shaking intensity</label><input id="earthquake-shaking" type="number" min="0" step="any" value="6"><label for="earthquake-scale">Intensity scale</label><select id="earthquake-scale"><option value="MMI">MMI</option><option value="PGA">PGA</option><option value="PGV">PGV</option><option value="custom">Custom</option></select></div>
<div class="event-field" id="field-wildfire"><label for="wildfire-intensity">Fireline intensity</label><input id="wildfire-intensity" type="number" min="0" step="any" value="1000"><label for="wildfire-unit">Intensity unit</label><input id="wildfire-unit" type="text" value="kW_m"></div>
</div>
<div class="toolbar"><button id="add-event" type="button">Add event to plan</button><button id="load-stress-plan" type="button">Load seven-family stress plan</button><button id="cancel-event-edit" type="button" hidden>Cancel edit</button><button id="clear-events" type="button">Clear event plan</button></div>
<p class="muted">The stress preset loads 21 overlapping events across all seven families at ticks 0, 250 and 499. It is a prescribed-event integration exercise, not a physical coupling model.</p>
<p id="event-builder-status" class="muted" role="status" aria-live="polite">No custom events added. The built-in scenario will be used unless you add events.</p>
<div id="event-plan-timeline" class="event-timeline" role="list" aria-label="Configured event timeline"></div>
<ol id="event-plan-list" aria-label="Configured event plan"></ol>
<details><summary>Advanced: inspect or edit event-plan JSON</summary>
<label for="event-plan">Event-plan JSON</label><textarea id="event-plan" rows="7" style="display:block;width:100%;font-family:monospace" placeholder="The structured event builder will populate this JSON. You may also edit it directly."></textarea>
<p class="muted">Registered event families: typhoon/tropical cyclone (storm lifecycle and track), river flooding, tsunami, storm surge/coastal inundation, volcanic products, earthquake and wildfire, alongside rainfall and prescribed drought forcing. Storms are independently identified by storm ID. Overlapping storm rainfall uses the explicit composition policy shown above. New hazard-family records preserve explicit footprints, units and source attributes; they are event-level prescribed/observed records, not claims of validated hydrodynamic, seismic, volcanic-transport or fire-spread physics.</p>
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
<section class="panel">
<h2>Runtime event timeline</h2>
<p class="muted">Discrete events are separate from recurring process observations. All entries carry runtime ticks.</p>
<h3>Events</h3>
<ol id="events"></ol>
<h3>Process activity</h3>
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
  const plannedHazards = new Map();
  try {
    const plan = JSON.parse(byId("event-plan").value || "[]");
    if (Array.isArray(plan)) {
      plan.forEach((event, index) => {
        const payload = event.payload || {};
        if (event.event_type === "storm_track_update") {
          const row = Math.round(payload.centre_row);
          const column = Math.round(payload.centre_column);
          if (Number.isInteger(row) && Number.isInteger(column) && row >= 0 && row < world.rows && column >= 0 && column < world.columns) {
            const key = row + "," + column;
            if (!plannedTracks.has(key)) plannedTracks.set(key, []);
            plannedTracks.get(key).push("T" + (index + 1));
          }
        }
        if (Array.isArray(payload.affected_cells)) {
          const marker = ({
            river_flood_event: "F", tsunami_event: "TS", storm_surge_event: "SS",
            volcanic_eruption: "V", earthquake_event: "EQ", wildfire_event: "W"
          })[event.event_type];
          if (marker) payload.affected_cells.forEach(cell => {
            if (!Array.isArray(cell) || cell.length !== 2) return;
            const row = cell[0], column = cell[1];
            if (!Number.isInteger(row) || !Number.isInteger(column) || row < 0 || row >= world.rows || column < 0 || column >= world.columns) return;
            const key = row + "," + column;
            if (!plannedHazards.has(key)) plannedHazards.set(key, []);
            plannedHazards.get(key).push(marker + (index + 1));
          });
        }
      });
    }
  } catch { /* The runtime/API reports malformed advanced JSON on submission. */ }
  for (let row = 0; row < world.rows; row++) {
    for (let column = 0; column < world.columns; column++) {
      const value = raster.values[row][column];
      const button = document.createElement("button");
      button.type = "button";
      const key = row + "," + column;
      const trackLabels = plannedTracks.get(key) || [];
      const hazardLabels = plannedHazards.get(key) || [];
      const markers = trackLabels.concat(hazardLabels);
      button.className = "cell" + (value === null ? " no-data" : "") + (markers.length ? " event-track-preview" : "");
      if (markers.length) {
        button.dataset.trackLabel = markers.join("·");
        button.title = "Row " + row + ", column " + column + " · planned event footprint/track " + markers.join(", ");
      } else button.title = "Row " + row + ", column " + column;
      button.textContent = value === null ? "—" : String(value);
      button.dataset.row = row;
      button.dataset.column = column;
      button.addEventListener("click", () => {
        showCell(row, column);
        if (["river_flood", "tsunami", "storm_surge", "volcano", "earthquake", "wildfire"].includes(byId("event-type").value)) {
          let cells = [];
          try {
            const parsed = JSON.parse(byId("hazard-cells").value || "[]");
            if (Array.isArray(parsed)) cells = parsed.filter(cell =>
              Array.isArray(cell) && cell.length === 2 &&
              cell.every(Number.isInteger)
            );
          } catch { /* Replace malformed draft footprints on the next map click. */ }
          const existing = cells.findIndex(cell => cell[0] === row && cell[1] === column);
          if (existing >= 0) cells.splice(existing, 1);
          else cells.push([row, column]);
          byId("hazard-cells").value = JSON.stringify(cells);
          renderGrid();
        }
      });
      grid.append(button);
    }
  }
  selectedCell[0] = Math.min(selectedCell[0], world.rows - 1);
  selectedCell[1] = Math.min(selectedCell[1], world.columns - 1);
  showCell(selectedCell[0], selectedCell[1]);
}
function renderHistory() {
  const events = byId("events");
  const processes = byId("processes");
  events.replaceChildren();
  processes.replaceChildren();
  for (const record of historyRecords) {
    const item = record.observation;
    const label = "Tick " + item.tick + " · " + item.label;
    if (record.kind === "event") addText(events, "li", label);
    else addText(processes, "li", label);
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
function renderRunManifest(manifest) {
  const panel = byId("run-manifest");
  panel.replaceChildren();
  if (!manifest || typeof manifest !== "object" || Array.isArray(manifest)) {
    addText(panel, "dt", "Manifest");
    addText(panel, "dd", "Unavailable");
    return;
  }
  const rng = manifest.rng && typeof manifest.rng === "object" ? manifest.rng : {};
  const versions = manifest.handler_versions_used &&
    typeof manifest.handler_versions_used === "object"
    ? manifest.handler_versions_used : {};
  const rows = [
    ["Manifest schema", manifest.schema_version],
    ["Initial scheduler", manifest.initial_scheduler_id],
    ["Current scheduler", manifest.scheduler_id],
    ["Configuration version", manifest.config_version],
    ["Configuration fingerprint", manifest.config_fingerprint],
    ["Source configuration fingerprint", manifest.source_config_fingerprint],
    ["RNG algorithm", rng.algorithm_id],
    ["RNG algorithm version", rng.algorithm_version],
    ["RNG seed origin", rng.seed_origin],
    ["Root seed", rng.root_seed],
    ["Environmental handler versions",
      Object.keys(versions).length ? JSON.stringify(versions) : "None recorded"]
  ];
  for (const [label, value] of rows) {
    addText(panel, "dt", label);
    addText(panel, "dd", value === null || value === undefined ? "Unavailable" : String(value));
  }
}
function render(view) {
  currentView = view;
  historyRecords = view.history.records.slice();
  historyCursor = view.history.next_cursor;
  loadingHistory = false;
  const run = view.run;
  byId("status").textContent = "Run status: " + run.state;
  byId("tick").textContent = "Authoritative exclusive tick boundary: " + run.tick;
  byId("run-id").textContent = "Run ID: " + run.run_id;
  renderRunManifest(view.manifest);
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
  const hazardTypes = ["river_flood", "tsunami", "storm_surge", "volcano", "earthquake", "wildfire"];
  const hazard = hazardTypes.includes(type);
  byId("field-hazard-common").hidden = !hazard;
  byId("field-river-flood").hidden = type !== "river_flood";
  byId("field-tsunami").hidden = type !== "tsunami";
  byId("field-storm-surge").hidden = type !== "storm_surge";
  byId("field-volcano").hidden = type !== "volcano";
  byId("field-earthquake").hidden = type !== "earthquake";
  byId("field-wildfire").hidden = type !== "wildfire";
  const actions = {
    river_flood: ["onset", "update", "peak", "recession", "end"],
    tsunami: ["arrival", "wave_update", "recession", "end"],
    storm_surge: ["onset", "update", "peak", "recession", "end"],
    volcano: ["eruption_start", "product_update", "eruption_end"],
    earthquake: ["occur"],
    wildfire: ["ignition", "spread", "intensity_change", "containment", "extinction"]
  };
  const selector = byId("hazard-action");
  if (hazard) {
    const previous = selector.value;
    selector.replaceChildren();
    for (const action of actions[type]) {
      const option = document.createElement("option");
      option.value = action; option.textContent = action.replaceAll("_", " ");
      selector.append(option);
    }
    if (actions[type].includes(previous)) selector.value = previous;
  }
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
  } else if (["river_flood", "tsunami", "storm_surge", "volcano", "earthquake", "wildfire"].includes(type)) {
    const cellsText = byId("hazard-cells").value.trim();
    let cells;
    try { cells = JSON.parse(cellsText); } catch { throw new Error("Affected cells must be valid JSON."); }
    if (!Array.isArray(cells) || !cells.length || cells.some(cell => !Array.isArray(cell) || cell.length !== 2 || cell.some(value => !Number.isInteger(value) || value < 0))) throw new Error("Affected cells must be non-empty [row,column] integer pairs.");
    const action = byId("hazard-action").value;
    const sourceId = byId("hazard-source-id").value.trim();
    payload = { action, affected_cells: cells };
    if (sourceId) payload.source_id = sourceId;
    const number = (id, label) => finiteInput(id, label, 0);
    if (type === "river_flood") {
      eventType = "river_flood_event";
      payload.water_level_m = number("hazard-water-level", "Water level");
      payload.discharge_m3_s = number("hazard-discharge", "Discharge");
    } else if (type === "tsunami") {
      eventType = "tsunami_event";
      payload.wave_height_m = number("hazard-wave-height", "Wave height");
    } else if (type === "storm_surge") {
      eventType = "storm_surge_event";
      payload.surge_height_m = number("hazard-surge-height", "Surge height");
      payload.tide_level_m = finiteInput("hazard-tide-level", "Tide level");
    } else if (type === "volcano") {
      eventType = "volcanic_eruption";
      payload.product = byId("volcano-product").value;
      payload.intensity = number("volcano-intensity", "Volcanic product intensity");
      payload.intensity_unit = byId("volcano-unit").value.trim();
      if (!payload.intensity_unit) throw new Error("Volcanic intensity unit is required.");
    } else if (type === "earthquake") {
      eventType = "earthquake_event";
      payload.epicentre_row = number("earthquake-row", "Epicentre row");
      payload.epicentre_column = number("earthquake-column", "Epicentre column");
      payload.magnitude = number("earthquake-magnitude", "Magnitude");
      payload.depth_km = number("earthquake-depth", "Depth");
      payload.shaking_intensity = number("earthquake-shaking", "Shaking intensity");
      payload.intensity_scale = byId("earthquake-scale").value;
    } else {
      eventType = "wildfire_event";
      payload.intensity = number("wildfire-intensity", "Fireline intensity");
      payload.intensity_unit = byId("wildfire-unit").value.trim();
      if (!payload.intensity_unit) throw new Error("Wildfire intensity unit is required.");
    }
  } else { throw new Error("Unsupported event type."); }
  if ((eventType === "storm_lifecycle" || eventType === "storm_track_update") &&
      (!payload.storm_id || payload.storm_id.length > 128)) {
    throw new Error("Storm ID must be a non-empty value of at most 128 characters.");
  }
  return { event_id: eventId, event_type: eventType, tick, payload };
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
    for (const entry of entries) addText(ordered, "li", entry.event.event_type + " · " + entry.event.event_id);
    group.append(ordered); timeline.append(group);
  }
  const list = byId("event-plan-list");
  list.replaceChildren();
  plan.forEach((event, index) => {
    const item = document.createElement("li");
    const summary = document.createElement("span");
    summary.textContent = "Tick " + event.tick + " · " + event.event_id + " · " + event.event_type;
    item.append(summary);
    const edit = document.createElement("button"); edit.type = "button"; edit.textContent = "Edit";
    edit.addEventListener("click", () => editEvent(index)); item.append(edit);
    const duplicate = document.createElement("button"); duplicate.type = "button"; duplicate.textContent = "Duplicate";
    duplicate.addEventListener("click", () => duplicateEvent(index)); item.append(duplicate);
    const remove = document.createElement("button"); remove.type = "button"; remove.textContent = "Remove";
    remove.addEventListener("click", () => removeEvent(index)); item.append(remove);
    list.append(item);
  });
  eventBuilderStatus(plan.length ? plan.length + " event(s) configured. Same-tick order is preserved." : "No custom events added. The built-in scenario will be used unless you add events.");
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
    const mapping = { storm_start: ["storm_lifecycle", "start"], storm_intensity: ["storm_lifecycle", "intensity_change"], storm_end: ["storm_lifecycle", "end"], storm_track: ["storm_track_update"], rainfall: ["rainfall_pulse"], spatial_rainfall: ["spatial_rainfall_pulse"], drought_start: ["drought_lifecycle", "start"], drought_intensity: ["drought_lifecycle", "intensity_change"], drought_end: ["drought_lifecycle", "end"], river_flood: ["river_flood_event"], tsunami: ["tsunami_event"], storm_surge: ["storm_surge_event"], volcano: ["volcanic_eruption"], earthquake: ["earthquake_event"], wildfire: ["wildfire_event"] };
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
    if (["river_flood", "tsunami", "storm_surge", "volcano", "earthquake", "wildfire"].includes(type)) {
      byId("hazard-action").value = event.payload.action;
      byId("hazard-cells").value = JSON.stringify(event.payload.affected_cells);
      byId("hazard-source-id").value = event.payload.source_id || event.payload.volcano_id || event.payload.fire_id || "";
      if (type === "river_flood") { byId("hazard-water-level").value = String(event.payload.water_level_m); byId("hazard-discharge").value = String(event.payload.discharge_m3_s ?? 0); }
      if (type === "tsunami") byId("hazard-wave-height").value = String(event.payload.wave_height_m);
      if (type === "storm_surge") { byId("hazard-surge-height").value = String(event.payload.surge_height_m); byId("hazard-tide-level").value = String(event.payload.tide_level_m ?? 0); }
      if (type === "volcano") { byId("volcano-product").value = event.payload.product; byId("volcano-intensity").value = String(event.payload.intensity); byId("volcano-unit").value = event.payload.intensity_unit; }
      if (type === "earthquake") { byId("earthquake-row").value = String(event.payload.epicentre_row); byId("earthquake-column").value = String(event.payload.epicentre_column); byId("earthquake-magnitude").value = String(event.payload.magnitude); byId("earthquake-depth").value = String(event.payload.depth_km); byId("earthquake-shaking").value = String(event.payload.shaking_intensity); byId("earthquake-scale").value = event.payload.intensity_scale; }
      if (type === "wildfire") { byId("wildfire-intensity").value = String(event.payload.intensity); byId("wildfire-unit").value = event.payload.intensity_unit; }
    }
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
function loadSevenFamilyStressPlan() {
  const footprints = [
    [[1, 1], [2, 1]],
    [[2, 4], [3, 4]],
    [[3, 7], [4, 7]]
  ];
  const plan = [
    {
      event_id: "cyclone-000-start", event_type: "storm_lifecycle", tick: 0,
      payload: {
        action: "start", storm_id: "demo-storm", centre_row: 8,
        centre_column: 8, radius_cells: 4, peak_rainfall_mm_per_tick: 2,
        velocity_rows_per_tick: 0.01, velocity_columns_per_tick: 0.02
      }
    }
  ];
  const ticks = [0, 250, 499];
  const floodActions = ["onset", "update", "peak"];
  const tsunamiActions = ["arrival", "wave_update", "recession"];
  const surgeActions = ["onset", "update", "peak"];
  const fireActions = ["ignition", "spread", "intensity_change"];
  const volcanicProducts = ["ashfall", "lava", "pyroclastic_flow"];
  for (let index = 0; index < ticks.length; index++) {
    const tick = ticks[index];
    const cells = footprints[index];
    const suffix = String(index).padStart(4, "0");
    plan.push(
      {
        event_id: "flood-" + suffix, event_type: "river_flood_event", tick,
        payload: {
          action: floodActions[index], affected_cells: cells,
          water_level_m: 1 + index * 0.1, discharge_m3_s: 20 + index,
          reach_id: "stress-reach", source_id: "synthetic-stress-plan"
        }
      },
      {
        event_id: "tsunami-" + suffix, event_type: "tsunami_event", tick,
        payload: {
          action: tsunamiActions[index], affected_cells: cells,
          wave_height_m: 1.5 + index * 0.05,
          source_id: "synthetic-stress-plan"
        }
      },
      {
        event_id: "surge-" + suffix, event_type: "storm_surge_event", tick,
        payload: {
          action: surgeActions[index], affected_cells: cells,
          surge_height_m: 0.8 + index * 0.04, tide_level_m: 0.3,
          wave_height_m: 0.5, source_id: "synthetic-stress-plan"
        }
      },
      {
        event_id: "volcano-" + suffix, event_type: "volcanic_eruption", tick,
        payload: {
          action: index === 0 ? "eruption_start" :
            index === 2 ? "eruption_end" : "product_update",
          product: volcanicProducts[index], affected_cells: cells,
          intensity: 1 + index * 0.2, intensity_unit: "kg_m2",
          volcano_id: "stress-volcano", source_id: "synthetic-stress-plan"
        }
      },
      {
        event_id: "earthquake-" + suffix, event_type: "earthquake_event", tick,
        payload: {
          action: "occur", affected_cells: cells,
          epicentre_row: cells[0][0], epicentre_column: cells[0][1],
          magnitude: 4.5 + index * 0.3, depth_km: 10 + index,
          shaking_intensity: 5 + index, intensity_scale: "MMI",
          source_id: "synthetic-stress-plan"
        }
      },
      {
        event_id: "wildfire-" + suffix, event_type: "wildfire_event", tick,
        payload: {
          action: fireActions[index], affected_cells: cells,
          intensity: 500 + index * 25, intensity_unit: "kW_m",
          fire_id: "stress-fire", source_id: "synthetic-stress-plan"
        }
      }
    );
    if (index === 1) {
      plan.push({
        event_id: "cyclone-0001-intensity", event_type: "storm_lifecycle",
        tick, payload: {
          action: "intensity_change", storm_id: "demo-storm",
          intensity_multiplier: 1.05
        }
      });
    }
  }
  plan.push({
    event_id: "cyclone-final-end", event_type: "storm_lifecycle", tick: 499,
    payload: { action: "end", storm_id: "demo-storm" }
  });
  eventEntries.length = 0;
  editingEventIndex = null;
  nextEventOrder = 0;
  for (const event of plan) {
    eventEntries.push({ event, order: nextEventOrder++ });
  }
  resetEventForm();
  syncEventPlanEditor();
  eventBuilderStatus("Loaded 21 events across all seven families at ticks 0, 250 and 499. Review the timeline and footprints before creating the run.");
}
byId("event-type").addEventListener("change", updateEventFields);
byId("event-plan").addEventListener("change", () => {
  try { ensureEventEntriesCurrent(); syncEventPlanEditor(); }
  catch (error) { eventBuilderStatus("Advanced event-plan JSON is invalid: " + error.message); }
});
byId("add-event").addEventListener("click", addOrSaveEvent);
byId("load-stress-plan").addEventListener("click", loadSevenFamilyStressPlan);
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
      storm_composition_policy: byId("storm-composition-policy").value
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
byId("refresh-runs").addEventListener("click", async () => {
  try { await refreshRunList(); setMessage("Run list refreshed."); }
  catch (error) { setMessage(error.message); }
});
byId("load-older").addEventListener("click", loadOlderHistory);
restoreLatestRun();
</script>
</body>
</html>"""
