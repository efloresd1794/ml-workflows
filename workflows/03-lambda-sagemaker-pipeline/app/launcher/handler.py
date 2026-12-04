"""Lambda that starts one execution of the training pipeline and returns its ARN."""

import os
import re
import uuid

import boto3

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def build_request(event: dict, env: dict) -> dict:
    input_uri = event.get("input_uri") or env["DEFAULT_INPUT_URI"]
    max_rmse = str(event.get("max_rmse") or env["DEFAULT_MAX_RMSE"])
    if not input_uri.startswith("s3://"):
        raise ValueError("input_uri must be an s3:// URI")
    float(max_rmse)  # raises ValueError when not a number

    run_name = event.get("date") or "manual"
    if run_name != "manual" and not DATE_RE.match(run_name):
        raise ValueError("date must be YYYY-MM-DD")

    return {
        "PipelineName": env["PIPELINE_NAME"],
        "PipelineExecutionDisplayName": f"{run_name}-{uuid.uuid4().hex[:8]}",
        "PipelineParameters": [
            {"Name": "InputUri", "Value": input_uri},
            {"Name": "MaxRmse", "Value": max_rmse},
        ],
    }


def handler(event, context):
    request = build_request(event or {}, dict(os.environ))
    response = boto3.client("sagemaker").start_pipeline_execution(**request)
    return {
        "statusCode": 202,
        "pipeline_execution_arn": response["PipelineExecutionArn"],
    }
