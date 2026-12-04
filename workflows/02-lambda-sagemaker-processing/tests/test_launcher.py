from unittest.mock import patch

import pytest

from handler import build_job_request, handler

ENV = {
    "IMAGE_URI": "123.dkr.ecr.us-east-2.amazonaws.com/repo:latest",
    "SAGEMAKER_ROLE_ARN": "arn:aws:iam::123:role/job",
    "OUTPUT_BUCKET": "bucket",
    "OUTPUT_PREFIX": "models",
    "JOB_PREFIX": "mlw-02",
    "INSTANCE_TYPE": "ml.m5.large",
    "MAX_RUNTIME_SECONDS": "900",
}


def test_request_points_at_input_and_output_prefixes():
    request = build_job_request({"input_uri": "s3://bucket/input/", "date": "2026-03-01"}, ENV, "abc12345")
    assert request["ProcessingJobName"] == "mlw-02-2026-03-01-abc12345"
    assert request["ProcessingInputs"][0]["S3Input"]["S3Uri"] == "s3://bucket/input/"
    assert request["ProcessingOutputConfig"]["Outputs"][0]["S3Output"]["S3Uri"] == "s3://bucket/models/2026-03-01/"
    assert request["StoppingCondition"]["MaxRuntimeInSeconds"] == 900
    assert request["AppSpecification"]["ContainerEntrypoint"][-1] == "/opt/ml/code/train.py"


@pytest.mark.parametrize(
    "event",
    [{}, {"input_uri": "https://x"}, {"input_uri": "s3://b/", "date": "03/01/2026"}],
)
def test_invalid_requests_are_rejected(event):
    with pytest.raises(ValueError):
        build_job_request(event, ENV, "abc12345")


def test_handler_starts_a_processing_job(monkeypatch):
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    with patch("handler.boto3.client") as client:
        client.return_value.create_processing_job.return_value = {"ProcessingJobArn": "arn:job"}
        result = handler({"input_uri": "s3://bucket/input/", "date": "2026-03-01"}, None)
    assert result["statusCode"] == 202
    assert result["processing_job_arn"] == "arn:job"
    client.return_value.create_processing_job.assert_called_once()
