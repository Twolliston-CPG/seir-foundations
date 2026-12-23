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

variable "public_subnet_id" {
  description = "ID of the public subnet in which to place the NAT gateway"
  type        = string
}
