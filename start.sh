#!/bin/sh
set -eu
cd "$(dirname "$0")"
if ! test -x .venv/bin/streamlit; then
  export UV_CACHE_DIR="$PWD/.scratch/uv"
  uv venv --python 3.12 .venv
  uv pip install --python .venv/bin/python -r requirements.txt
fi
exec .venv/bin/python -m streamlit run app.py
