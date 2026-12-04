locals {
  name_prefix = "mlw-01-lambda-ecr"

  common_tags = {
    Project     = "ml-workflows"
    Workflow    = "01-lambda-ecr"
    Owner       = "portfolio"
    CostCenter  = "demo"
    Application = "MLWorkflows"
    Environment = "Demo"
  }
}
