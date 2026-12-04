variable "bucket_name" {
  description = "Globally unique bucket name."
  type        = string
}

variable "force_destroy" {
  description = "Empty the bucket on destroy. Keep false outside demos."
  type        = bool
  default     = false
}
