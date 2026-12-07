#!/bin/sh
# Ricostruisce tutti i modelli dei monumenti (FBX + anteprime). Serve Blender 4.x nel PATH.
cd "$(dirname "$0")/../.." || exit 1
for f in Tools/modelli/[a-z]*.py; do
  echo "== $f"
  blender -b --python "$f" 2>&1 | grep -E "ESPORTATO|ANTEPRIMA|Error|Traceback"
done
