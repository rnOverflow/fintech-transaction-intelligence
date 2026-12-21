#!/usr/bin/env bash
# Sets up a local virtual environment and installs dependencies.
# Works on macOS/Linux. Windows users: see the PowerShell-equivalent commands
# in the README "Installation" section instead of running this script.
set -euo pipefail

PYTHON_BIN="${PYTHON_BIN:-python3}"

echo "Creating virtual environment (.venv)..."
"$PYTHON_BIN" -m venv .venv

echo "Activating virtual environment..."
# shellcheck disable=SC1091
source .venv/bin/activate

echo "Upgrading pip..."
pip install --upgrade pip

echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt

if [ ! -f .env ]; then
  echo "Creating .env from .env.example..."
  cp .env.example .env
fi

mkdir -p data/raw data/processed outputs/figures logs

echo ""
echo "Setup complete. Next steps:"
echo "  1. source .venv/bin/activate"
echo "  2. docker compose up -d          # start PostgreSQL (optional — see README for SQLite-only mode)"
echo "  3. python scripts/generate_data.py"
echo "  4. python scripts/load_database.py"
echo "  5. python scripts/run_pipeline.py"
echo "  6. streamlit run dashboard/app.py"
