"""Pipeline Lambda step: the quality gate. Raises when the model is worse than the threshold.

Raising fails the Validate step, so the whole pipeline execution is marked Failed and the
job_alerts topic fires. A passing run returns the RMSE as a string output.
"""

import json
import os

import boto3


def evaluate(metrics: dict, max_rmse: float) -> str:
    rmse = float(metrics["rmse"])
    if rmse > max_rmse:
        raise RuntimeError(f"rmse {rmse:.4f} is above the threshold {max_rmse}")
    return f"{rmse:.6f}"


def handler(event, context):
    bucket = event.get("bucket") or os.environ["BUCKET"]
    key = f"runs/{event['run_id']}/train/metrics.json"
    body = boto3.client("s3").get_object(Bucket=bucket, Key=key)["Body"].read()
    return {"rmse": evaluate(json.loads(body), float(event["max_rmse"]))}
