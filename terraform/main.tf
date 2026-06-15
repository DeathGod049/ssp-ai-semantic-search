terraform {
  required_providers { aws = { source = "hashicorp/aws", version = "~> 5.0" } }
  backend "s3" {}
}

provider "aws" { region = var.aws_region }

data "aws_caller_identity" "current" {}

# IAM Policy for SSM Access
resource "aws_iam_policy" "ssm_policy" {
  name        = "ssp-ai-semantic-search-policy-${var.environment}"
  description = "Allows reading SSM params"

  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Action   = "ssm:GetParameter",
        Effect   = "Allow",
        Resource = "arn:aws:ssm:${var.aws_region}:${data.aws_caller_identity.current.account_id}:parameter/${var.opensearch_host_param_name}"
      }
    ]
  })
}

module "ecr" {
  source          = "git::https://github.com/DeathGod049/terraform-infra-child.git//modules/ecr?ref=v0.1.0"
  repository_name = "ssp-ai-semantic-search"
  environment     = var.environment
}

module "lambda_service" {
  source              = "git::https://github.com/DeathGod049/terraform-infra-child.git//modules/lambda-service?ref=v0.1.0"
  function_name       = "ssp-ai-semantic-search"
  environment         = var.environment
  container_image     = var.container_image

  execution_policy_arns = [aws_iam_policy.ssm_policy.arn]

  environment_variables = {
    OPENSEARCH_HOST_PARAM_NAME = var.opensearch_host_param_name
    AWS_REGION                 = var.aws_region
  }
}
