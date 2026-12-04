"""Workflows 2 and 3 on moto (SageMaker is a paid feature in LocalStack).

The launcher handlers, the rendered pipeline JSON and the container scripts are the real code.
Only the AWS control plane is mocked.

Limitations (not a substitute for AWS):
- SageMaker is not in LocalStack's free tier, so moto stands in for the control plane.
- The Processing and Pipeline containers are not run by SageMaker; train.py, preprocess.py and
  the validator run locally with the same inputs the job would receive.
- moto does not validate the pipeline definition against the SageMaker schema; it only stores it.
- IAM policies are not enforced here; they are checked by terraform plan, not by this script.
"""

import csv
import json
import os
import random
import string
import subprocess
import sys
import tempfile
from pathlib import Path

import boto3
from moto import mock_aws

ROOT = Path(__file__).resolve().parents[1] / "workflows"
REGION = "us-east-2"
BUCKET = "mlw-sim-bucket"
ROLE = "arn:aws:iam::123456789012:role/mlw-job"


def load(workflow: str, folder: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"{folder}_handler", ROOT / workflow / "app" / folder / "handler.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def dataset(path: Path, rows: int = 200, dirty: bool = False) -> None:
    rnd = random.Random(7)
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["price", "competitor_price", "stock", "target"])
        for _ in range(rows):
            price, comp, stock = rnd.uniform(5, 50), rnd.uniform(5, 50), rnd.randint(0, 40)
            target = 1.5 - 0.8 * price + 0.6 * comp + 0.02 * stock + rnd.gauss(0, 0.05)
            blank = dirty and rnd.random() < 0.05
            writer.writerow(["" if blank else round(price, 3), round(comp, 3), stock, round(target, 4)])


def run_container(script: str, input_dir: Path, output_dir: Path) -> None:
    env = {**os.environ, "INPUT_DIR": str(input_dir), "OUTPUT_DIR": str(output_dir)}
    subprocess.run([sys.executable, str(ROOT / script), ], check=True, env=env, capture_output=True)


def wf2_processing(work: Path, s3) -> None:
    print("== workflow 2: lambda launches SageMaker Processing job")
    env = {
        "IMAGE_URI": "sim/processing:latest", "SAGEMAKER_ROLE_ARN": ROLE, "OUTPUT_BUCKET": BUCKET,
        "OUTPUT_PREFIX": "models", "JOB_PREFIX": "mlw-02-sm-processing",
        "INSTANCE_TYPE": "ml.m5.large", "MAX_RUNTIME_SECONDS": "900",
    }
    os.environ.update(env)
    job = load("02-lambda-sagemaker-processing", "launcher").handler({"input_uri": f"s3://{BUCKET}/input/", "date": "2026-01-15"}, None)
    print("  job started:", job["processing_job_name"], job["statusCode"])

    sm = boto3.client("sagemaker", region_name=REGION)
    described = sm.describe_processing_job(ProcessingJobName=job["processing_job_name"])
    print("  moto status:", described["ProcessingJobStatus"], "| role:", described["RoleArn"] == ROLE)

    # Simulate the container: download the input, run train.py, upload the output.
    input_dir, output_dir = work / "p2_in", work / "p2_out"
    input_dir.mkdir(); (input_dir / "train.csv").write_bytes(s3.get_object(Bucket=BUCKET, Key="input/train.csv")["Body"].read())
    run_container("02-lambda-sagemaker-processing/app/processing/train.py", input_dir, output_dir)
    model = json.loads((output_dir / "model.json").read_text())
    metrics = json.loads((output_dir / "metrics.json").read_text())
    print("  trained weights:", {k: round(v, 3) for k, v in model["weights"].items()}, "rmse:", round(metrics["rmse"], 4))
    assert abs(model["weights"]["price"] + 0.8) < 0.01, "training did not recover the known weights"


def wf3_pipeline(work: Path, s3) -> None:
    print("== workflow 3: lambda launches SageMaker Pipeline")
    sm = boto3.client("sagemaker", region_name=REGION)
    definition = (ROOT / "03-lambda-sagemaker-pipeline/pipeline/definition.json.tftpl").read_text()
    values = {
        "bucket": BUCKET, "image_uri": "sim/processing:latest", "role_arn": ROLE, "instance_type": "ml.m5.large",
        "validator_arn": "arn:aws:lambda:us-east-2:123456789012:function:validator",
        "default_input_uri": f"s3://{BUCKET}/input/", "default_max_rmse": "1.0",
    }
    rendered = string.Template(definition).substitute(values)
    sm.create_pipeline(PipelineName="mlw-03-training-pipeline", PipelineDefinition=rendered, RoleArn=ROLE)
    print("  pipeline created in moto with", len(json.loads(rendered)["Steps"]), "steps")

    os.environ.update({"PIPELINE_NAME": "mlw-03-training-pipeline", "DEFAULT_INPUT_URI": f"s3://{BUCKET}/input/", "DEFAULT_MAX_RMSE": "1.0"})
    for max_rmse, label in [("1.0", "passes"), ("0.001", "fails")]:
        exe = load("03-lambda-sagemaker-pipeline", "launcher").handler({"max_rmse": max_rmse, "date": "2026-01-15"}, None)
        print(f"  execution started (max_rmse={max_rmse}):", exe["pipeline_execution_arn"].split("/")[-1][:12])

        # Simulate the three steps with the real container code, scoped to one run id.
        run_id = exe["pipeline_execution_arn"].split("/")[-1]
        raw, clean, out = work / f"p3_raw_{label}", work / f"p3_clean_{label}", work / f"p3_out_{label}"
        raw.mkdir(parents=True, exist_ok=True)
        (raw / "train.csv").write_bytes(s3.get_object(Bucket=BUCKET, Key="input/train.csv")["Body"].read())
        run_container("03-lambda-sagemaker-pipeline/app/processing/preprocess.py", raw, clean)
        run_container("03-lambda-sagemaker-pipeline/app/processing/train.py", clean, out)
        for local, prefix in [(clean, "clean"), (out, "train")]:
            for file in local.iterdir():
                s3.put_object(Bucket=BUCKET, Key=f"runs/{run_id}/{prefix}/{file.name}", Body=file.read_bytes())

        validator_mod = load_validator()
        try:
            result = validator_mod.handler({"bucket": BUCKET, "run_id": run_id, "max_rmse": max_rmse}, None)
            print(f"  validate step {label}: rmse={result['rmse']}")
        except RuntimeError as error:
            print(f"  validate step {label}: FAILED as designed -> {error}")


def load_validator():
    import importlib.util
    spec = importlib.util.spec_from_file_location("validator_handler", ROOT / "03-lambda-sagemaker-pipeline/app/validator/handler.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    os.environ.update({"AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test", "AWS_DEFAULT_REGION": REGION})
    work = Path(tempfile.mkdtemp(prefix="mlw-sim-"))
    with mock_aws():
        s3 = boto3.client("s3", region_name=REGION)
        s3.create_bucket(Bucket=BUCKET, CreateBucketConfiguration={"LocationConstraint": REGION})
        train = work / "train.csv"
        dataset(train, dirty=True)
        s3.put_object(Bucket=BUCKET, Key="input/train.csv", Body=train.read_bytes())
        wf2_processing(work, s3)
        wf3_pipeline(work, s3)
    print("done")


if __name__ == "__main__":
    main()
