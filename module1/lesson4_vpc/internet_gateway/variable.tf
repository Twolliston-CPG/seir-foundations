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

variable "vpc_id" {
  description = "ID of the VPC to attach the internet gateway to"
  type        = string
}
