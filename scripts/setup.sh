#!/usr/bin/env bash
set -euo pipefail
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r scripts/requirements.txt
echo "Setup complete. Activate with: source .venv/bin/activate"
