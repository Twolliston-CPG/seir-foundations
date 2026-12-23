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
  description = "ID of the VPC"
  type        = string
}

variable "igw_id" {
  description = "ID of the internet gateway (used for the public route table default route)"
  type        = string
}

variable "nat_gateway_id" {
  description = "ID of the NAT gateway (used for private route table default routes)"
  type        = string
}

variable "public_subnet_ids" {
  description = "Map of AZ suffix to public subnet ID (e.g. { a = 'subnet-...', b = 'subnet-...', c = 'subnet-...' })"
  type        = map(string)
}

variable "private1_subnet_ids" {
  description = "Map of AZ suffix to private1 subnet ID"
  type        = map(string)
}

variable "private2_subnet_ids" {
  description = "Map of AZ suffix to private2 subnet ID"
  type        = map(string)
}
