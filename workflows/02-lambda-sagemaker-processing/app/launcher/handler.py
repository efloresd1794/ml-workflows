"""Lambda that starts one SageMaker Processing job per request. It does not run the training itself."""

import os
import re
import uuid
from datetime import datetime, timezone

import boto3

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MAX_JOB_NAME = 63


def build_job_request(event: dict, env: dict, suffix: str) -> dict:
    input_uri = event.get("input_uri")
    if not isinstance(input_uri, str) or not input_uri.startswith("s3://"):
        raise ValueError("input_uri must be an s3:// URI")

    run_date = event.get("date") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if not DATE_RE.match(run_date):
        raise ValueError("date must be YYYY-MM-DD")

    job_name = f"{env['JOB_PREFIX']}-{run_date}-{suffix}"
    if len(job_name) > MAX_JOB_NAME:
        raise ValueError("job name too long; shorten JOB_PREFIX")

    return {
        "ProcessingJobName": job_name,
        "RoleArn": env["SAGEMAKER_ROLE_ARN"],
        "AppSpecification": {
            "ImageUri": env["IMAGE_URI"],
            "ContainerEntrypoint": ["python3", "/opt/ml/code/train.py"],
        },
        "ProcessingInputs": [
            {
                "InputName": "raw",
                "S3Input": {
                    "S3Uri": input_uri,
                    "LocalPath": "/opt/ml/processing/input",
                    "S3DataType": "S3Prefix",
                    "S3InputMode": "File",
                    "S3DataDistributionType": "FullyReplicated",
                },
            }
        ],
        "ProcessingOutputConfig": {
            "Outputs": [
                {
                    "OutputName": "model",
                    "S3Output": {
                        "S3Uri": f"s3://{env['OUTPUT_BUCKET']}/{env['OUTPUT_PREFIX']}/{run_date}/",
                        "LocalPath": "/opt/ml/processing/output",
                        "S3UploadMode": "EndOfJob",
                    },
                }
            ]
        },
        "ProcessingResources": {
            "ClusterConfig": {
                "InstanceCount": 1,
                "InstanceType": env.get("INSTANCE_TYPE", "ml.m5.large"),
                "VolumeSizeInGB": 10,
            }
        },
        "StoppingCondition": {
            "MaxRuntimeInSeconds": int(env.get("MAX_RUNTIME_SECONDS", "1800")),
        },
    }


def handler(event, context):
    request = build_job_request(event, dict(os.environ), uuid.uuid4().hex[:8])
    response = boto3.client("sagemaker").create_processing_job(**request)
    return {
        "statusCode": 202,
        "processing_job_name": request["ProcessingJobName"],
        "processing_job_arn": response["ProcessingJobArn"],
    }
