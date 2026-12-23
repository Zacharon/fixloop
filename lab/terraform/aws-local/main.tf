# Applies the cloud-baseline S3 module to an AWS emulator (moto) on this laptop.
# This proves the module applies cleanly. It does NOT prove how real AWS behaves: moto does not enforce policies.
terraform {
  required_version = ">= 1.11.0, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 6.0.0, < 7.0.0"
    }
  }
}

provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test" # placeholder: every endpoint below is on this laptop
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  s3_use_path_style           = true
  endpoints {
    s3        = "http://127.0.0.1:5566"
    s3control = "http://127.0.0.1:5566"
    iam       = "http://127.0.0.1:5566"
    sts       = "http://127.0.0.1:5566"
  }
}

module "bucket" {
  source = "github.com/Zacharon/cloud-baseline//modules/secure-bucket?ref=ffd7934061148c923f41109df6787ca127955975"

  bucket_name           = "cloudlab-demo"
  account_id            = "123456789012"
  reader_principal_arns = ["arn:aws:iam::123456789012:role/cloudlab-reader"]
  tags                  = { Project = "cloud-lab", Owner = "lab", Environment = "local", DataClassification = "synthetic" }
}
