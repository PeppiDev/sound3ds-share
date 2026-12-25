#!/usr/bin/env bash
# Sound3DS Share en macOS, desde el código:  bash pc/run_mac.sh
# La primera vez prepara un entorno propio en pc/.venv (no toca el Python del sistema).
set -e
cd "$(dirname "${BASH_SOURCE[0]}")"
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
  echo "Python 3.9 or newer is needed. Run  xcode-select --install  or get it from https://www.python.org/downloads/"
  exit 1
fi
if [ ! -f .venv/ready ] || [ requirements.txt -nt .venv/ready ]; then
  echo "Setting up Sound3DS Share (only the first time)..."
  rm -rf .venv
  python3 -m venv .venv
  .venv/bin/python -m pip install -q --upgrade pip
  .venv/bin/python -m pip install -q --only-binary=:all: -r requirements.txt
  touch .venv/ready
fi
exec .venv/bin/python sound3ds_share.py "$@"
