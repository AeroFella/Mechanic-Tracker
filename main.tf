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

resource "aws_security_group" "app_sg" {
  name_prefix = "mechanic-tracker-"
  description = "HTTP open to the internet, SSH only via EC2 Instance Connect"

  ingress {
    from_port   = 80
    to_port     = 80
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

resource "aws_instance" "app" {
  ami                    = data.aws_ssm_parameter.ubuntu_ami.value
  instance_type          = var.instance_type
  vpc_security_group_ids = [aws_security_group.app_sg.id]

  user_data = templatefile("user_data.tpl", {
    repo_url     = var.repo_url
    git_sha      = var.git_sha
    frontend_url = var.frontend_url
  })
  # New commit = new user_data = new server running the new code
  user_data_replace_on_change = true

  tags = {
    Name = "mechanic-tracker"
  }
}

resource "aws_eip" "app_ip" {
  instance = aws_instance.app.id
  domain   = "vpc"
}

output "app_url" {
  value = "http://${aws_eip.app_ip.public_ip}"
}