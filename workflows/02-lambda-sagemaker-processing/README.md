# 02 — Lambda launches a SageMaker Processing job

The Lambda does not train. It starts one Processing job that runs a training container from ECR,
then returns the job ARN. Failed jobs fire an SNS alert.

```
Scheduler/invoke ─▶ Lambda launcher ─▶ SageMaker Processing job (ECR image)
                                          │  reads s3://…/input
                                          ▼  writes s3://…/models/<date>/
                    EventBridge (Failed) ─▶ SNS alerts
```

## Payload

```json
{ "input_uri": "s3://<bucket>/input/", "date": "2026-01-15" }
```

## Layout

- `app/launcher/handler.py`: builds the `CreateProcessingJob` request and starts it.
- `app/processing/train.py`: least-squares training. The `target` column is the label.
- `app/processing/Dockerfile`: the training image.
- `scripts/`: create the repo, push the image.

## Security

- The launcher can create and describe jobs only under its name prefix.
- `iam:PassRole` allows only the job role, and only to `sagemaker.amazonaws.com`.
- The job role reads one bucket and pulls from one repository.

## Test

```bash
python3 -m pytest -q
```
