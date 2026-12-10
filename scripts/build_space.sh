#!/usr/bin/env bash
# Assemble the Hugging Face Space folder from this repository (app + the library, without CLI/tests/notebooks).
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-space_build}"
rm -rf "$OUT"
mkdir -p "$OUT/src/reefer_predict/readers"
cp app.py "$OUT/app.py"
cp web_ui.py web_gallery.py web_home.py "$OUT/"
cp space/README.md "$OUT/README.md"
cp space/requirements.txt "$OUT/requirements.txt"
for f in __init__ alarms features i18n models pipeline plots schema simulate; do
  cp "src/reefer_predict/$f.py" "$OUT/src/reefer_predict/"
done
cp src/reefer_predict/readers/*.py "$OUT/src/reefer_predict/readers/"
echo "Space folder ready in $OUT"
echo "Upload with:  hf upload eduardoceballos/REEFER $OUT . --repo-type space"
