variable "name" {
  type = string
}

variable "policy_json" {
  description = "Least-privilege inline policy for the function's own resources. Null for none."
  type        = string
  default     = null
}
