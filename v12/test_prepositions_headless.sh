#!/bin/sh
set -eu
python test_declensions.py
python test_prepositions.py --headless
if command -v xvfb-run >/dev/null 2>&1; then
  xvfb-run -a python test_prepositions.py
fi
