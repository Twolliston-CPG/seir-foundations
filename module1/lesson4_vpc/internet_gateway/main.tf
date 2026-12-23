terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

resource "aws_internet_gateway" "main" {
  vpc_id = var.vpc_id

  tags = {
    Name = "${var.project}-igw"
  }
}

output "igw_id" {
  description = "ID of the internet gateway"
  value       = aws_internet_gateway.main.id
}
