import json
from unittest.mock import MagicMock

import pytest

import handler

MODEL_TEXT = json.dumps({"intercept": 0.0, "weights": {"price": 2.0}})


def fake_s3(csv_text: str):
    s3 = MagicMock()
    s3.get_object.return_value = {"Body": MagicMock(read=lambda: csv_text.encode())}
    return s3


def test_run_writes_predictions_under_date_prefix():
    s3 = fake_s3("price\n1\n2\n")
    result = handler.run(
        {"input_key": "input/a.csv", "date": "2026-01-15"},
        s3, "bucket", "predictions", MODEL_TEXT,
    )
    assert result == {"statusCode": 200, "output_key": "predictions/2026-01-15/predictions.json", "count": 2}
    kwargs = s3.put_object.call_args.kwargs
    assert kwargs["Key"] == "predictions/2026-01-15/predictions.json"
    assert json.loads(kwargs["Body"])["predictions"][1]["score"] == 4.0


@pytest.mark.parametrize(
    "event",
    [
        {"date": "2026-01-15"},
        {"input_key": "input/a.csv"},
        {"input_key": "input/a.csv", "date": "15-01-2026"},
        {"input_key": "input/a.csv", "date": "2026-02-30"},
    ],
)
def test_invalid_events_are_rejected(event):
    with pytest.raises(ValueError):
        handler.run(event, fake_s3("price\n1\n"), "bucket", "predictions", MODEL_TEXT)
