import pytest

from conftest import load_handler

build_request = load_handler("launcher").build_request

ENV = {
    "PIPELINE_NAME": "mlw-03-training-pipeline",
    "DEFAULT_INPUT_URI": "s3://bucket/input/",
    "DEFAULT_MAX_RMSE": "1.0",
}


def test_payload_overrides_defaults():
    request = build_request({"input_uri": "s3://other/x/", "max_rmse": "0.8", "date": "2026-03-01"}, ENV)
    assert request["PipelineName"] == "mlw-03-training-pipeline"
    assert request["PipelineExecutionDisplayName"].startswith("2026-03-01-")
    assert {"Name": "InputUri", "Value": "s3://other/x/"} in request["PipelineParameters"]
    assert {"Name": "MaxRmse", "Value": "0.8"} in request["PipelineParameters"]


def test_defaults_are_used_when_payload_is_empty():
    request = build_request({}, ENV)
    assert {"Name": "InputUri", "Value": "s3://bucket/input/"} in request["PipelineParameters"]


@pytest.mark.parametrize("event", [{"input_uri": "https://x"}, {"max_rmse": "abc"}, {"date": "bad"}])
def test_invalid_payloads_are_rejected(event):
    with pytest.raises(ValueError):
        build_request(event, ENV)
