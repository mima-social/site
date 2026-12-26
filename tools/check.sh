#!/bin/sh
# Local counterpart to the required checks in .github/workflows/checks.yml.
# Keep the successful output small. Never pipe away a failing exit status.
set -eu
cd "$(dirname "$0")/.."

echo "Python tests"
python3 -m unittest discover -s tests -q
echo "Node tests"
node --test --test-reporter=dot "tests/**/*.test.mjs"

echo "JavaScript syntax"
for file in launch.js app.js track.js learn/learn.js download/download.js netlify/functions/*.mjs netlify/lib/*.mjs; do
  node --check "$file"
done
echo "Edge types"
deno check netlify/edge-functions/*.ts
echo "Python syntax"
python3 -m py_compile learn-src/*.py tools/*.py app-shots/*.py tests/*.py
echo "Home page JSON-LD"
python3 - <<'PY'
import json
import re
from pathlib import Path

for data in re.findall(r'<script type="application/ld\+json">(.*?)</script>', Path("index.html").read_text(), re.S):
    json.loads(data)
PY

# Local work can include intended edits. CI enforces a clean checkout.
echo "Rebuilding pages. Review any changes below."
python3 learn-src/build.py
git status --short
