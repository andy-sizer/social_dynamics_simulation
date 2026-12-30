"""Smoke test for the direct-source Haiyan IBTrACS validation utility."""

import json
import pathlib
import runpy
import sys


def test_haiyan_ibtracs_validation_script_checks_real_excerpt(
    tmp_path, monkeypatch
):
    fixture = (
        pathlib.Path(__file__).parent
        / "fixtures"
        / "ibtracs_v04r01_haiyan_excerpt.csv"
    )
    output = tmp_path / "report"
    script_path = (
        pathlib.Path(__file__).parents[1]
        / "scripts"
        / "validate_haiyan_ibtracs_source.py"
    )
    namespace = runpy.run_path(str(script_path))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            str(script_path),
            "--source",
            str(fixture),
            "--output",
            str(output),
        ],
    )

    namespace["main"]()

    report = json.loads(
        (output / "haiyan_ibtracs_ingestion_report.json").read_text(
            encoding="utf-8"
        )
    )
    assert report["status"] == "passed"
    assert report["series"]["USA"]["observation_count"] == 2
    assert report["series"]["WMO"]["observation_count"] == 2
    assert report["series"]["USA"]["row_by_row_source_comparison"] == "passed"
    assert report["series"]["WMO"]["row_by_row_source_comparison"] == "passed"
