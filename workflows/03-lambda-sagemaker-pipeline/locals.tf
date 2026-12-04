locals {
  name_prefix   = "mlw-03-pipeline"
  pipeline_name = "mlw-03-training-pipeline"

  common_tags = {
    Project     = "ml-workflows"
    Workflow    = "03-lambda-sagemaker-pipeline"
    Owner       = "portfolio"
    CostCenter  = "demo"
    Application = "MLWorkflows"
    Environment = "Demo"
  }
}
