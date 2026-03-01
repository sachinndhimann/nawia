variable "name" {
  type = string
}

variable "github_org" {
  type = string
}

variable "github_repo" {
  type = string
}

variable "dev_branch" {
  type    = string
  default = "main"
}

variable "prod_environment_name" {
  type    = string
  default = "prod"
}
