variable "region" {
  type    = string
  default = "us-east-2"
}

variable "aws_profile" {
  type    = string
  default = "default"
}

variable "instance_type" {
  type    = string
  default = "ml.m5.large"
}

variable "default_input_uri" {
  description = "Default S3 prefix with the raw CSVs. Overridden per run by the launcher payload."
  type        = string
  default     = "s3://REPLACE-ME/input/"
}

variable "default_max_rmse" {
  description = "Default quality gate: a run fails when the validation RMSE is above this."
  type        = string
  default     = "1.0"
}

variable "schedule_expression" {
  type    = string
  default = null
}

variable "schedule_payload" {
  type    = string
  default = "{\"input_uri\":\"s3://REPLACE-ME/input/\",\"max_rmse\":\"1.0\"}"
}

variable "alert_email" {
  type    = string
  default = null
}
