data "aws_caller_identity" "current" {}

data "aws_region" "current" {}

locals {
  account_id   = data.aws_caller_identity.current.account_id
  region       = data.aws_region.current.name
  bucket_name  = "${local.name_prefix}-${local.account_id}"
  pipeline_arn = "arn:aws:sagemaker:${local.region}:${local.account_id}:pipeline/${local.pipeline_name}"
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

# Validation runs as a pipeline Lambda step, so the pipeline role may invoke it.
module "pipeline_role" {
  source = "../../modules/sagemaker_role"

  name               = "${local.name_prefix}-pipeline-role"
  bucket_arn         = module.bucket.bucket_arn
  ecr_repository_arn = module.ecr.repository_arn
  extra_policy_json = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid      = "InvokeValidator"
      Effect   = "Allow"
      Action   = ["lambda:InvokeFunction"]
      Resource = [module.validator.function_arn]
    }]
  })
}

resource "aws_sagemaker_pipeline" "this" {
  pipeline_name         = local.pipeline_name
  pipeline_display_name = local.pipeline_name
  role_arn              = module.pipeline_role.role_arn

  pipeline_definition = templatefile("${path.module}/pipeline/definition.json.tftpl", {
    bucket            = module.bucket.bucket
    image_uri         = "${module.ecr.repository_url}:latest"
    role_arn          = module.pipeline_role.role_arn
    instance_type     = var.instance_type
    validator_arn     = module.validator.function_arn
    default_input_uri = var.default_input_uri
    default_max_rmse  = var.default_max_rmse
  })
}

module "validator" {
  source = "../../modules/lambda_zip"

  name       = "${local.name_prefix}-validator"
  role_arn   = module.validator_role.role_arn
  source_dir = "${path.root}/app/validator"

  timeout_seconds = 60
  environment_variables = {
    BUCKET = module.bucket.bucket
  }
}

module "validator_role" {
  source = "../../modules/lambda_role"

  name = "${local.name_prefix}-validator-role"
  policy_json = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid      = "ReadRunMetrics"
      Effect   = "Allow"
      Action   = ["s3:GetObject"]
      Resource = ["${module.bucket.bucket_arn}/runs/*"]
    }]
  })
}

module "launcher_role" {
  source = "../../modules/lambda_role"

  name = "${local.name_prefix}-launcher-role"
  policy_json = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid      = "StartThisPipeline"
      Effect   = "Allow"
      Action   = ["sagemaker:StartPipelineExecution"]
      Resource = [local.pipeline_arn]
    }]
  })
}

module "launcher" {
  source = "../../modules/lambda_zip"

  name       = "${local.name_prefix}-launcher"
  role_arn   = module.launcher_role.role_arn
  source_dir = "${path.root}/app/launcher"

  timeout_seconds = 30
  environment_variables = {
    PIPELINE_NAME     = local.pipeline_name
    DEFAULT_INPUT_URI = var.default_input_uri
    DEFAULT_MAX_RMSE  = var.default_max_rmse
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
  description = "Alerts when the training pipeline execution fails."
  alert_email = var.alert_email
  event_pattern = jsonencode({
    source        = ["aws.sagemaker"]
    "detail-type" = ["SageMaker Model Building Pipeline Execution Status Change"]
    detail        = { currentPipelineExecutionStatus = ["Failed"] }
  })
}
