variable "region" {
  type    = string
  default = "us-east-2"
}

variable "aws_profile" {
  type    = string
  default = "default"
}

variable "image_tag" {
  description = "Image tag the Lambda runs. Use the git SHA in real pipelines."
  type        = string
  default     = "latest"
}

variable "input_prefix" {
  description = "S3 prefix the function reads input CSVs from."
  type        = string
  default     = "input"
}

variable "output_prefix" {
  description = "S3 prefix the function writes predictions to."
  type        = string
  default     = "predictions"
}

variable "schedule_expression" {
  description = "Optional EventBridge schedule. Null disables it (invoke manually)."
  type        = string
  default     = null
}

variable "schedule_payload" {
  type    = string
  default = "{\"input_key\":\"input/latest.csv\",\"date\":\"2026-01-01\"}"
}
