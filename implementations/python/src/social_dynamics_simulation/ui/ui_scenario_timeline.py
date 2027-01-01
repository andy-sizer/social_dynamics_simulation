"""Self-contained replay timeline for deterministic terrain/environment scenarios.

The page navigates immutable snapshots already captured by the runtime-backed
scenario runner. Playback is presentation-only: it does not advance simulation
time or send run-control commands.
"""

# ruff: noqa: I001

from __future__ import annotations

import html
import json
from dataclasses import asdict

from social_dynamics_simulation.experiments.environment_event_runner import (
    EnvironmentalEventResult,
)
from social_dynamics_simulation.experiments.terrain_environment_scenario_runner import (
    ScenarioResult,
)


def _environment_payload(snapshot: object) -> dict[str, object]:
    world = snapshot.world
    return {
        "world": {
            "world_id": world.world_id,
            "rows": world.rows,
            "columns": world.columns,
            "cell_size_m": world.cell_size_m,
            "origin_x_m": world.origin_x_m,
            "origin_y_m": world.origin_y_m,
            "layers": [
                {
                    "layer_id": raster.layer_id,
                    "semantic": raster.semantic,
                    "unit": raster.unit,
                    "values": raster.values,
                }
                for raster in snapshot.rasters
            ],
            "features": [
                {
                    "feature_id": feature.feature_id,
                    "feature_type": feature.feature_type,
                    "cells": feature.cells,
                }
                for feature in world.features
            ],
        }
    }


def _history_payload(history: object) -> list[dict[str, object]]:
    return [
        {
            "sequence": record.sequence,
            "record_id": record.record_id,
            "kind": record.kind,
            "observation": asdict(record.observation),
        }
        for record in history.records
    ]


def render_scenario_timeline(
    result: ScenarioResult | EnvironmentalEventResult,
) -> str:
    """Render a replayable HTML timeline from a complete scenario result.

    The slider, step buttons and play/pause controls select among captured
    frames. They are deliberately not represented as live simulation commands.
    """
    if not isinstance(result, (ScenarioResult, EnvironmentalEventResult)):
        raise TypeError(
            "result must be a ScenarioResult or EnvironmentalEventResult"
        )
    if not result.frames:
        raise ValueError("scenario result must contain at least one frame")

    first = result.frames[0].observation
    reference_world = first.environment.world
    reference_layers = tuple(
        (raster.layer_id, raster.semantic, raster.unit, raster.rows, raster.columns)
        for raster in first.environment.rasters
    )
    for frame in result.frames:
        observation = frame.observation
        if (
            observation.run.run_id != result.run_id
            or observation.environment.run_id != result.run_id
        ):
            raise ValueError("every scenario frame must belong to the scenario run")
        if (
            observation.run.tick != frame.tick
            or observation.environment.tick != frame.tick
        ):
            raise ValueError("every frame must match its runtime and environment tick")
        if observation.environment.world != reference_world:
            raise ValueError("scenario frames must use one consistent world descriptor")
        layer_signature = tuple(
            (raster.layer_id, raster.semantic, raster.unit, raster.rows, raster.columns)
            for raster in observation.environment.rasters
        )
        if layer_signature != reference_layers:
            raise ValueError(
                "scenario frames must expose a consistent raster layer set"
            )
        if not observation.environment.rasters:
            raise ValueError("scenario frames must contain raster observations")

    history = result.final_observation.history
    if history.has_more or history.next_cursor is not None:
        raise ValueError("scenario history must be complete for timeline rendering")
    if history.snapshot_count != len(history.records):
        raise ValueError("scenario history snapshot count does not match its records")
    for record in history.records:
        if record.observation.run_id != result.run_id:
            raise ValueError("timeline history must belong to the scenario run")

    payload = {
        "run_id": result.run_id,
        "scenario_label": (
            "Deterministic valley and storm"
            if isinstance(result, ScenarioResult)
            else "Environmental event scenario"
        ),
        "target_ticks": result.plan.target_ticks,
        "frames": [
            {
                "tick": frame.tick,
                **_environment_payload(frame.observation.environment),
            }
            for frame in result.frames
        ],
        "history": _history_payload(history),
    }
    encoded = json.dumps(payload, allow_nan=False, separators=(",", ":"))
    encoded = (
        encoded.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    )
    world_title = html.escape(reference_world.world_id)
    run_id = html.escape(result.run_id)

    return (
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SDS scenario replay — __WORLD_TITLE__</title>
<style>
:root { color-scheme: light dark; font-family: system-ui, sans-serif; }
body { margin: 0 auto; padding: 1rem; max-width: 1200px; }
header, .toolbar, .controls, .layout, .timeline { margin-bottom: 1rem; }
.toolbar, .controls { display: flex; flex-wrap: wrap; gap: .7rem; align-items: center; }
button, select, input { font: inherit; }
button { cursor: pointer; }
button:disabled { cursor: default; opacity: .55; }
#frame-slider { flex: 1 1 180px; min-width: 130px; }
.layout { display: grid; grid-template-columns: minmax(0, 2fr) minmax(250px, 1fr); gap: 1rem; }
#grid { display: grid; gap: 2px; overflow: auto; }
.cell { min-width: 0; aspect-ratio: 1; border: 1px solid #8888; padding: 2px; font-size: .72rem; cursor: pointer; }
.cell[aria-pressed="true"] { outline: 3px solid currentColor; outline-offset: -3px; }
.cell.no-data { background: repeating-linear-gradient(135deg, #8884 0 4px, transparent 4px 8px); }
.panel { border: 1px solid #8888; border-radius: .5rem; padding: .8rem; min-width: 0; }
dl { display: grid; grid-template-columns: 1fr auto; gap: .35rem .8rem; }
dt { opacity: .8; } dd { margin: 0; text-align: right; font-variant-numeric: tabular-nums; }
.timeline-list { display: flex; flex-wrap: wrap; gap: .5rem; padding: 0; list-style: none; }
.timeline-list li { margin: 0; }
.timeline-list button { text-align: left; }
#process-list { max-height: 12rem; overflow: auto; }
small, .muted { opacity: .8; }
@media (max-width: 720px) { .layout { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<header>
<h1>Terrain and environment scenario replay</h1>
<p>World: <strong>__WORLD_TITLE__</strong> · Run: <code>__RUN_ID__</code></p>
<p id="boundary" aria-live="polite">Recorded tick boundary</p>
<p class="muted">Replay of captured runtime observations. These controls navigate recorded frames; they do not advance or change the simulator.</p>
</header>
<section class="panel controls" aria-label="Scenario replay controls">
<button id="previous" type="button">Previous frame</button>
<button id="play" type="button">Play</button>
<button id="next" type="button">Next frame</button>
<label for="frame-slider">Frame</label>
<input id="frame-slider" type="range" min="0" max="0" value="0" step="1">
<label for="speed">Speed</label>
<select id="speed">
<option value="1200">Slow</option>
<option value="700" selected>Normal</option>
<option value="300">Fast</option>
</select>
<strong id="frame-count"></strong>
</section>
<div class="toolbar">
<label for="layer">Visible layer</label>
<select id="layer"></select>
<span id="layer-meta" aria-live="polite"></span>
</div>
<main class="layout">
<section aria-label="Terrain grid">
<div id="grid" role="group" aria-label="Select a grid cell"></div>
</section>
<aside class="panel" aria-live="polite">
<h2>Selected cell</h2>
<p id="cell-position">Choose a cell in the grid.</p>
<dl id="readings"></dl>
<h3>Geographic features</h3>
<ul id="features"></ul>
</aside>
</main>
<section class="panel timeline" aria-label="Event timeline">
<h2>Events</h2>
<p class="muted">Select an event to move to the first recorded frame at or after its tick.</p>
<ol id="event-list" class="timeline-list"></ol>
<h3>Process activity</h3>
<ul id="process-list"></ul>
</section>
<script id="scenario-data" type="application/json">__SCENARIO_JSON__</script>
<script>
"use strict";
const data = JSON.parse(document.getElementById("scenario-data").textContent);
const slider = document.getElementById("frame-slider");
const playButton = document.getElementById("play");
const previousButton = document.getElementById("previous");
const nextButton = document.getElementById("next");
const speedSelect = document.getElementById("speed");
const layerSelect = document.getElementById("layer");
const grid = document.getElementById("grid");
const readings = document.getElementById("readings");
const position = document.getElementById("cell-position");
const featureList = document.getElementById("features");
const layerMeta = document.getElementById("layer-meta");
const boundary = document.getElementById("boundary");
const eventList = document.getElementById("event-list");
const processList = document.getElementById("process-list");
const frameCount = document.getElementById("frame-count");
let frameIndex = 0;
let selectedCell = [0, 0];
let playbackTimer = null;

function currentFrame() {
  return data.frames[frameIndex];
}
function currentLayer() {
  return currentFrame().world.layers.find(layer => layer.layer_id === layerSelect.value);
}
function stopPlayback() {
  if (playbackTimer !== null) window.clearInterval(playbackTimer);
  playbackTimer = null;
  playButton.textContent = "Play";
}
function showCell(row, column) {
  selectedCell = [row, column];
  position.textContent = "Row " + row + ", column " + column +
    " · centre (" + (currentFrame().world.origin_x_m + (column + .5) * currentFrame().world.cell_size_m) +
    " m, " + (currentFrame().world.origin_y_m + (row + .5) * currentFrame().world.cell_size_m) + " m)";
  readings.replaceChildren();
  for (const layer of currentFrame().world.layers) {
    const value = layer.values[row][column];
    const dt = document.createElement("dt");
    const dd = document.createElement("dd");
    dt.textContent = layer.semantic + " (" + layer.unit + ")";
    dd.textContent = value === null ? "No data" : String(value);
    readings.append(dt, dd);
  }
  featureList.replaceChildren();
  const matches = currentFrame().world.features.filter(feature =>
    feature.cells.some(cell => cell[0] === row && cell[1] === column));
  for (const feature of matches) {
    const item = document.createElement("li");
    item.textContent = feature.feature_type + ": " + feature.feature_id;
    featureList.append(item);
  }
  if (!matches.length) {
    const item = document.createElement("li");
    item.textContent = "None";
    featureList.append(item);
  }
  for (const button of grid.querySelectorAll("button")) {
    button.setAttribute("aria-pressed",
      String(Number(button.dataset.row) === row && Number(button.dataset.column) === column));
  }
}
function renderGrid() {
  const frame = currentFrame();
  const layer = currentLayer();
  grid.style.gridTemplateColumns = "repeat(" + frame.world.columns + ", minmax(28px, 1fr))";
  grid.replaceChildren();
  layerMeta.textContent = layer.semantic + " · " + layer.unit + " · tick " + frame.tick;
  for (let row = 0; row < frame.world.rows; row++) {
    for (let column = 0; column < frame.world.columns; column++) {
      const value = layer.values[row][column];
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
  showCell(selectedCell[0], selectedCell[1]);
}
function jumpToTick(tick) {
  stopPlayback();
  let index = data.frames.findIndex(frame => frame.tick >= tick);
  if (index < 0) index = data.frames.length - 1;
  selectFrame(index);
}
function renderTimeline() {
  eventList.replaceChildren();
  processList.replaceChildren();
  for (const record of data.history) {
    const observation = record.observation;
    if (record.kind === "event") {
      const item = document.createElement("li");
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = "Tick " + observation.tick + " · " + observation.label;
      button.addEventListener("click", () => jumpToTick(observation.tick));
      item.append(button);
      eventList.append(item);
    } else {
      const item = document.createElement("li");
      item.textContent = "Tick " + observation.tick + " · " + observation.label;
      processList.append(item);
    }
  }
}
function selectFrame(index) {
  frameIndex = Math.max(0, Math.min(data.frames.length - 1, index));
  slider.value = String(frameIndex);
  boundary.textContent = "Recorded exclusive tick boundary: " + currentFrame().tick;
  frameCount.textContent = (frameIndex + 1) + " / " + data.frames.length;
  previousButton.disabled = frameIndex === 0;
  nextButton.disabled = frameIndex === data.frames.length - 1;
  renderGrid();
}
function advancePlayback() {
  if (frameIndex >= data.frames.length - 1) {
    stopPlayback();
    return;
  }
  selectFrame(frameIndex + 1);
  if (frameIndex >= data.frames.length - 1) stopPlayback();
}
function startPlayback() {
  if (frameIndex >= data.frames.length - 1) selectFrame(0);
  stopPlayback();
  playButton.textContent = "Pause";
  playbackTimer = window.setInterval(advancePlayback, Number(speedSelect.value));
}
for (const layer of data.frames[0].world.layers) {
  const option = document.createElement("option");
  option.value = layer.layer_id;
  option.textContent = layer.semantic + " (" + layer.unit + ")";
  layerSelect.append(option);
}
slider.max = String(data.frames.length - 1);
slider.addEventListener("input", () => { stopPlayback(); selectFrame(Number(slider.value)); });
previousButton.addEventListener("click", () => { stopPlayback(); selectFrame(frameIndex - 1); });
nextButton.addEventListener("click", () => { stopPlayback(); selectFrame(frameIndex + 1); });
playButton.addEventListener("click", () => {
  if (playbackTimer === null) startPlayback();
  else stopPlayback();
});
speedSelect.addEventListener("change", () => {
  if (playbackTimer !== null) startPlayback();
});
layerSelect.addEventListener("change", renderGrid);
renderTimeline();
selectFrame(0);
</script>
</body>
</html>
""".replace("__WORLD_TITLE__", world_title)
        .replace("__RUN_ID__", run_id)
        .replace("__SCENARIO_JSON__", encoded)
    )
