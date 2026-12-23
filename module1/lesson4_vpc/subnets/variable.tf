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
  description = "ID of the VPC in which to create subnets"
  type        = string
}

variable "network_prefix" {
  description = "First two octets of the CIDR range (e.g. '10.20')"
  type        = string
  default     = "10.20"
}

variable "availability_zones" {
  description = "List of AZ suffixes to deploy into (e.g. ['a', 'b', 'c'])"
  type        = list(string)
  default     = ["a", "b", "c"]
}
