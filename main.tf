terraform {
  required_providers {
    aws = {
      source = "hashicorp/aws"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

data "aws_ip_ranges" "ec2_instance_connect" {
  services = ["EC2_INSTANCE_CONNECT"]
  regions  = [var.aws_region]
}

data "aws_ssm_parameter" "ubuntu_ami" {
  name = "/aws/service/canonical/ubuntu/server/26.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

#Backend EC2
resource "aws_security_group" "backend_sg" {
  name_prefix = "mechanic-tracker-"
  description = "API port open to the internet, SSH only via EC2 Instance Connect"

  ingress {
    from_port   = var.app_port
    to_port     = var.app_port
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = data.aws_ip_ranges.ec2_instance_connect.cidr_blocks
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "backend" {
  ami                    = data.aws_ssm_parameter.ubuntu_ami.value
  instance_type          = var.instance_type
  vpc_security_group_ids = [aws_security_group.backend_sg.id]

  user_data = templatefile("user_data.tpl", {
    repo_url        = var.repo_url
    git_sha         = var.git_sha
    app_port        = var.app_port
    allowed_origins = "http://${aws_s3_bucket_website_configuration.frontend.website_endpoint}"
  })
  # New commit = new user_data = new server running the new code
  user_data_replace_on_change = true

  tags = {
    Name = "mechanic-tracker-backend"
  }
}

resource "aws_eip" "backend_ip" {
  instance = aws_instance.backend.id
  domain   = "vpc"
}

#Frontend, S3 static website
resource "aws_s3_bucket" "frontend" {
  bucket_prefix = "mechanic-tracker-"
  force_destroy = true
}

resource "aws_s3_bucket_website_configuration" "frontend" {
  bucket = aws_s3_bucket.frontend.id
  index_document {
    suffix = "index.html"
  }
  error_document {
    key = "index.html"
  }
}

resource "aws_s3_bucket_public_access_block" "frontend" {
  bucket                  = aws_s3_bucket.frontend.id
  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

resource "aws_s3_bucket_policy" "frontend" {
  bucket     = aws_s3_bucket.frontend.id
  depends_on = [aws_s3_bucket_public_access_block.frontend]
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "PublicRead"
      Effect    = "Allow"
      Principal = "*"
      Action    = "s3:GetObject"
      Resource  = "${aws_s3_bucket.frontend.arn}/*"
    }]
  })
}

#Outputs
output "api_url" {
  value = "http://${aws_eip.backend_ip.public_ip}:${var.app_port}"
}

output "frontend_url" {
  value = "http://${aws_s3_bucket_website_configuration.frontend.website_endpoint}"
}

output "bucket_name" {
  value = aws_s3_bucket.frontend.id
}