#!/usr/bin/env bash
# Prépare l'environnement virtuel (Linux, macOS, Git Bash).

cd "$(dirname "${BASH_SOURCE[0]}")/.."

PYTHON_BIN=""
for candidate in python3 python; do
  if "$candidate" -c "import sys" >/dev/null 2>&1; then
    PYTHON_BIN="$candidate"
    break
  fi
done

if [ -z "$PYTHON_BIN" ]; then
  echo "Python 3.12 est introuvable. Installe-le puis relance." >&2
  exit 1
fi

if [ ! -d ".venv" ]; then
  "$PYTHON_BIN" -m venv .venv
fi

if [ -f ".venv/bin/activate" ]; then
  source .venv/bin/activate
else
  source .venv/Scripts/activate
fi

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
