#!/bin/bash
# Deployed commit: ${git_sha}
apt-get update -y
apt-get install -y git python3.14-venv nginx curl

# Backend: FastAPI, only reachable from inside the server
git clone ${repo_url} /opt/app
cd /opt/app
git checkout ${git_sha}
cd backend
python3.14 -m venv venv
venv/bin/pip install -r requirements.txt
nohup venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000 > uvicorn.log 2>&1 &

# Frontend: built by GitHub Actions, downloaded from the release
mkdir -p /var/www/mechanic-tracker
curl -fsSL ${frontend_url} | tar -xz -C /var/www/mechanic-tracker

# nginx: serve the frontend, pass /api/ requests to the backend
cat > /etc/nginx/sites-available/default <<'NGINX'
server {
    listen 80 default_server;
    root /var/www/mechanic-tracker;
    index index.html;

    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host $host;
    }

    location / {
        try_files $uri $uri/ /index.html;
    }
}
NGINX
systemctl restart nginx