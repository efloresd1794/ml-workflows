data "aws_caller_identity" "current" {}

locals {
  bucket_name = "${local.name_prefix}-${data.aws_caller_identity.current.account_id}"
}

module "ecr" {
  source = "../../modules/ecr"

  name = local.name_prefix
}

module "bucket" {
  source = "../../modules/s3_bucket"

  bucket_name   = local.bucket_name
  force_destroy = true # demo bucket
}

module "role" {
  source = "../../modules/lambda_role"

  name = "${local.name_prefix}-role"
  policy_json = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "ReadInput"
        Effect   = "Allow"
        Action   = ["s3:GetObject"]
        Resource = ["${module.bucket.bucket_arn}/${var.input_prefix}/*"]
      },
      {
        Sid      = "WritePredictions"
        Effect   = "Allow"
        Action   = ["s3:PutObject"]
        Resource = ["${module.bucket.bucket_arn}/${var.output_prefix}/*"]
      },
    ]
  })
}

module "lambda" {
  source = "../../modules/lambda_image"

  name      = local.name_prefix
  role_arn  = module.role.role_arn
  image_uri = "${module.ecr.repository_url}:${var.image_tag}"

  memory_mb       = 512
  timeout_seconds = 120

  environment_variables = {
    OUTPUT_BUCKET = module.bucket.bucket
    OUTPUT_PREFIX = var.output_prefix
    MODEL_PATH    = "/var/task/model.json"
  }
}

module "schedule" {
  source = "../../modules/scheduler"
  count  = var.schedule_expression == null ? 0 : 1

  name                = local.name_prefix
  lambda_arn          = module.lambda.function_arn
  schedule_expression = var.schedule_expression
  payload             = var.schedule_payload
}
