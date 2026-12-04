variable "name" {
  type = string
}

variable "role_arn" {
  type = string
}

variable "image_uri" {
  description = "ECR image URI the function runs (repo URL plus :tag or @digest)."
  type        = string
}

variable "timeout_seconds" {
  type    = number
  default = 300
}

variable "memory_mb" {
  type    = number
  default = 512
}

variable "log_retention_days" {
  type    = number
  default = 30
}

variable "environment_variables" {
  type    = map(string)
  default = {}
}
