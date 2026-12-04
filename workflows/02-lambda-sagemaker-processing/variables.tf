variable "region" {
  type    = string
  default = "us-east-2"
}

variable "aws_profile" {
  type    = string
  default = "default"
}

variable "instance_type" {
  description = "Processing instance type. Keep small for a demo."
  type        = string
  default     = "ml.m5.large"
}

variable "max_runtime_seconds" {
  type    = number
  default = 1800
}

variable "output_prefix" {
  type    = string
  default = "models"
}

variable "schedule_expression" {
  description = "Optional EventBridge schedule. Null disables it (invoke manually)."
  type        = string
  default     = null
}

variable "schedule_payload" {
  type    = string
  default = "{\"input_uri\":\"s3://REPLACE-ME/input/\",\"date\":\"2026-01-01\"}"
}

variable "alert_email" {
  description = "Optional email for failure alerts. Confirm the subscription AWS emails you."
  type        = string
  default     = null
}
