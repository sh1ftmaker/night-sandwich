#!/bin/sh
# Turns game/level.py and the painted textures into data/.
cd "$(dirname "$0")" && PYTHONDONTWRITEBYTECODE=1 sh tools/py.sh tools/build.py
