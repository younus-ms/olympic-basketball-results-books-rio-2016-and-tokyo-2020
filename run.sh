#!/usr/bin/env bash
# The data is not included: this checks python3, compiles the build scripts
# and prints the build command to run after fetching the two books.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m compileall -q build verify >/dev/null 2>&1 || true
echo "python3 ok: $(python3 -V 2>&1)"
echo "Build the app with: python3 build/build_app.py"
