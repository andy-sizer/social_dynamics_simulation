"""Tests for evidence-gated directed scheduler compatibility."""

import pytest

from social_dynamics_simulation.scheduling.compatibility import (
    CompatibilityMatrixError,
    SwitchCompatibilityMatrix,
)


def test_matrix_starts_with_all_twenty_directed_pairs_not_assessed():
    matrix = SwitchCompatibilityMatrix()
    assert len(matrix.entries) == 20
    assert {entry.status for entry in matrix.entries} == {"NOT_ASSESSED"}
    assert matrix.supported_pairs() == ()


def test_supported_pair_requires_profile_and_test_evidence():
    matrix = SwitchCompatibilityMatrix()
    with pytest.raises(CompatibilityMatrixError, match="feature profile"):
        matrix.assess("fixed_step", "mason_event", "SUPPORTED")
    entry = matrix.assess(
        "fixed_step",
        "mason_event",
        "SUPPORTED",
        feature_profile="basic-discrete-v1",
        evidence_refs=("test_switch_fixed_to_mason_exact_trace",),
    )
    assert entry.status == "SUPPORTED"
    assert matrix.supported_pairs() == (entry,)


def test_unsupported_pair_requires_specific_reason():
    matrix = SwitchCompatibilityMatrix()
    with pytest.raises(CompatibilityMatrixError, match="specific reason"):
        matrix.assess("simpy_process", "fixed_step", "UNSUPPORTED")
    entry = matrix.assess(
        "simpy_process",
        "fixed_step",
        "UNSUPPORTED",
        reason="Legacy generator continuation has no portable process state.",
    )
    assert entry.status == "UNSUPPORTED"


def test_self_pairs_and_unknown_schedulers_are_rejected():
    matrix = SwitchCompatibilityMatrix()
    with pytest.raises(CompatibilityMatrixError, match="unknown scheduler pair"):
        matrix.assess("fixed_step", "fixed_step", "NOT_ASSESSED")
    with pytest.raises(CompatibilityMatrixError, match="unknown scheduler pair"):
        matrix.get("missing", "fixed_step")


def test_not_assessed_pair_cannot_carry_unverified_claims():
    matrix = SwitchCompatibilityMatrix()
    with pytest.raises(CompatibilityMatrixError, match="cannot carry"):
        matrix.assess(
            "fixed_step",
            "mason_event",
            "NOT_ASSESSED",
            feature_profile="basic",
        )


def test_unknown_status_is_rejected():
    matrix = SwitchCompatibilityMatrix()
    with pytest.raises(CompatibilityMatrixError, match="invalid"):
        matrix.assess("fixed_step", "mason_event", "MAYBE")
