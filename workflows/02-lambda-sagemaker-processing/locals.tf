locals {
  name_prefix = "mlw-02-sm-processing"

  common_tags = {
    Project     = "ml-workflows"
    Workflow    = "02-lambda-sagemaker-processing"
    Owner       = "portfolio"
    CostCenter  = "demo"
    Application = "MLWorkflows"
    Environment = "Demo"
  }
}
