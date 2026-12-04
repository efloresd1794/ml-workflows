"""Lambda entry point: read a CSV from S3, score every row, write predictions back."""

import json
import logging
import os
import re
from datetime import datetime

import boto3

from scoring import load_model, score_csv

logger = logging.getLogger()
logger.setLevel(logging.INFO)

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_event(event: dict) -> dict:
    input_key = event.get("input_key")
    run_date = event.get("date")
    if not isinstance(input_key, str) or not input_key:
        raise ValueError("input_key is required")
    if not isinstance(run_date, str) or not DATE_RE.match(run_date):
        raise ValueError("date is required as YYYY-MM-DD")
    datetime.strptime(run_date, "%Y-%m-%d")  # rejects impossible dates
    return {"input_key": input_key, "date": run_date}


def run(event: dict, s3, bucket: str, output_prefix: str, model_text: str) -> dict:
    params = parse_event(event)
    body = s3.get_object(Bucket=bucket, Key=params["input_key"])["Body"].read().decode()

    predictions = score_csv(load_model(model_text), body)

    output_key = f"{output_prefix}/{params['date']}/predictions.json"
    payload = {"date": params["date"], "count": len(predictions), "predictions": predictions}
    s3.put_object(
        Bucket=bucket,
        Key=output_key,
        Body=json.dumps(payload).encode(),
        ContentType="application/json",
    )
    logger.info("scored %s rows from %s", len(predictions), params["input_key"])
    return {"statusCode": 200, "output_key": output_key, "count": len(predictions)}


def handler(event, context):
    with open(os.environ.get("MODEL_PATH", "/var/task/model.json")) as handle:
        model_text = handle.read()
    return run(
        event,
        boto3.client("s3"),
        os.environ["OUTPUT_BUCKET"],
        os.environ.get("OUTPUT_PREFIX", "predictions"),
        model_text,
    )
