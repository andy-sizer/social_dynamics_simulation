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
<section class="panel controls" aria-label="Runtime controls">
<button id="create" type="button">Create demo run</button>
<button id="start" type="button" disabled>Start</button>
<button id="pause" type="button" disabled>Pause</button>
<button id="resume" type="button" disabled>Resume</button>
<label for="target-tick">Advance to exclusive tick boundary</label>
<input id="target-tick" type="number" min="0" step="1" value="1" style="width:6rem" disabled>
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
<section class="panel">
<h2>Runtime event timeline</h2>
<p class="muted">Discrete events are separate from recurring process observations. All entries carry runtime ticks.</p>
<h3>Events</h3>
<ol id="events"></ol>
<h3>Process activity</h3>
<ul id="processes"></ul>
</section>
<script>
"use strict";
const byId = id => document.getElementById(id);
let currentView = null;
let selectedCell = [0, 0];
let selectedLayer = null;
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
  for (let row = 0; row < world.rows; row++) {
    for (let column = 0; column < world.columns; column++) {
      const value = raster.values[row][column];
      const button = document.createElement("button");
      button.type = "button";
      button.className = "cell" + (value === null ? " no-data" : "");
      button.textContent = value === null ? "—" : String(value);
      button.title = "Row " + row + ", column " + column;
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
function renderHistory() {
  const events = byId("events");
  const processes = byId("processes");
  events.replaceChildren();
  processes.replaceChildren();
  for (const record of currentView.history.records) {
    const item = record.observation;
    const label = "Tick " + item.tick + " · " + item.label;
    if (record.kind === "event") addText(events, "li", label);
    else addText(processes, "li", label);
  }
  if (!events.childElementCount) addText(events, "li", "No events recorded yet.");
  if (!processes.childElementCount) addText(processes, "li", "No process observations recorded yet.");
}
function render(view) {
  currentView = view;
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
  renderHistory();
  if (view.history.has_more) setMessage("Showing the first history page; older records are not silently inferred.");
  void terminal;
}
async function createRun() {
  try {
    byId("create").disabled = true;
    const result = await api("/api/runs", "POST", { request_id: requestId(), rng_seed: 42 });
    render(result.view);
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
  if (!Number.isSafeInteger(target) || target < currentView.run.tick) {
    setMessage("Enter a whole-number target tick at or after the current tick.");
    return;
  }
  sendCommand("advance_to_tick", { target_tick: target });
});
byId("refresh").addEventListener("click", refresh);
byId("layer").addEventListener("change", event => {
  selectedLayer = event.target.value;
  renderGrid();
});
async function restoreLatestRun() {
  try {
    const result = await api("/api/runs");
    if (result.runs.length) {
      const latest = result.runs[result.runs.length - 1];
      render(await api("/api/runs/" + encodeURIComponent(latest.run_id)));
      setMessage("Restored the latest in-memory run from the runtime.");
    }
  } catch (error) {
    setMessage(error.message);
  }
}
restoreLatestRun();
</script>
</body>
</html>"""
