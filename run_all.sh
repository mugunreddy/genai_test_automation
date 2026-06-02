#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$ROOT_DIR"

# find python
PYTHON_CMD=""
if command -v python >/dev/null 2>&1; then
  PYTHON_CMD=python
elif command -v python3 >/dev/null 2>&1; then
  PYTHON_CMD=python3
else
  echo "Python not found on PATH. Install Python 3 and retry." >&2
  exit 1
fi

echo "Using Python: $($PYTHON_CMD --version)"

VENV_DIR="$ROOT_DIR/.venv"
VENV_PY="$VENV_DIR/bin/python"
if [ ! -f "$VENV_PY" ]; then
  # Windows virtualenv may have Scripts/python.exe
  if [ -f "$VENV_DIR/Scripts/python.exe" ]; then
    VENV_PY="$VENV_DIR/Scripts/python.exe"
  else
    echo "Creating virtualenv..."
    $PYTHON_CMD -m venv "$VENV_DIR"
    if [ -f "$VENV_DIR/bin/python" ]; then
      VENV_PY="$VENV_DIR/bin/python"
    else
      VENV_PY="$VENV_DIR/Scripts/python.exe"
    fi
  fi
fi

echo "Installing dependencies into virtualenv..."
$VENV_PY -m pip install --upgrade pip
if [ -f requirements-app.txt ]; then
  $VENV_PY -m pip install -r requirements-app.txt
fi
if [ -f requirements.txt ]; then
  $VENV_PY -m pip install -r requirements.txt || true
fi

# start the Flask app
echo "Starting Flask app..."
"$VENV_PY" app/app.py &
APP_PID=$!

echo "App PID: $APP_PID"

# wait for readiness
READY=false
TIMEOUT=30
START_TS=$(date +%s)
while [ $(( $(date +%s) - START_TS )) -lt $TIMEOUT ]; do
  if command -v curl >/dev/null 2>&1; then
    STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:5000/login || true)
    if [ "$STATUS" = "200" ]; then
      READY=true
      break
    fi
  else
    # fallback: use python to check
    if "$VENV_PY" - <<'PY' >/dev/null 2>&1 || true
import sys
import urllib.request
try:
    r = urllib.request.urlopen('http://127.0.0.1:5000/login', timeout=1)
    sys.exit(0)
except Exception:
    sys.exit(1)
PY
    then
      READY=true
      break
    fi
  fi
  sleep 0.5
done

if [ "$READY" != "true" ]; then
  echo "App did not start within $TIMEOUT seconds."
  kill "$APP_PID" || true
  exit 1
fi

echo "App started. Running Behave tests..."
$VENV_PY -m behave --format json.pretty --outfile report.json

echo "Generating agent prompt..."
$VENV_PY agent_stub.py > agent_prompt.txt

# stop app
echo "Stopping app (PID $APP_PID)..."
kill "$APP_PID" || true
sleep 1
if ps -p "$APP_PID" >/dev/null 2>&1; then
  kill -9 "$APP_PID" || true
fi

echo "Done. report.json and agent_prompt.txt created in $ROOT_DIR"
