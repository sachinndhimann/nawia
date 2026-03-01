variable "name" {
  type = string
}

variable "bucket_name" {
  type = string
}

variable "dashboard_path" {
  type = string
}

variable "domain_name" {
  type    = string
  default = ""
}

variable "acm_certificate_arn" {
  type    = string
  default = ""
}
