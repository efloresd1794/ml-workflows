# ML workflows on AWS with Terraform

Three ways to productize an ML model on AWS, each a standalone Terraform project with
its own tests, plus a local simulation that runs them without deploying.

| # | Workflow | Compute | Trigger | Use it when |
|---|---|---|---|---|
| 1 | [Lambda from ECR](workflows/01-lambda-ecr) | Lambda container image | schedule or invoke | scoring fits in 15 minutes, small model |
| 2 | [Lambda launches SageMaker Processing](workflows/02-lambda-sagemaker-processing) | Lambda starts a Processing job, image from ECR | schedule or invoke | training is longer or needs bigger instances |
| 3 | [Lambda launches SageMaker Pipeline](workflows/03-lambda-sagemaker-pipeline) | Lambda starts a multi-step Pipeline | schedule or invoke | several steps and a quality gate before a model is accepted |

Shared modules are in [modules/](modules/): ECR, S3 bucket, Lambda (zip and image), Lambda role,
SageMaker execution role, EventBridge Scheduler, and failure alerts through SNS.

Local simulation: [simulation/](simulation/), see its README.

## Design points

- **Least privilege.** Each role grants only its own resources: one repository, one bucket,
  one pipeline ARN. `iam:PassRole` is limited to the job role and to `sagemaker.amazonaws.com`.
- **Immutable run inputs.** Every run gets its own job name or execution id, and its own S3 prefix.
- **Quality gate (workflow 3).** The validation Lambda step raises on a bad model, so the pipeline
  execution fails and the alert fires.
- **Operations.** Explicit log retention, S3 versioning and encryption, blocked public access,
  ECR scanning on push, and a lifecycle policy on each repository.
- **Tests without AWS.** Each workflow has pytest tests for its handlers, scoring and training
  code, and the rendered pipeline graph.

## Run one workflow against AWS

```bash
cd workflows/01-lambda-ecr
python3 -m pytest -q            # unit tests, no AWS calls
terraform init
terraform validate
./scripts/deploy.sh             # step 1: create the ECR repo only
./scripts/build_and_push.sh     # build the image, push it, update the Lambda
./scripts/deploy.sh             # step 2: apply the rest of the stack
```

Workflows 2 and 3 follow the same pattern with `build_and_push.sh` pushing the shared
processing image. Their `deploy.sh` also asks for confirmation before each apply.

Defaults: region `us-east-2`, AWS profile `default` (override with `-var aws_profile=...`), and
the `Environment = Demo` tag. Workflows use local Terraform state, which is fine for a demo. For a
team, add a remote S3 backend with `use_lockfile` in `versions.tf`.

## What has been checked

| Check | Result |
|---|---|
| `terraform fmt -recursive` | clean |
| `terraform validate` (all three) | pass |
| `terraform plan`, read-only, real account | 11, 17 and 24 resources to add; no changes or deletes |
| `pytest` (all three) | 9, 7 and 12 tests pass |
| Workflow 1 image run in the AWS Lambda Runtime Interface Emulator, S3 via LocalStack | predictions written; one score checked by hand |
| Workflows 2 and 3 in the local simulation, SageMaker via moto | job and pipeline accepted; training recovers known weights; quality gate passes and fails as designed |

Nothing has been applied to an AWS account. Applying creates billable resources. Destroy after
testing with `terraform destroy`.

## Fixes made along the way

- **Workflow 2, blank cells.** The training script had no cleaning step, so one blank cell stopped
  the job. It now skips incomplete rows (found by the simulation, covered by a test).
- **`deploy.sh` (workflows 1–3).** The first version applied the ECR target with `-auto-approve`
  before asking. It now asks first, then creates only the repo, then asks again before the full apply.
- **Workflow 3 test loading.** The launcher and validator are both named `handler.py`, so tests
  load each by file path to avoid a clash.
- **Workflow 3 processing image.** The Dockerfile now copies both `preprocess.py` and `train.py`.

## Limitations

These are documented in each folder's README and in the simulation script.

- **ECR is a LocalStack paid feature.** The free image returns HTTP 501 for `CreateRepository`, so
  the image push and pull path cannot run locally. Terraform is validated with `plan` instead.
- **LocalStack auth.** The newest image needs an auth token. The simulation pins `localstack/localstack:3.8`.
- **SageMaker is moto in the simulation.** Jobs and pipelines are stored, not run. The pipeline
  definition is not checked against the SageMaker schema. Containers run locally.
- **IAM is not enforced locally.** Least-privilege policies are checked by plan, not by a run.
- **Workflows 2 and 3 launchers are not deployed to LocalStack.** Their handlers are called directly.
- **Sample data and model are demo values.** Replace `app/model.json` and the dataset with real ones.
