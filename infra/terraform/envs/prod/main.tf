terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.50"
    }
  }

  backend "s3" {}
}

provider "aws" {
  region = var.aws_region
}

data "aws_availability_zones" "available" {
  state = "available"
}

locals {
  name = "${var.project_name}-prod"
}

module "iam" {
  source = "../../modules/iam"

  name        = local.name
  github_org  = var.github_org
  github_repo = var.github_repo
}

module "vpc" {
  source = "../../modules/vpc"

  name                 = local.name
  vpc_cidr             = var.vpc_cidr
  public_subnet_cidrs  = var.public_subnet_cidrs
  private_subnet_cidrs = var.private_subnet_cidrs
  azs                  = slice(data.aws_availability_zones.available.names, 0, 2)
}

module "ecr" {
  source = "../../modules/ecr"

  name = "${local.name}-api"
}

module "alb" {
  source = "../../modules/alb"

  name              = local.name
  vpc_id            = module.vpc.vpc_id
  public_subnet_ids = module.vpc.public_subnet_ids
  target_port       = 8000
  certificate_arn   = var.alb_certificate_arn
}

module "cloudwatch" {
  source = "../../modules/cloudwatch"

  log_group_name = "/ecs/${local.name}/api"
  retention_days = 30
}

module "rds" {
  source = "../../modules/rds"

  name                = local.name
  vpc_id              = module.vpc.vpc_id
  private_subnet_ids  = module.vpc.private_subnet_ids
  allowed_cidr_blocks = [var.vpc_cidr]
  db_name             = var.db_name
  db_username         = var.db_username
  db_password         = var.db_password
  instance_class      = var.db_instance_class
  allocated_storage   = var.db_allocated_storage
}

resource "aws_secretsmanager_secret" "database_url" {
  name = "${local.name}/DATABASE_URL"
}

resource "aws_secretsmanager_secret_version" "database_url" {
  secret_id = aws_secretsmanager_secret.database_url.id
  secret_string = "postgresql+psycopg2://${var.db_username}:${var.db_password}@${module.rds.endpoint}:${module.rds.port}/${var.db_name}"
}

resource "aws_secretsmanager_secret" "admin_token" {
  name = "${local.name}/ADMIN_TOKEN"
}

resource "aws_secretsmanager_secret_version" "admin_token" {
  secret_id     = aws_secretsmanager_secret.admin_token.id
  secret_string = var.admin_token
}

resource "aws_secretsmanager_secret" "api_key_pepper" {
  name = "${local.name}/API_KEY_PEPPER"
}

resource "aws_secretsmanager_secret_version" "api_key_pepper" {
  secret_id     = aws_secretsmanager_secret.api_key_pepper.id
  secret_string = var.api_key_pepper
}

module "ecs" {
  source = "../../modules/ecs"

  name                    = local.name
  environment             = "prod"
  region                  = var.aws_region
  vpc_id                  = module.vpc.vpc_id
  subnet_ids              = module.vpc.public_subnet_ids
  assign_public_ip        = true
  alb_security_group_id   = module.alb.security_group_id
  target_group_arn        = module.alb.target_group_arn
  container_image         = "${module.ecr.repository_url}:${var.image_tag}"
  desired_count           = var.desired_count
  task_execution_role_arn = module.iam.ecs_task_execution_role_arn
  task_role_arn           = module.iam.ecs_task_role_arn
  log_group_name          = module.cloudwatch.log_group_name
  secrets_map = {
    DATABASE_URL   = aws_secretsmanager_secret.database_url.arn
    ADMIN_TOKEN    = aws_secretsmanager_secret.admin_token.arn
    API_KEY_PEPPER = aws_secretsmanager_secret.api_key_pepper.arn
  }
}

module "waf" {
  source = "../../modules/waf"

  name       = local.name
  alb_arn    = module.alb.alb_arn
  rate_limit = var.waf_rate_limit
}

module "dashboard" {
  source = "../../modules/s3_cloudfront_dashboard"

  name                = local.name
  bucket_name         = var.dashboard_bucket_name
  dashboard_path      = "${path.root}/../../../../public_dashboard"
  domain_name         = var.dashboard_domain_name
  acm_certificate_arn = var.dashboard_acm_certificate_arn
}

module "apigateway" {
  source = "../../modules/apigateway"

  enabled      = var.enable_apigateway
  name         = local.name
  alb_dns_name = module.alb.alb_dns_name
}
