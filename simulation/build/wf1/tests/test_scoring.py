import pytest

from scoring import load_model, score_csv, score_row

MODEL = {"intercept": 1.0, "weights": {"price": -2.0, "stock": 0.5}}


def test_score_row_is_linear():
    assert score_row(MODEL, {"price": "3", "stock": "4"}) == pytest.approx(1 - 6 + 2)


def test_missing_feature_raises():
    with pytest.raises(KeyError):
        score_row(MODEL, {"price": "3"})


def test_score_csv_keeps_row_order():
    text = "price,stock\n1,0\n2,2\n"
    assert score_csv(MODEL, text) == [
        {"row": 0, "score": -1.0},
        {"row": 1, "score": -2.0},
    ]


def test_load_model_requires_intercept_and_weights():
    with pytest.raises(ValueError):
        load_model('{"weights": {}}')
