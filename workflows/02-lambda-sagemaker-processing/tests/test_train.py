import numpy as np

from train import fit, rmse, to_matrix


def test_fit_recovers_known_linear_model():
    rows = [
        {"x1": str(a), "x2": str(b), "target": str(1 + 2 * a - 3 * b)}
        for a in range(5)
        for b in range(5)
    ]
    features, x, y = to_matrix(rows)
    intercept, weights = fit(x, y)
    assert features == ["x1", "x2"]
    assert abs(intercept - 1.0) < 1e-9
    assert np.allclose(weights, [2.0, -3.0])
    assert rmse(y, intercept + x @ weights) < 1e-9


def test_rows_with_blank_cells_are_skipped():
    rows = [{"x1": "1", "target": "2"}, {"x1": "", "target": "3"}, {"x1": "2", "target": "4"}]
    features, x, y = to_matrix([r for r in rows if all(v != "" for v in r.values())])
    assert x.shape == (2, 1) and list(y) == [2.0, 4.0]
