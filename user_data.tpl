#!/bin/bash
# Deployed commit: ${git_sha}
apt-get update -y
apt-get install -y git python3.14-venv

git clone ${repo_url} /opt/app
cd /opt/app
git checkout ${git_sha}

cd backend
python3.14 -m venv venv
venv/bin/pip install -r requirements.txt

ALLOWED_ORIGINS="${allowed_origins}" nohup venv/bin/uvicorn main:app --host 0.0.0.0 --port ${app_port} > uvicorn.log 2>&1 &