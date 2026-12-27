"""Smoke tests for the non-gating run RNG benchmark harness."""

from benchmarks.benchmark_run_rng import run_benchmarks


def test_rng_benchmark_reports_repeatable_cases_and_environment_metadata():
    report = run_benchmarks(seed=42, draws=24, repeats=2)

    assert report["schema_version"] == "sds-rng-benchmark-v1"
    assert report["algorithm_id"] == "philox4x64"
    assert report["seed"] == "42"
    assert report["draws"] == 24
    assert report["repeats"] == 2
    assert report["snapshot_stream_count"] == 24
    assert report["python_version"]
    assert report["platform"]
    assert set(report["cases"]) == {
        "reused_stream_uint64",
        "named_stream_lookup_and_uint64",
        "per_entity_stream_create_and_uint64",
        "materialized_stream_snapshot_json",
    }
    for result in report["cases"].values():
        assert result["operations"] > 0
        assert result["median_seconds"] > 0
        assert result["operations_per_second"] > 0
        assert len(result["checksum_hex"]) == 16
        assert len(result["samples_seconds"]) == 2
