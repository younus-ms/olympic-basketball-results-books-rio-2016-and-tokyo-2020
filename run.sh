#!/usr/bin/env bash
# Serve the app locally. Everything runs in the browser; there is no backend.
set -euo pipefail
cd "$(dirname "$0")"
PORT="${PORT:-8000}"
echo "Serving olympic-basketball-results-books-rio-2016-and-tokyo-2020 on http://localhost:$PORT/"
echo "Open http://localhost:$PORT/app/index.template.html in your browser."
python3 -m http.server "$PORT"
