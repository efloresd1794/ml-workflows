variable "name" {
  type = string
}

variable "lambda_arn" {
  type = string
}

variable "schedule_expression" {
  description = "EventBridge cron or rate expression, for example cron(0 6 * * ? *)."
  type        = string
}

variable "timezone" {
  type    = string
  default = "UTC"
}

variable "payload" {
  description = "JSON string sent to the Lambda on every run."
  type        = string
  default     = "{}"
}

variable "enabled" {
  type    = bool
  default = true
}
