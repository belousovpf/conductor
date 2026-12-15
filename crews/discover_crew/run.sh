#!/usr/bin/env bash
# Run the discover crew from anywhere: run.sh <brief.json | JSON string>
# Uses uv's Python 3.13 from ~/.uv/python (CrewAI needs Python 3.10-3.13).
set -euo pipefail
cd "$(dirname "$0")"
export UV_PYTHON_INSTALL_DIR="${UV_PYTHON_INSTALL_DIR:-$HOME/.uv/python}"
if command -v uv >/dev/null 2>&1; then UV=(uv); else UV=(python -m uv); fi
if [ ! -f .env ]; then
  echo "Missing .env: copy .env.example to .env and add ANTHROPIC_API_KEY and SERPER_API_KEY." >&2
  exit 2
fi
"${UV[@]}" run --python 3.13 kickoff "$@"
