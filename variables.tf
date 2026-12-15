variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "instance_type" {
  type    = string
  default = "t2.micro"
}

variable "app_port" {
  type    = number
  default = 8000
}

variable "repo_url" {
  type    = string
  default = "https://github.com/AeroFella/Mechanic-Tracker.git"
}

#Set by GitHub actions to the commit being deployed
variable "git_sha" {
  type    = string
  default = "main"
}