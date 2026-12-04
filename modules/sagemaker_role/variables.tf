variable "name" {
  type = string
}

variable "bucket_arn" {
  description = "The one data bucket the jobs read and write."
  type        = string
}

variable "ecr_repository_arn" {
  description = "The one repository the jobs pull images from."
  type        = string
}

variable "extra_policy_json" {
  description = "Extra statements, for example lambda:InvokeFunction for a pipeline step. Null for none."
  type        = string
  default     = null
}
