"""Local, runtime-backed command boundary for the early V3 simulator UI.

The HTTP adapter is deliberately loopback-only and uses the standard library.
All model mutations are delegated to TerrainEnvironmentSimulation; this module
contains no scheduler, environmental equations or simulation clock.
"""

# ruff: noqa: I001

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import RLock
from typing import Any
from urllib.parse import parse_qs, urlsplit

from social_dynamics_simulation.scheduling.runtime import RuntimeLifecycleError
from social_dynamics_simulation.application.terrain_environment_simulation import (
    TerrainEnvironmentSimulation,
)
from social_dynamics_simulation.ui.ui_live_scenario import render_live_scenario_app
from social_dynamics_simulation.experiments.environment_event_runner import (
    EnvironmentalEvent,
)
from social_dynamics_simulation.experiments.terrain_environment_event_backend import (
    TerrainEnvironmentEventBackend,
)

_MAX_BODY_BYTES = 16_384
_RUN_PATH = re.compile(r"^/api/runs/([0-9a-fA-F-]{8,64})$")
_COMMAND_PATH = re.compile(r"^/api/runs/([0-9a-fA-F-]{8,64})/commands$")


class RuntimeControlService:
    """Idempotent, stale-safe command facade over the existing runtime."""

    SCHEMA_VERSION = "sds-command-result-v1"

    def __init__(self, simulation: TerrainEnvironmentSimulation | None = None) -> None:
        self._simulation = simulation or TerrainEnvironmentSimulation()
        self._lock = RLock()
        self._requests: dict[str, tuple[str, int, dict[str, object]]] = {}
        self._run_ids: list[str] = []
        self._event_backends: dict[str, TerrainEnvironmentEventBackend] = {}
        self._scenario_ids: dict[str, str] = {}

    @staticmethod
    def _json(value: object) -> str:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)

    def _view(self, run_id: str, cursor: str | None = None) -> dict[str, object]:
        observation = self._simulation.observe(run_id, history_limit=500, cursor=cursor)
        scenario_id = self._scenario_ids.get(run_id, "valley_storm")
        composition = (
            TerrainEnvironmentSimulation.process_composition_plan_for_scenario(
                scenario_id,
                has_river_floodplain=scenario_id == "river_floodplain",
            )
        )
        return {
            "schema_version": "sds-live-run-view-v1",
            "run": asdict(observation.run),
            "environment": asdict(observation.environment),
            "process_composition": {
                "fingerprint": composition.fingerprint,
                "components": [
                    asdict(item) for item in composition.ordered_components()
                ],
            },
            "history": {
                "records": [asdict(record) for record in observation.history.records],
                "snapshot_count": observation.history.snapshot_count,
                "has_more": observation.history.has_more,
                "next_cursor": observation.history.next_cursor,
            },
        }

    def _cached(self, request_id: str, fingerprint: str):
        cached = self._requests.get(request_id)
        if cached is None:
            return None
        old_fingerprint, status, body = cached
        if old_fingerprint != fingerprint:
            return 409, {
                "schema_version": self.SCHEMA_VERSION,
                "request_id": request_id,
                "accepted": False,
                "result_code": "REQUEST_ID_REUSED",
                "message": "request_id was already used for a different request",
            }
        return status, body

    def _remember(
        self, request_id: str, fingerprint: str, status: int, body: dict[str, object]
    ):
        self._requests[request_id] = (fingerprint, status, body)
        while len(self._requests) > 256:
            self._requests.pop(next(iter(self._requests)))

    @staticmethod
    def _request_identity(payload: object) -> tuple[str, str]:
        if not isinstance(payload, dict):
            raise ValueError("request body must be a JSON object")
        request_id = payload.get("request_id")
        if (
            not isinstance(request_id, str)
            or not request_id.strip()
            or len(request_id) > 128
        ):
            raise ValueError(
                "request_id must be a non-empty string of at most 128 characters"
            )
        fingerprint = hashlib.sha256(
            RuntimeControlService._json(payload).encode("utf-8")
        ).hexdigest()
        return request_id, fingerprint

    def create_run(self, payload: object) -> tuple[int, dict[str, object]]:
        request_id, fingerprint = self._request_identity(payload)
        with self._lock:
            cached = self._cached(request_id, fingerprint)
            if cached is not None:
                return cached
            assert isinstance(payload, dict)
            if set(payload) - {
                "request_id",
                "rng_seed",
                "scenario_id",
                "event_plan",
                "storm_composition_policy",
                "route_runoff",
                "boundary_cells_are_outlets",
            }:
                raise ValueError("create-run request contains unsupported fields")
            seed = payload.get("rng_seed", 42)
            scenario_id = payload.get("scenario_id", "valley_storm")
            if not isinstance(scenario_id, str) or scenario_id not in {
                "valley_storm",
                "river_floodplain",
                "spatial_soil",
            }:
                raise ValueError(
                    "scenario_id must be valley_storm, river_floodplain or spatial_soil"
                )
            if type(seed) is not int or not 0 <= seed < (1 << 128):
                raise ValueError("rng_seed must be an unsigned 128-bit integer")
            composition_policy = payload.get("storm_composition_policy", "additive")
            if not isinstance(composition_policy, str) or composition_policy not in {
                "additive",
                "maximum",
            }:
                raise ValueError("storm_composition_policy must be additive or maximum")
            route_runoff = payload.get("route_runoff", False)
            boundary_cells_are_outlets = payload.get(
                "boundary_cells_are_outlets", False
            )
            if (
                type(route_runoff) is not bool
                or type(boundary_cells_are_outlets) is not bool
            ):
                raise ValueError("runoff options must be booleans")
            if boundary_cells_are_outlets and not route_runoff:
                raise ValueError("boundary outlets require runoff routing")
            if scenario_id == "river_floodplain" and route_runoff:
                raise ValueError(
                    "river_floodplain uses river/floodplain coupling, not D8 runoff"
                )
            event_plan = payload.get("event_plan")
            if event_plan is None:
                snapshot = self._simulation.create_demo_run(
                    rng_seed=seed,
                    scenario_id=scenario_id,
                    route_runoff=route_runoff,
                    boundary_cells_are_outlets=boundary_cells_are_outlets,
                )
            else:
                if not isinstance(event_plan, list) or not event_plan:
                    raise ValueError("event_plan must be a non-empty JSON array")
                backend = TerrainEnvironmentEventBackend(
                    horizon_exclusive=500,
                    scenario_id=scenario_id,
                    storm_composition_policy=composition_policy,
                    rng_seed=seed,
                    route_runoff=route_runoff,
                    boundary_cells_are_outlets=boundary_cells_are_outlets,
                    simulation=self._simulation,
                )
                event_ids = set()
                previous_tick = -1
                for index, raw_event in enumerate(event_plan):
                    if not isinstance(raw_event, dict) or set(raw_event) != {
                        "event_id",
                        "event_type",
                        "tick",
                        "payload",
                    }:
                        raise ValueError(
                            f"event_plan[{index}] must contain event_id, event_type, tick and payload"
                        )
                    event_id = raw_event["event_id"]
                    if not isinstance(event_id, str) or not event_id.strip():
                        raise ValueError(
                            f"event_plan[{index}].event_id must be non-empty"
                        )
                    if event_id in event_ids:
                        raise ValueError("event_plan event IDs must be unique")
                    event_ids.add(event_id)
                    tick = raw_event["tick"]
                    if type(tick) is not int or tick < previous_tick:
                        raise ValueError(
                            "event_plan ticks must be non-negative and non-decreasing"
                        )
                    previous_tick = tick
                    if not isinstance(raw_event["event_type"], str):
                        raise ValueError(
                            f"event_plan[{index}].event_type must be a string"
                        )
                    event = EnvironmentalEvent.create(
                        event_id,
                        raw_event["event_type"],
                        tick,
                        raw_event["payload"],
                    )
                    backend.schedule(event)
                snapshot = backend.prepare()
                self._event_backends[snapshot.run_id] = backend
            self._scenario_ids[snapshot.run_id] = scenario_id
            self._run_ids.append(snapshot.run_id)
            body = {
                "schema_version": self.SCHEMA_VERSION,
                "request_id": request_id,
                "run_id": snapshot.run_id,
                "accepted": True,
                "state": snapshot.state,
                "tick": snapshot.tick,
                "result_code": "RUN_CREATED",
                "message": (
                    {
                        "river_floodplain": "A rainfall-to-river-to-floodplain run was created.",
                        "spatial_soil": (
                            "A spatial-soil run was created with contrasting "
                            "cell-wise infiltration and storage capacities."
                        ),
                        "valley_storm": "A new deterministic valley/storm run was created.",
                    }[scenario_id]
                ),
                "view": self._view(snapshot.run_id),
            }
            self._remember(request_id, fingerprint, 201, body)
            return 201, body

    def command(self, run_id: str, payload: object) -> tuple[int, dict[str, object]]:
        request_id, fingerprint = self._request_identity(payload)
        fingerprint = hashlib.sha256(
            (run_id + ":" + fingerprint).encode("utf-8")
        ).hexdigest()
        with self._lock:
            cached = self._cached(request_id, fingerprint)
            if cached is not None:
                return cached
            if not isinstance(payload, dict):
                raise ValueError("request body must be a JSON object")
            if set(payload) - {
                "request_id",
                "command",
                "expected_tick",
                "expected_revision",
                "target_tick",
            }:
                raise ValueError("command request contains unsupported fields")
            command = payload.get("command")
            if not isinstance(command, str) or command not in {
                "start",
                "pause",
                "resume",
                "advance_to_tick",
                "stop",
            }:
                raise ValueError(
                    "command must be start, pause, resume, advance_to_tick or stop"
                )
            if command != "advance_to_tick" and "target_tick" in payload:
                raise ValueError("target_tick is valid only for advance_to_tick")
            expected_tick = payload.get("expected_tick")
            expected_revision = payload.get("expected_revision")
            if type(expected_tick) is not int or expected_tick < 0:
                raise ValueError("expected_tick must be a non-negative integer")
            if type(expected_revision) is not int or expected_revision < 1:
                raise ValueError("expected_revision must be a positive integer")
            current = self._simulation.observe(run_id, history_limit=1).run
            if current.tick != expected_tick or current.revision != expected_revision:
                body = {
                    "schema_version": self.SCHEMA_VERSION,
                    "request_id": request_id,
                    "run_id": run_id,
                    "accepted": False,
                    "state": current.state,
                    "tick": current.tick,
                    "result_code": "STALE_RUN_VERSION",
                    "message": "The run changed since this command was prepared. Refresh and retry.",
                    "view": self._view(run_id),
                }
                self._remember(request_id, fingerprint, 409, body)
                return 409, body

            advance_payload: dict[str, object] | None = None
            try:
                if command == "start":
                    snapshot = self._simulation.start_run(run_id)
                    code, message = "RUN_STARTED", "The runtime started the run."
                elif command == "pause":
                    snapshot = self._simulation.pause_run(run_id)
                    code, message = "RUN_PAUSED", "The runtime paused the run."
                elif command == "resume":
                    snapshot = self._simulation.resume_run(run_id)
                    code, message = "RUN_RESUMED", "The runtime resumed the run."
                elif command == "stop":
                    snapshot = self._simulation.stop_run(run_id)
                    code, message = "RUN_STOPPED", "The runtime stopped the run."
                else:
                    target_tick = payload.get("target_tick")
                    if type(target_tick) is not int or target_tick < expected_tick:
                        raise ValueError(
                            "target_tick must be an integer at or after the current tick"
                        )
                    backend = self._event_backends.get(run_id)
                    if backend is None:
                        result, observation = self._simulation.advance_run(
                            run_id, target_tick
                        )
                    else:
                        result, observation = backend.advance_to(target_tick)
                    snapshot = observation.run
                    advance_payload = asdict(result)
                    code = "RUN_ADVANCED"
                    message = (
                        "The runtime advanced to exclusive tick boundary "
                        f"{snapshot.tick}."
                    )
            except RuntimeLifecycleError as exc:
                view = self._view(run_id)
                actual_run = view["run"]
                body = {
                    "schema_version": self.SCHEMA_VERSION,
                    "request_id": request_id,
                    "run_id": run_id,
                    "accepted": False,
                    "state": actual_run["state"],
                    "tick": actual_run["tick"],
                    "result_code": exc.code,
                    "message": str(exc),
                    "view": view,
                }
                self._remember(request_id, fingerprint, 409, body)
                return 409, body
            view = self._view(run_id)
            body = {
                "schema_version": self.SCHEMA_VERSION,
                "request_id": request_id,
                "run_id": run_id,
                "accepted": True,
                "state": snapshot.state,
                "tick": snapshot.tick,
                "result_code": code,
                "message": message,
                "payload": advance_payload,
                "view": view,
            }
            self._remember(request_id, fingerprint, 200, body)
            return 200, body

    def list_runs(self) -> dict[str, object]:
        with self._lock:
            runs = [
                asdict(self._simulation.observe(run_id, history_limit=1).run)
                for run_id in self._run_ids
            ]
            return {"schema_version": "sds-run-list-v1", "runs": runs}

    def observe(self, run_id: str, *, cursor: str | None = None) -> dict[str, object]:
        with self._lock:
            return self._view(run_id, cursor=cursor)


def create_local_server(
    service: RuntimeControlService | None = None,
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
) -> ThreadingHTTPServer:
    """Create a loopback-only HTTP server; never expose the model on a LAN."""
    if host not in {"127.0.0.1", "localhost"}:
        raise ValueError("the simulator UI server may bind only to loopback")
    if type(port) is not int or not 0 <= port <= 65535:
        raise ValueError("port must be an integer from 0 through 65535")
    control = service or RuntimeControlService()

    class Handler(BaseHTTPRequestHandler):
        server_version = "SDSLocalUI/1"

        def log_message(self, format: str, *args: Any) -> None:
            # Avoid writing request data or run identifiers to standard output.
            return

        def _send(
            self, status: int, payload: object, content_type: str = "application/json"
        ) -> None:
            if content_type == "application/json":
                body = RuntimeControlService._json(payload).encode("utf-8")
            else:
                body = str(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", f"{content_type}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; connect-src 'self'; style-src 'unsafe-inline'; "
                "script-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

        def _check_local_request(self) -> bool:
            host_header = self.headers.get("Host", "")
            allowed = {
                f"127.0.0.1:{self.server.server_port}",
                f"localhost:{self.server.server_port}",
            }
            if host_header not in allowed:
                self._send(403, {"error": "local host header required"})
                return False
            origin = self.headers.get("Origin")
            if origin:
                parsed = urlsplit(origin)
                if parsed.scheme != "http" or parsed.netloc not in allowed:
                    self._send(403, {"error": "same-origin requests only"})
                    return False
            return True

        def _read_json(self) -> object:
            if self.headers.get_content_type() != "application/json":
                raise ValueError("Content-Type must be application/json")
            length_text = self.headers.get("Content-Length")
            if length_text is None or not length_text.isdigit():
                raise ValueError("Content-Length is required")
            length = int(length_text)
            if length > _MAX_BODY_BYTES:
                raise OverflowError("request body exceeds the size limit")
            raw = self.rfile.read(length)
            try:
                return json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ValueError("request body must contain valid UTF-8 JSON") from exc

        def do_GET(self) -> None:
            if not self._check_local_request():
                return
            parsed = urlsplit(self.path)
            if parsed.path == "/" and not parsed.query:
                self._send(200, render_live_scenario_app(), "text/html")
                return
            if parsed.path == "/api/runs" and not parsed.query:
                self._send(200, control.list_runs())
                return
            match = _RUN_PATH.fullmatch(parsed.path)
            if match:
                try:
                    params = parse_qs(
                        parsed.query, keep_blank_values=True, strict_parsing=True
                    )
                    if set(params) - {"cursor"} or len(params.get("cursor", [])) > 1:
                        raise ValueError("only one cursor query parameter is supported")
                    cursor_values = params.get("cursor", [])
                    cursor = cursor_values[0] if cursor_values else None
                    if cursor is not None and (not cursor or len(cursor) > 128):
                        raise ValueError(
                            "cursor must be non-empty and at most 128 characters"
                        )
                    self._send(200, control.observe(match.group(1), cursor=cursor))
                except ValueError as exc:
                    self._send(400, {"error": str(exc)})
                except KeyError:
                    self._send(404, {"error": "run not found"})
                return
            self._send(404, {"error": "not found"})

        def do_POST(self) -> None:
            if not self._check_local_request():
                return
            try:
                payload = self._read_json()
                if self.path == "/api/runs":
                    status, body = control.create_run(payload)
                else:
                    match = _COMMAND_PATH.fullmatch(self.path)
                    if not match:
                        self._send(404, {"error": "not found"})
                        return
                    status, body = control.command(match.group(1), payload)
                self._send(status, body)
            except OverflowError as exc:
                self._send(413, {"error": str(exc)})
            except ValueError as exc:
                self._send(400, {"error": str(exc)})
            except KeyError:
                self._send(404, {"error": "run not found"})
            except RuntimeLifecycleError as exc:
                body: dict[str, object] = {
                    "schema_version": RuntimeControlService.SCHEMA_VERSION,
                    "accepted": False,
                    "result_code": exc.code,
                    "message": str(exc),
                }
                match = _COMMAND_PATH.fullmatch(self.path)
                if match:
                    try:
                        body["view"] = control.observe(match.group(1))
                    except KeyError:
                        pass
                self._send(409, body)
            except Exception:
                self._send(
                    500, {"error": "runtime command failed; refresh the run state"}
                )

    return ThreadingHTTPServer((host, port), Handler)


def serve_local_ui(*, host: str = "127.0.0.1", port: int = 8765) -> None:
    """Run the local UI until interrupted by the user."""
    server = create_local_server(host=host, port=port)
    print(f"SDS simulator UI listening at http://127.0.0.1:{server.server_port}/")
    print("This server is local to this computer; press Ctrl+C to stop it.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
