output "ecr_repository_url" {
  value = module.ecr.repository_url
}

output "lambda_function_name" {
  value = module.lambda.function_name
}

output "bucket" {
  value = module.bucket.bucket
}
