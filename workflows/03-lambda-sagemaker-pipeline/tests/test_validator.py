import pytest

from conftest import load_handler

evaluate = load_handler("validator").evaluate


def test_passing_run_returns_rmse():
    assert evaluate({"rmse": 0.5}, 1.0) == "0.500000"


def test_failing_run_raises_so_the_pipeline_fails():
    with pytest.raises(RuntimeError, match="above the threshold"):
        evaluate({"rmse": 2.0}, 1.0)
