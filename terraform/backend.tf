terraform {
  backend "s3" {
    bucket = "eb-project-tfstate"
    key    = "eb-project/terraform.tfstate"
    region = "us-east-1"
  }
}