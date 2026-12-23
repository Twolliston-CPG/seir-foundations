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

locals {
  tiers = {
    public   = { base = 0,  map_public_ip = true  }
    private1 = { base = 10, map_public_ip = false }
    private2 = { base = 20, map_public_ip = false }
  }

  # Flatten tiers × AZs into a single list of subnet definitions.
  # CIDR: <prefix>.<tier_base + az_index + 1>.0/24
  # e.g. public-a → 10.20.1.0/24, private1-b → 10.20.12.0/24
  subnets = flatten([
    for tier_name, tier in local.tiers : [
      for idx, az in var.availability_zones : {
        key           = "${tier_name}-${az}"
        tier          = tier_name
        az            = "${var.aws_region}${az}"
        cidr          = "${var.network_prefix}.${tier.base + idx + 1}.0/24"
        map_public_ip = tier.map_public_ip
        name          = "${var.project}-${tier_name}-${az}"
      }
    ]
  ])
}

resource "aws_subnet" "all" {
  for_each = { for s in local.subnets : s.key => s }

  vpc_id                  = var.vpc_id
  cidr_block              = each.value.cidr
  availability_zone       = each.value.az
  map_public_ip_on_launch = each.value.map_public_ip

  tags = {
    Name = each.value.name
    Tier = each.value.tier
  }
}

output "public_subnet_ids" {
  description = "Map of AZ suffix to public subnet ID"
  value = {
    for key, subnet in aws_subnet.all :
    split("-", key)[1] => subnet.id
    if startswith(key, "public-")
  }
}

output "private1_subnet_ids" {
  description = "Map of AZ suffix to private1 subnet ID"
  value = {
    for key, subnet in aws_subnet.all :
    split("-", key)[1] => subnet.id
    if startswith(key, "private1-")
  }
}

output "private2_subnet_ids" {
  description = "Map of AZ suffix to private2 subnet ID"
  value = {
    for key, subnet in aws_subnet.all :
    split("-", key)[1] => subnet.id
    if startswith(key, "private2-")
  }
}
