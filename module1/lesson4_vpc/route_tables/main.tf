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

resource "aws_route_table" "public" {
  vpc_id = var.vpc_id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = var.igw_id
  }

  tags = {
    Name = "${var.project}-public-rt"
  }
}

resource "aws_route_table" "private1" {
  vpc_id = var.vpc_id

  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = var.nat_gateway_id
  }

  tags = {
    Name = "${var.project}-private1-rt"
  }
}

resource "aws_route_table" "private2" {
  vpc_id = var.vpc_id

  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = var.nat_gateway_id
  }

  tags = {
    Name = "${var.project}-private2-rt"
  }
}

resource "aws_route_table_association" "public" {
  for_each = var.public_subnet_ids

  subnet_id      = each.value
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "private1" {
  for_each = var.private1_subnet_ids

  subnet_id      = each.value
  route_table_id = aws_route_table.private1.id
}

resource "aws_route_table_association" "private2" {
  for_each = var.private2_subnet_ids

  subnet_id      = each.value
  route_table_id = aws_route_table.private2.id
}

output "public_route_table_id" {
  description = "ID of the public route table"
  value       = aws_route_table.public.id
}

output "private1_route_table_id" {
  description = "ID of the private1 route table"
  value       = aws_route_table.private1.id
}

output "private2_route_table_id" {
  description = "ID of the private2 route table"
  value       = aws_route_table.private2.id
}
