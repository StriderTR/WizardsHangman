#!/bin/sh
# Rebuilds WizardsHangman8.bin from the sources. Needs Python 3 with numpy and Pillow.
# Run from this folder:  sh build_all.sh
set -e
mkdir -p build
python3 tools/spr.py
LIM=177 SEED=5 python3 tools/art.py
python3 tools/build.py
echo "Done: build/WizardsHangman8.bin"
