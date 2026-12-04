variable "name" {
  description = "ECR repository name."
  type        = string
}

variable "keep_images" {
  description = "How many images the lifecycle policy keeps."
  type        = number
  default     = 5
}

variable "force_delete" {
  description = "Delete the repository even when it still holds images."
  type        = bool
  default     = true
}
