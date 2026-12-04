# Generated for LocalStack. The real workflow keeps its AWS endpoints.
provider "aws" {
  region                      = var.region
  access_key                  = "test"
  secret_key                  = "test"
  s3_use_path_style           = true
  skip_credentials_validation = true
  skip_requesting_account_id  = true
  skip_metadata_api_check     = true

  endpoints {
    s3        = "http://localhost:4566"
    lambda    = "http://localhost:4566"
    ecr       = "http://localhost:4566"
    iam       = "http://localhost:4566"
    logs      = "http://localhost:4566"
    sts       = "http://localhost:4566"
    scheduler = "http://localhost:4566"
    sns       = "http://localhost:4566"
    events    = "http://localhost:4566"
  }

  default_tags {
    tags = local.common_tags
  }
}
