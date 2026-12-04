variable "name" {
  type = string
}

variable "description" {
  type    = string
  default = "Alerts when a SageMaker job fails."
}

variable "event_pattern" {
  description = "EventBridge event pattern (JSON string) that selects the failures to alert on."
  type        = string
}

variable "alert_email" {
  description = "Optional email subscriber. Confirm the subscription from the email AWS sends."
  type        = string
  default     = null
}
