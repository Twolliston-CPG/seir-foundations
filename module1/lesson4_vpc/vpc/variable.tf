variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "us-east-1"
}

variable "project" {
  description = "Project name prefix used in resource Name tags"
  type        = string
  default     = "balerica"
}

variable "network_prefix" {
  description = "First two octets of the VPC CIDR block (e.g. '10.20')"
  type        = string
  default     = "10.20"
}
