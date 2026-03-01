variable "aws_region" {
  type = string
}

variable "project_name" {
  type    = string
  default = "nawia"
}

variable "github_org" {
  type = string
}

variable "github_repo" {
  type = string
}

variable "vpc_cidr" {
  type    = string
  default = "10.30.0.0/16"
}

variable "public_subnet_cidrs" {
  type    = list(string)
  default = ["10.30.1.0/24", "10.30.2.0/24"]
}

variable "private_subnet_cidrs" {
  type    = list(string)
  default = ["10.30.11.0/24", "10.30.12.0/24"]
}

variable "db_name" {
  type    = string
  default = "nawia"
}

variable "db_username" {
  type = string
}

variable "db_password" {
  type      = string
  sensitive = true
}

variable "db_instance_class" {
  type    = string
  default = "db.t4g.small"
}

variable "db_allocated_storage" {
  type    = number
  default = 30
}

variable "admin_token" {
  type      = string
  sensitive = true
}

variable "api_key_pepper" {
  type      = string
  sensitive = true
}

variable "image_tag" {
  type    = string
  default = "latest"
}

variable "desired_count" {
  type    = number
  default = 2
}

variable "alb_certificate_arn" {
  type    = string
  default = ""
}

variable "waf_rate_limit" {
  type    = number
  default = 2000
}

variable "dashboard_bucket_name" {
  type = string
}

variable "dashboard_domain_name" {
  type    = string
  default = ""
}

variable "dashboard_acm_certificate_arn" {
  type    = string
  default = ""
}

variable "enable_apigateway" {
  type    = bool
  default = false
}
