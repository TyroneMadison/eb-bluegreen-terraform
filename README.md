# AWS Elastic Beanstalk Blue/Green Deployment with Terraform

A production-style Infrastructure as Code project that deploys a Python Flask application to AWS Elastic Beanstalk using Terraform. Configuration is pulled from AWS Secrets Manager at runtime, access is locked down with least-privilege IAM, and releases are handled through a full blue/green workflow for zero-downtime deployments.

## Overview

This project provisions a complete, repeatable AWS environment entirely from code. A Flask web application runs on Elastic Beanstalk behind an Application Load Balancer, pulls its configuration from AWS Secrets Manager at runtime via boto3, and runs across two Availability Zones for high availability.

Two parallel environments, blue and green, make it possible to deploy a new version, validate it in isolation on its own URL, and then cut production traffic over to it with a single CNAME swap. If anything is wrong, traffic rolls back instantly by swapping again.

## Architecture

```mermaid
flowchart TB
    User([User]) --> DNS[Elastic Beanstalk CNAME]
    DNS --> ALB[Application Load Balancer]

    subgraph VPC[Custom VPC 10.0.0.0/16]
        subgraph AZ1[us-east-1a]
            Subnet1[Public Subnet 10.0.1.0/24]
        end
        subgraph AZ2[us-east-1b]
            Subnet2[Public Subnet 10.0.2.0/24]
        end
        ALB --> ASG
        subgraph ASG[Auto Scaling Group 1 to 2 instances]
            EC2[EC2 Instance running gunicorn and Flask]
        end
    end

    EC2 -->|boto3 GetSecretValue| SM[AWS Secrets Manager]
    EC2 -->|attached via Instance Profile| IAM[IAM Role least privilege]

    TF[Terraform] -.->|provisions| VPC
    TF -.->|remote state| S3[(S3 State Bucket)]
```

## Blue/Green Deployment Model

```mermaid
flowchart LR
    subgraph Before[Before Swap]
        direction TB
        Prod1[Production URL] --> Blue1[Blue Environment v1]
        Test1[Staging URL] --> Green1[Green Environment v2]
    end

    subgraph After[After Swap]
        direction TB
        Prod2[Production URL] --> Green2[Green Environment v2]
        Test2[Staging URL] --> Blue2[Blue Environment v1]
    end

    Before -->|swap-environment-cnames| After
```

## Tech Stack

| Category | Tools |
| --- | --- |
| Infrastructure as Code | Terraform |
| Cloud Platform | AWS |
| AWS Services | Elastic Beanstalk, EC2, VPC, IAM, Secrets Manager, S3, Application Load Balancer, Auto Scaling |
| Application | Python, Flask, gunicorn, boto3 |
| Runtime | Python 3.11 on Amazon Linux 2023 |

## Features

- Full environment provisioned from code with Terraform
- Remote Terraform state stored in S3 with versioning enabled
- Custom VPC spanning two Availability Zones for high availability
- Elastic Beanstalk web environment behind an Application Load Balancer
- Auto Scaling Group scaling from 1 to 2 instances
- Application configuration retrieved from AWS Secrets Manager at runtime, never hardcoded
- IAM role scoped with least privilege to a single secret rather than broad access
- Blue/green deployment with a zero-downtime CNAME swap and instant rollback

## Project Structure

```
eb-bluegreen-project/
├── app/
│   ├── application.py        # Flask app, pulls config from Secrets Manager
│   ├── requirements.txt      # flask, boto3, gunicorn
│   └── Procfile              # gunicorn start command
├── terraform/
│   ├── main.tf               # VPC, IAM, Secrets Manager, EB environments
│   ├── variables.tf          # input variables
│   ├── outputs.tf            # environment URLs and secret ARN
│   └── backend.tf            # S3 remote state configuration
├── .gitignore
└── README.md
```

## Prerequisites

- An AWS account with credentials configured through `aws configure`
- AWS CLI installed
- Terraform installed
- Python 3 installed, used to build the deployment package
- An S3 bucket for Terraform remote state

## Deployment

### 1. Create the S3 bucket for Terraform state

```bash
aws s3api create-bucket --bucket your-tfstate-bucket --region us-east-1
aws s3api put-bucket-versioning --bucket your-tfstate-bucket --versioning-configuration Status=Enabled
```

Update the bucket name in `terraform/backend.tf` to match.

### 2. Build the application deployment package

Elastic Beanstalk runs on Linux and requires a deployment package with a flat structure and forward-slash paths. Building the archive with Python produces a cross-platform compatible zip that deploys cleanly.

```bash
cd app
python -c "import shutil; shutil.make_archive('../app-v1', 'zip', '.')"
cd ..
```

### 3. Provision the infrastructure

```bash
cd terraform
terraform init
terraform plan
terraform apply
```

### 4. Access the application

After the apply completes, open the URL from the `eb_environment_url` output. The application returns a message confirming it is running and showing the value it loaded from Secrets Manager, proving the secret is being read at runtime.

## Performing a Blue/Green Swap

With both environments live, production traffic cuts over from blue to green with a single command:

```bash
aws elasticbeanstalk swap-environment-cnames \
  --source-environment-name eb-bluegreen-demo-blue \
  --destination-environment-name eb-bluegreen-demo-green \
  --region us-east-1
```

The two environment URLs exchange addresses. Production now serves the new version with zero downtime. Running the same command again rolls the change back instantly.

## Cleanup

Tear down all resources to avoid ongoing charges:

```bash
cd terraform
terraform destroy
```

## Key Concepts Demonstrated

- Infrastructure as Code and repeatable, version-controlled environments
- Secrets management and runtime configuration retrieval over hardcoded values
- Least-privilege IAM design scoped to specific resources
- High-availability architecture across multiple Availability Zones
- Zero-downtime deployment strategy with blue/green and CNAME swapping
- Remote state management for safe, shareable Terraform workflows
