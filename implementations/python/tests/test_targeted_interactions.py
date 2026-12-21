"""Tests for V3 interaction-design contrast properties."""

import numpy as np


def test_three_by_three_interaction_contrasts_are_orthogonal():
    linear = np.array([-1.0, 0.0, 1.0])
    quadratic = np.array([1.0, -2.0, 1.0])
    mats = [np.outer(a, b) for a, b in (
        (linear, linear), (linear, quadratic),
        (quadratic, linear), (quadratic, quadratic),
    )]
    flat = np.vstack([m.ravel() for m in mats])
    assert np.linalg.matrix_rank(flat) == 4
    gram = flat @ flat.T
    assert np.allclose(gram - np.diag(np.diag(gram)), 0.0)


def test_oa_screening_design_cannot_identify_all_pairwise_interactions():
    # 27 runs cannot identify a 289-column model (intercept, 12 main effects,
    # and all 66 two-factor interactions); its maximum possible rank is 27.
    rows, columns = 27, 1 + 12 * 2 + 66 * 4
    assert columns == 289
    assert rows < columns
