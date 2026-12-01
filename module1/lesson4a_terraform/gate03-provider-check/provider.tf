variable "aws_region" {
  type = string
}

variable "expected_account_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.expected_account_id))
    error_message = "Enter your authorized 12-digit training account ID."
  }
}

provider "aws" {
  region              = var.aws_region
  allowed_account_ids = [var.expected_account_id]
}

data "aws_caller_identity" "current" {}

output "verified_account_id" {
  value = data.aws_caller_identity.current.account_id
}
