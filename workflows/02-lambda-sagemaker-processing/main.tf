data "aws_caller_identity" "current" {}

data "aws_region" "current" {}

locals {
  account_id  = data.aws_caller_identity.current.account_id
  bucket_name = "${local.name_prefix}-${local.account_id}"
}

module "ecr" {
  source = "../../modules/ecr"

  name = "${local.name_prefix}-processing"
}

module "bucket" {
  source = "../../modules/s3_bucket"

  bucket_name   = local.bucket_name
  force_destroy = true # demo bucket
}

# The job's own role: pulls the image, reads input, writes the model.
module "job_role" {
  source = "../../modules/sagemaker_role"

  name               = "${local.name_prefix}-job"
  bucket_arn         = module.bucket.bucket_arn
  ecr_repository_arn = module.ecr.repository_arn
}

# The launcher's role: create and describe processing jobs, and pass only the job role to SageMaker.
module "launcher_role" {
  source = "../../modules/lambda_role"

  name = "${local.name_prefix}-launcher-role"
  policy_json = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "ManageProcessingJobs"
        Effect = "Allow"
        Action = ["sagemaker:CreateProcessingJob", "sagemaker:DescribeProcessingJob"]
        Resource = [
          "arn:aws:sagemaker:${data.aws_region.current.name}:${local.account_id}:processing-job/${local.name_prefix}-*",
        ]
      },
      {
        Sid      = "PassOnlyTheJobRole"
        Effect   = "Allow"
        Action   = ["iam:PassRole"]
        Resource = [module.job_role.role_arn]
        Condition = {
          StringEquals = { "iam:PassedToService" = "sagemaker.amazonaws.com" }
        }
      },
    ]
  })
}

module "launcher" {
  source = "../../modules/lambda_zip"

  name       = "${local.name_prefix}-launcher"
  role_arn   = module.launcher_role.role_arn
  source_dir = "${path.root}/app/launcher"

  timeout_seconds = 30
  environment_variables = {
    IMAGE_URI           = "${module.ecr.repository_url}:latest"
    SAGEMAKER_ROLE_ARN  = module.job_role.role_arn
    OUTPUT_BUCKET       = module.bucket.bucket
    OUTPUT_PREFIX       = var.output_prefix
    JOB_PREFIX          = local.name_prefix
    INSTANCE_TYPE       = var.instance_type
    MAX_RUNTIME_SECONDS = tostring(var.max_runtime_seconds)
  }
}

module "schedule" {
  source = "../../modules/scheduler"
  count  = var.schedule_expression == null ? 0 : 1

  name                = local.name_prefix
  lambda_arn          = module.launcher.function_arn
  schedule_expression = var.schedule_expression
  payload             = var.schedule_payload
}

module "alerts" {
  source = "../../modules/job_alerts"

  name        = local.name_prefix
  alert_email = var.alert_email
  event_pattern = jsonencode({
    source        = ["aws.sagemaker"]
    "detail-type" = ["SageMaker Processing Job State Change"]
    detail        = { ProcessingJobStatus = ["Failed"] }
  })
}
