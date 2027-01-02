"""Tests for the loopback live runtime-control adapter."""

from __future__ import annotations

import json
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest


from social_dynamics_simulation.ui.ui_live_scenario import render_live_scenario_app
from social_dynamics_simulation.ui.ui_observation_contracts import EventObservation
from social_dynamics_simulation.ui.ui_runtime_control import (
    RuntimeControlService,
    create_local_server,
)


pytestmark = [pytest.mark.fast, pytest.mark.integration]


def create_payload(request_id: str = "create-1") -> dict[str, object]:
    return {"request_id": request_id, "rng_seed": 42}


def test_create_run_returns_runtime_owned_initial_observation():
    service = RuntimeControlService()

    status, result = service.create_run(create_payload())

    assert status == 201
    assert result["schema_version"] == "sds-command-result-v1"
    assert result["accepted"] is True
    assert result["state"] == "created"
    assert result["tick"] == 0
    view = result["view"]
    assert view["schema_version"] == "sds-live-run-view-v1"
    assert view["run"]["run_id"] == result["run_id"]
    assert view["environment"]["tick"] == view["run"]["tick"]
    assert view["environment"]["world"]["layers"]
    assert view["manifest"]["schema_version"] == "sds-run-manifest-v3"
    assert view["manifest"]["run_id"] == result["run_id"]
    assert view["manifest"]["handler_versions_used"] == {}
    assert view["manifest"]["rng"]["root_seed"] == "42"
    json.dumps(result, allow_nan=False)


def test_live_view_exposes_versions_of_handlers_used_by_event_plan():
    service = RuntimeControlService()
    payload = {
        "request_id": "create-event-plan",
        "rng_seed": 42,
        "event_plan": [
            {
                "event_id": "rainfall-1",
                "event_type": "rainfall_pulse",
                "tick": 0,
                "payload": {"rainfall_mm": 2.0},
            }
        ],
    }

    status, result = service.create_run(payload)

    assert status == 201
    manifest = result["view"]["manifest"]
    assert manifest["schema_version"] == "sds-run-manifest-v3"
    assert "rainfall_pulse" in manifest["handler_versions_used"]
    assert manifest["handler_versions_used"]["rainfall_pulse"]
    json.dumps(result, allow_nan=False)


def test_live_commands_delegate_state_and_time_to_runtime():
    service = RuntimeControlService()
    _, created = service.create_run(create_payload())
    run_id = created["run_id"]

    _, started = service.command(
        run_id,
        {
            "request_id": "start-1",
            "command": "start",
            "expected_tick": 0,
            "expected_revision": created["view"]["run"]["revision"],
        },
    )
    assert started["state"] == "running"

    _, advanced = service.command(
        run_id,
        {
            "request_id": "advance-1",
            "command": "advance_to_tick",
            "expected_tick": started["view"]["run"]["tick"],
            "expected_revision": started["view"]["run"]["revision"],
            "target_tick": 2,
        },
    )
    assert advanced["tick"] == 2
    assert advanced["payload"]["resulting_tick"] == 2
    assert advanced["view"]["environment"]["tick"] == 2

    _, paused = service.command(
        run_id,
        {
            "request_id": "pause-1",
            "command": "pause",
            "expected_tick": 2,
            "expected_revision": advanced["view"]["run"]["revision"],
        },
    )
    assert paused["state"] == "paused"
    _, resumed = service.command(
        run_id,
        {
            "request_id": "resume-1",
            "command": "resume",
            "expected_tick": 2,
            "expected_revision": paused["view"]["run"]["revision"],
        },
    )
    assert resumed["state"] == "running"
    _, stopped = service.command(
        run_id,
        {
            "request_id": "stop-1",
            "command": "stop",
            "expected_tick": 2,
            "expected_revision": resumed["view"]["run"]["revision"],
        },
    )
    assert stopped["state"] == "stopped"
    assert stopped["tick"] == 2


def test_stale_tick_is_rejected_without_mutating_the_run():
    service = RuntimeControlService()
    _, created = service.create_run(create_payload())
    run_id = created["run_id"]

    status, result = service.command(
        run_id,
        {
            "request_id": "stale-1",
            "command": "start",
            "expected_tick": 0,
            "expected_revision": created["view"]["run"]["revision"] + 1,
        },
    )

    assert status == 409
    assert result["accepted"] is False
    assert result["result_code"] == "STALE_RUN_VERSION"
    assert result["view"]["run"]["state"] == "created"
    assert result["view"]["run"]["tick"] == 0


def test_request_id_makes_retries_idempotent_and_detects_reuse():
    service = RuntimeControlService()
    _, first = service.create_run(create_payload())
    _, retry = service.create_run(create_payload())
    assert retry["run_id"] == first["run_id"]

    status, conflict = service.create_run({"request_id": "create-1", "rng_seed": 43})
    assert status == 409
    assert conflict["result_code"] == "REQUEST_ID_REUSED"


def test_retried_advance_does_not_advance_twice():
    service = RuntimeControlService()
    _, created = service.create_run(create_payload())
    run_id = created["run_id"]
    _, started = service.command(
        run_id,
        {
            "request_id": "start-1",
            "command": "start",
            "expected_tick": 0,
            "expected_revision": created["view"]["run"]["revision"],
        },
    )
    request = {
        "request_id": "advance-retry",
        "command": "advance_to_tick",
        "expected_tick": 0,
        "expected_revision": started["view"]["run"]["revision"],
        "target_tick": 2,
    }

    _, first = service.command(run_id, request)
    _, retry = service.command(run_id, request)

    assert first == retry
    assert retry["tick"] == 2


def test_invalid_runtime_transition_is_not_reported_as_accepted():
    service = RuntimeControlService()
    _, created = service.create_run(create_payload())

    status, result = service.command(
        created["run_id"],
        {
            "request_id": "pause-created",
            "command": "pause",
            "expected_tick": 0,
            "expected_revision": created["view"]["run"]["revision"],
        },
    )
    assert status == 409
    assert result["accepted"] is False
    assert result["result_code"] == "INVALID_TRANSITION"
    assert result["view"]["run"]["state"] == "created"


def test_local_http_server_serves_ui_and_accepts_runtime_commands():
    service = RuntimeControlService()
    server = create_local_server(service, port=0)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    root = f"http://127.0.0.1:{server.server_port}"
    try:
        with urlopen(root + "/", timeout=3) as response:
            page = response.read().decode("utf-8")
            assert response.status == 200
            assert "Create demo run" in page
            assert "Advance to exclusive tick boundary" in page
            assert "millimetres per model tick interval" in page
            assert "Spatial soil properties" in page
            assert "Run provenance" in page
            assert "renderRunManifest" in page
            assert "Immutable manifest captured by the runtime" in page
            assert "/api/runs/" in page

        request = Request(
            root + "/api/runs",
            data=json.dumps(create_payload("http-create")).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=3) as response:
            created = json.loads(response.read())
            assert response.status == 201
        run_id = created["run_id"]
        with urlopen(root + "/api/runs", timeout=3) as response:
            listed = json.loads(response.read())
            assert listed["runs"][-1]["run_id"] == run_id

        command = Request(
            root + f"/api/runs/{run_id}/commands",
            data=json.dumps(
                {
                    "request_id": "http-start",
                    "command": "start",
                    "expected_tick": 0,
                    "expected_revision": created["view"]["run"]["revision"],
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(command, timeout=3) as response:
            started = json.loads(response.read())
            assert started["state"] == "running"

        with urlopen(root + f"/api/runs/{run_id}", timeout=3) as response:
            observed = json.loads(response.read())
            assert observed["run"]["state"] == "running"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_local_server_rejects_non_loopback_bind_address():
    with pytest.raises(ValueError, match="loopback"):
        create_local_server(host="0.0.0.0")


def test_http_server_rejects_cross_origin_and_wrong_host_headers():
    server = create_local_server(port=0)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    root = f"http://127.0.0.1:{server.server_port}"
    try:
        request = Request(
            root + "/",
            headers={"Host": "example.com"},
        )
        with pytest.raises(HTTPError) as error:
            urlopen(request, timeout=3)
        assert error.value.code == 403
        error.value.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_live_ui_renders_runtime_owned_storm_and_water_diagnostics():
    service = RuntimeControlService()
    _, created = service.create_run(create_payload("conditions-create"))
    run_id = created["run_id"]
    _, started = service.command(
        run_id,
        {
            "request_id": "conditions-start",
            "command": "start",
            "expected_tick": 0,
            "expected_revision": created["view"]["run"]["revision"],
        },
    )
    _, advanced = service.command(
        run_id,
        {
            "request_id": "conditions-advance",
            "command": "advance_to_tick",
            "expected_tick": 0,
            "expected_revision": started["view"]["run"]["revision"],
            "target_tick": 2,
        },
    )

    records = advanced["view"]["history"]["records"]
    process = next(
        record["observation"]
        for record in reversed(records)
        if record["kind"] == "process"
        and record["observation"]["process_id"] == "environmental-water-step"
    )
    diagnostics = json.loads(process["diagnostics_json"])
    assert diagnostics["storm_active"] is True
    assert diagnostics["storm_centre_before"] != diagnostics["storm_centre_after"]
    assert "water_balance_error_mm" in diagnostics

    page = render_live_scenario_app()
    assert "Storm and water conditions" in page
    assert "Latest completed environmental interval" in page
    assert "Storm centre after interval" in page
    assert "Runoff cell-depth sum" in page
    assert "Reported water-balance error" in page
    assert "Rainfall input (cell-depth sum)" in page
    assert "Evapotranspiration demand (cell-depth sum)" in page
    assert "renderConditions();" in page


def test_history_pages_are_available_through_service_cursor():
    service = RuntimeControlService()
    _, created = service.create_run(create_payload())
    run_id = created["run_id"]
    for index in range(501):
        service._simulation.record_event(
            run_id,
            EventObservation(
                schema_version="sds-event-observation-v1",
                event_id=f"event-{index}",
                run_id=run_id,
                tick=0,
                event_type="test",
                label=f"Event {index}",
                source_subsystem="test",
                data_schema_version="test-v1",
                data_json="{}",
            ),
        )
    first = service.observe(run_id)
    assert len(first["history"]["records"]) == 500
    assert first["history"]["has_more"] is True
    second = service.observe(run_id, cursor=first["history"]["next_cursor"])
    assert len(second["history"]["records"]) == 1
    assert second["history"]["records"][0]["sequence"] == 500
    assert second["history"]["has_more"] is False
    assert second["history"]["next_cursor"] is None


def test_run_list_includes_all_runs_retained_by_the_service():
    service = RuntimeControlService()
    run_ids = []
    for index in range(55):
        _, created = service.create_run(
            {"request_id": f"create-{index}", "rng_seed": index}
        )
        run_ids.append(created["run_id"])
    listed = service.list_runs()["runs"]
    assert len(listed) == 55
    assert [run["run_id"] for run in listed] == run_ids


def test_http_history_cursor_and_run_selection_endpoints():
    service = RuntimeControlService()
    server = create_local_server(service, port=0)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    root = f"http://127.0.0.1:{server.server_port}"
    try:
        created_ids = []
        for index in range(2):
            request = Request(
                root + "/api/runs",
                data=json.dumps(
                    {"request_id": f"http-create-{index}", "rng_seed": index}
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(request, timeout=3) as response:
                created_ids.append(json.loads(response.read())["run_id"])
        with urlopen(root + "/api/runs", timeout=3) as response:
            listed = json.loads(response.read())
        assert [run["run_id"] for run in listed["runs"]] == created_ids
        with pytest.raises(HTTPError) as error:
            urlopen(root + f"/api/runs/{created_ids[0]}?cursor=invalid", timeout=3)
        assert error.value.code == 400
        error.value.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_create_run_can_select_rainfall_river_floodplain_scenario():
    service = RuntimeControlService()
    status, created = service.create_run(
        {"request_id": "create-river-floodplain", "scenario_id": "river_floodplain"}
    )
    assert status == 201
    assert "rainfall-to-river-to-floodplain" in created["message"]
    layer_ids = [item["layer_id"] for item in created["view"]["environment"]["rasters"]]
    assert "floodplain_water_depth" in layer_ids
    assert "floodplain_inundation_extent" in layer_ids


def test_create_run_can_select_spatial_soil_properties_scenario():
    service = RuntimeControlService()
    status, created = service.create_run(
        {"request_id": "create-spatial-soil", "scenario_id": "spatial_soil"}
    )

    assert status == 201
    assert "cell-wise infiltration and storage capacities" in created["message"]
    rasters = {
        item["layer_id"]: item for item in created["view"]["environment"]["rasters"]
    }
    assert rasters["infiltration_capacity"]["semantic"] == "infiltration_capacity"
    assert rasters["infiltration_capacity"]["unit"] == "mm"
    assert rasters["soil_water_capacity"]["semantic"] == "soil_water_capacity"
    assert rasters["soil_water_capacity"]["unit"] == "mm"
    assert (
        len(
            {
                value
                for row in rasters["infiltration_capacity"]["values"]
                for value in row
            }
        )
        == 2
    )
    assert (
        len(
            {value for row in rasters["soil_water_capacity"]["values"] for value in row}
        )
        == 2
    )


def test_create_run_accepts_custom_storm_event_handler_plan():
    service = RuntimeControlService()
    status, created = service.create_run(
        {
            "request_id": "custom-storm-plan",
            "scenario_id": "river_floodplain",
            "event_plan": [
                {
                    "event_id": "storm-start",
                    "event_type": "storm_lifecycle",
                    "tick": 0,
                    "payload": {"action": "start"},
                },
                {
                    "event_id": "storm-intensify",
                    "event_type": "storm_lifecycle",
                    "tick": 2,
                    "payload": {
                        "action": "intensity_change",
                        "intensity_multiplier": 1.5,
                    },
                },
                {
                    "event_id": "storm-end",
                    "event_type": "storm_lifecycle",
                    "tick": 4,
                    "payload": {"action": "end"},
                },
            ],
        }
    )

    assert status == 201
    run_id = created["run_id"]
    _, started = service.command(
        run_id,
        {
            "request_id": "custom-storm-start",
            "command": "start",
            "expected_tick": 0,
            "expected_revision": created["view"]["run"]["revision"],
        },
    )
    _, advanced = service.command(
        run_id,
        {
            "request_id": "custom-storm-advance",
            "command": "advance_to_tick",
            "expected_tick": 0,
            "expected_revision": started["view"]["run"]["revision"],
            "target_tick": 5,
        },
    )
    events = [
        record["observation"]["event_type"]
        for record in advanced["view"]["history"]["records"]
        if record["kind"] == "event"
    ]
    assert events == [
        "storm_started",
        "storm_intensity_changed",
        "storm_ended",
    ]


@pytest.mark.parametrize(
    "event_plan",
    [
        [],
        [{"event_id": "x", "event_type": "flood", "tick": 0, "payload": {}}],
        [
            {
                "event_id": "same",
                "event_type": "storm_lifecycle",
                "tick": 0,
                "payload": {"action": "start"},
            },
            {
                "event_id": "same",
                "event_type": "storm_lifecycle",
                "tick": 1,
                "payload": {"action": "end"},
            },
        ],
    ],
)
def test_create_run_rejects_invalid_custom_event_handler_plan(event_plan):
    service = RuntimeControlService()
    with pytest.raises(ValueError):
        service.create_run(
            {
                "request_id": "invalid-event-plan",
                "scenario_id": "valley_storm",
                "event_plan": event_plan,
            }
        )


def test_live_ui_exposes_structured_environmental_event_authoring():
    page = render_live_scenario_app()
    assert 'aria-label="Environmental event authoring"' in page
    assert 'id="event-type"' in page
    assert 'id="event-id"' in page
    assert 'id="event-tick"' in page
    assert 'id="event-storm-id"' in page
    assert "Start typhoon / tropical cyclone" in page
    assert "Update tropical cyclone track" in page
    assert 'id="field-storm-identity"' in page
    assert 'id="field-storm-initial"' in page
    assert 'id="storm-centre-row"' in page
    assert 'id="storm-centre-column"' in page
    assert 'id="storm-radius"' in page
    assert 'id="storm-peak-rainfall"' in page
    assert 'id="storm-composition-policy"' in page
    assert "Use cell-wise maximum" in page
    assert 'storm_id: byId("event-storm-id").value.trim()' in page
    assert 'id="add-event"' in page
    assert "Duplicate" in page
    assert "duplicateEvent(index)" in page
    assert 'id="event-plan-list"' in page
    assert 'id="event-plan-timeline"' in page
    assert "event-tick-group" in page
    assert "event-track-preview" in page
    assert 'id="event-plan"' in page  # advanced JSON remains available
    assert 'id="track-row"' in page
    assert 'id="track-column-velocity"' in page
    assert 'id="event-rainfall"' in page
    assert 'id="event-rainfall-grid"' in page
    assert 'id="field-drought"' in page
    assert 'id="drought-precipitation-multiplier"' in page
    assert 'id="drought-et-demand"' in page
    assert "drought_lifecycle" in page
    assert "storm_track_update" in page
    assert "spatial_rainfall_pulse" in page
    for event_type in (
        "river_flood_event",
        "tsunami_event",
        "storm_surge_event",
        "volcanic_eruption",
        "earthquake_event",
        "wildfire_event",
    ):
        assert event_type in page
    assert 'id="hazard-cells"' in page
    assert 'id="hazard-action"' in page
    assert 'id="field-river-flood"' in page
    assert 'id="field-tsunami"' in page
    assert 'id="field-storm-surge"' in page
    assert 'id="field-volcano"' in page
    assert 'id="field-earthquake"' in page
    assert 'id="field-wildfire"' in page
    assert "planned event footprint/track" in page
    assert "click grid cells to toggle the affected footprint" in page
    assert "cells.push([row, column])" in page
    assert "ensureEventEntriesCurrent();" in page
    assert 'byId("event-plan").addEventListener("change"' in page
    assert 'id="target-tick" type="number" min="0" max="500"' in page
    assert "payload.event_plan = JSON.parse(eventPlanText)" in page
    assert 'id="load-stress-plan"' in page
    assert "loadSevenFamilyStressPlan" in page
    assert "Loaded 21 events across all seven families" in page
    assert "cyclone-000-start" in page
    assert "wildfire-" in page


def test_live_ui_event_builder_supports_independent_storm_identity():
    page = render_live_scenario_app()
    assert "independently identified by storm ID" in page
    assert "composition policy" in page
    assert "not latitude/longitude" in page
    assert "exactly match the selected demo-world dimensions" in page


def test_live_runtime_api_accepts_and_executes_rainfall_pulse_handler():
    service = RuntimeControlService()
    status, created = service.create_run(
        {
            "request_id": "custom-rainfall-plan",
            "scenario_id": "river_floodplain",
            "event_plan": [
                {
                    "event_id": "rain-pulse",
                    "event_type": "rainfall_pulse",
                    "tick": 0,
                    "payload": {"rainfall_mm": 10.0},
                }
            ],
        }
    )
    assert status == 201
    run_id = created["run_id"]
    _, started = service.command(
        run_id,
        {
            "request_id": "custom-rainfall-start",
            "command": "start",
            "expected_tick": 0,
            "expected_revision": created["view"]["run"]["revision"],
        },
    )
    _, advanced = service.command(
        run_id,
        {
            "request_id": "custom-rainfall-advance",
            "command": "advance_to_tick",
            "expected_tick": 0,
            "expected_revision": started["view"]["run"]["revision"],
            "target_tick": 1,
        },
    )
    events = [
        record["observation"]
        for record in advanced["view"]["history"]["records"]
        if record["kind"] == "event"
    ]
    assert any(item["event_type"] == "rainfall_pulse_applied" for item in events)
    processes = [
        record["observation"]
        for record in advanced["view"]["history"]["records"]
        if record["kind"] == "process"
    ]
    assert any(
        item["process_name"] == "rainfall_river_floodplain_coupling"
        for item in processes
    )


def test_live_runtime_api_rejects_unknown_storm_composition_policy():
    service = RuntimeControlService()
    with pytest.raises(ValueError, match="storm_composition_policy"):
        service.create_run(
            {
                "request_id": "invalid-storm-composition",
                "storm_composition_policy": "capped",
                "event_plan": [
                    {
                        "event_id": "start",
                        "event_type": "storm_lifecycle",
                        "tick": 0,
                        "payload": {"action": "start"},
                    },
                    {
                        "event_id": "end",
                        "event_type": "storm_lifecycle",
                        "tick": 2,
                        "payload": {"action": "end"},
                    },
                ],
            }
        )
