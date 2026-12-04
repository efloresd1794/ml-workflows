variable "name" {
  type = string
}

variable "role_arn" {
  type = string
}

variable "source_dir" {
  description = "Folder zipped into the deployment package."
  type        = string
}

variable "handler" {
  type    = string
  default = "handler.handler"
}

variable "timeout_seconds" {
  type    = number
  default = 60
}

variable "memory_mb" {
  type    = number
  default = 256
}

variable "log_retention_days" {
  type    = number
  default = 30
}

variable "environment_variables" {
  description = "Non-sensitive settings only. Secrets are read at runtime."
  type        = map(string)
  default     = {}
}
