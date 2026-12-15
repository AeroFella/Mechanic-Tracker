variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "instance_type" {
  type    = string
  default = "t2.micro"
}

variable "repo_url" {
  type    = string
  default = "https://github.com/AeroFella/Mechanic-Tracker.git"
}

# Set by GitHub Actions: the commit being deployed
variable "git_sha" {
  type    = string
  default = "main"
}

# Set by GitHub Actions: download link for the built frontend
variable "frontend_url" {
  type = string
}