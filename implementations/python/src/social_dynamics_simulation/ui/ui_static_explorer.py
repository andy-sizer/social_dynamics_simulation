"""Dependency-free static terrain/layer explorer for UI-1.

The page is a read-only rendering of one immutable runtime snapshot. It does
not advance time, calculate environmental values or call back into the model.
"""

from __future__ import annotations

import html
import json

from social_dynamics_simulation.ui.ui_observation_contracts import EnvironmentSnapshot


def render_static_terrain_explorer(snapshot: EnvironmentSnapshot) -> str:
    """Render a self-contained HTML explorer for one authoritative snapshot."""
    payload = {
        "run_id": snapshot.run_id,
        "tick": snapshot.tick,
        "world": {
            "world_id": snapshot.world.world_id,
            "rows": snapshot.world.rows,
            "columns": snapshot.world.columns,
            "cell_size_m": snapshot.world.cell_size_m,
            "origin_x_m": snapshot.world.origin_x_m,
            "origin_y_m": snapshot.world.origin_y_m,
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
                for feature in snapshot.world.features
            ],
        },
    }
    encoded = json.dumps(payload, allow_nan=False, separators=(",", ":"))
    # Prevent embedded data from terminating the script element or forming markup.
    encoded = (
        encoded.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    )
    title = html.escape(snapshot.world.world_id)
    return (
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SDS terrain explorer — __WORLD_TITLE__</title>
<style>
:root {{ color-scheme: light dark; font-family: system-ui, sans-serif; }}
body {{ margin: 0 auto; padding: 1rem; max-width: 1100px; }}
header, .toolbar, .layout {{ margin-bottom: 1rem; }}
.toolbar {{ display: flex; flex-wrap: wrap; gap: .8rem; align-items: center; }}
.layout {{ display: grid; grid-template-columns: minmax(0, 2fr) minmax(230px, 1fr); gap: 1rem; }}
#grid {{ display: grid; gap: 2px; overflow: auto; }}
.cell {{ min-width: 0; aspect-ratio: 1; border: 1px solid #8888; padding: 2px; font-size: .72rem; cursor: pointer; }}
.cell[aria-pressed="true"] {{ outline: 3px solid currentColor; outline-offset: -3px; }}
.cell.no-data {{ background: repeating-linear-gradient(135deg, #8884 0 4px, transparent 4px 8px); }}
.panel {{ border: 1px solid #8888; border-radius: .5rem; padding: .8rem; }}
dl {{ display: grid; grid-template-columns: 1fr auto; gap: .35rem .8rem; }}
dt {{ opacity: .8; }} dd {{ margin: 0; text-align: right; font-variant-numeric: tabular-nums; }}
small {{ opacity: .8; }}
@media (max-width: 680px) {{ .layout {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<header>
<h1>Terrain and environment explorer</h1>
<p>World: <strong>__WORLD_TITLE__</strong> · Run: <code>__RUN_ID__</code> · Tick: <strong>__TICK__</strong></p>
<small>Read-only snapshot. Values and time are supplied by the simulation runtime.</small>
</header>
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
<script id="snapshot-data" type="application/json">__SNAPSHOT_JSON__</script>
<script>
"use strict";
const data = JSON.parse(document.getElementById("snapshot-data").textContent);
const layerSelect = document.getElementById("layer");
const grid = document.getElementById("grid");
const readings = document.getElementById("readings");
const position = document.getElementById("cell-position");
const featureList = document.getElementById("features");
const layerMeta = document.getElementById("layer-meta");
let selected = [Math.floor(data.world.rows / 2), Math.floor(data.world.columns / 2)];
for (const layer of data.world.layers) {
  const option = document.createElement("option");
  option.value = layer.layer_id;
  option.textContent = layer.semantic + " (" + layer.unit + ")";
  layerSelect.append(option);
}
function selectedLayer() {
  return data.world.layers.find(layer => layer.layer_id === layerSelect.value);
}
function showCell(row, column) {
  selected = [row, column];
  position.textContent = "Row " + row + ", column " + column +
    " · centre (" + (data.world.origin_x_m + (column + .5) * data.world.cell_size_m) +
    " m, " + (data.world.origin_y_m + (row + .5) * data.world.cell_size_m) + " m)";
  readings.replaceChildren();
  for (const layer of data.world.layers) {
    const value = layer.values[row][column];
    const dt = document.createElement("dt");
    const dd = document.createElement("dd");
    dt.textContent = layer.semantic + " (" + layer.unit + ")";
    dd.textContent = value === null ? "No data" : String(value);
    readings.append(dt, dd);
  }
  featureList.replaceChildren();
  const matches = data.world.features.filter(feature =>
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
  const layer = selectedLayer();
  grid.style.gridTemplateColumns = "repeat(" + data.world.columns + ", minmax(28px, 1fr))";
  grid.replaceChildren();
  layerMeta.textContent = layer.semantic + " · " + layer.unit + " · tick " + data.tick;
  for (let row = 0; row < data.world.rows; row++) {
    for (let column = 0; column < data.world.columns; column++) {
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
  showCell(selected[0], selected[1]);
}
layerSelect.addEventListener("change", renderGrid);
renderGrid();
</script>
</body>
</html>
""".replace("__WORLD_TITLE__", title)
        .replace("__RUN_ID__", html.escape(snapshot.run_id))
        .replace("__TICK__", str(snapshot.tick))
        .replace("__SNAPSHOT_JSON__", encoded)
    )
