# Local simulation of the three ML workflows

Runs the workflows on your machine, without deploying to AWS.

```bash
docker compose up -d                 # LocalStack 3.8 (free) for S3
# workflow 1: image + AWS Lambda Runtime Interface Emulator + S3 (see steps below)
python3 sim_sagemaker.py             # workflows 2 and 3 on moto (SageMaker stand-in)
```

## What runs

| Workflow | How it runs here | Result |
|---|---|---|
| 1. Lambda + ECR image | Image built from `workflows/01-lambda-ecr/app`, run in the AWS Lambda Runtime Interface Emulator (built into the AWS base image), reads and writes S3 in LocalStack | Predictions written to `predictions/<date>/predictions.json`; score checked by hand |
| 2. Lambda launches Processing job | Real launcher handler, moto stores the job, real `train.py` runs on the input | Job Completed; weights recovered (price −0.8, competitor 0.6, stock 0.02) |
| 3. Lambda launches Pipeline | Real launcher, rendered pipeline JSON registered in moto, real `preprocess.py`, `train.py` and validator run | Gate passes at threshold 1.0 and fails at 0.001 |

## Limitations (what this cannot prove)

- **ECR is not free in LocalStack.** The free image returns HTTP 501 for `CreateRepository`, so the
  Terraform ECR module cannot be applied against LocalStack. Image push and pull are not simulated.
  Terraform is checked with `terraform plan` against real AWS instead.
- **The newest LocalStack image needs an auth token**, even for free features. This simulation pins
  `localstack/localstack:3.8`, the last tag I could run without one.
- **SageMaker runs in moto, not in LocalStack.** LocalStack's SageMaker support is a paid feature.
  moto stores the job and pipeline and does not run containers or check the pipeline schema.
- **The containers run locally.** The Processing and Pipeline steps are not run by SageMaker. The
  same scripts run on the same inputs.
- **IAM is not enforced here.** Least-privilege policies are not tested by this simulation.
- **Lambda zip launchers (workflows 2 and 3) are not deployed to LocalStack.** Their handlers are
  imported and called directly.
