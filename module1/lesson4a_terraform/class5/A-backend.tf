# NOTE: the account number in the bucket name is replaced with XXXXXXXXXXXX in this repo copy.
# REPLACE the existing class5/A-backend.tf ONLY AFTER the S3 bootstrap succeeds.
# The bucket name must exactly match bootstrap_state's "bucket_name" output.
# Backend blocks cannot use resource references or var.student_id.
terraform {
  backend "s3" {
    bucket       = "seir-tfstate-XXXXXXXXXXXX-twolliston01"
    key          = "class5/terraform.tfstate"
    region       = "eu-west-1"
    encrypt      = true
    use_lockfile = true # Terraform CLI >= 1.10; enables S3-native state locking.
  }
}
