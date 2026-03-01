output "alb_dns_name" {
  value = module.alb.alb_dns_name
}

output "api_base_url" {
  value = "http://${module.alb.alb_dns_name}"
}

output "cloudfront_dashboard_url" {
  value = "https://${module.dashboard.cloudfront_domain_name}"
}

output "rds_endpoint" {
  value = module.rds.endpoint
}

output "ecs_cluster_name" {
  value = module.ecs.cluster_name
}

output "ecs_service_name" {
  value = module.ecs.service_name
}

output "ecr_repository_url" {
  value = module.ecr.repository_url
}

output "github_dev_role_arn" {
  value = module.iam.github_dev_role_arn
}

output "github_prod_role_arn" {
  value = module.iam.github_prod_role_arn
}

output "api_gateway_endpoint" {
  value = module.apigateway.api_endpoint
}
