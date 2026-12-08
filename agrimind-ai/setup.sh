#!/usr/bin/env bash
set -e; cd "$(dirname "$0")/backend"; python3 -m venv .venv; source .venv/bin/activate; pip install --upgrade pip; pip install -r requirements.txt; cp -n .env.example .env || true
cd ../frontend && npm install; echo "Setup complete. Run ./start.sh"
