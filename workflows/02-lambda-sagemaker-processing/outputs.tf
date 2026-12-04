output "ecr_repository_url" {
  value = module.ecr.repository_url
}

output "launcher_function_name" {
  value = module.launcher.function_name
}

output "bucket" {
  value = module.bucket.bucket
}

output "alerts_topic_arn" {
  value = module.alerts.topic_arn
}
