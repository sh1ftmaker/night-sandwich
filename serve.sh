#!/bin/sh
# The game on http://localhost:8850/ (or the port given)
exec python3 -m http.server "${1:-8850}" --bind 127.0.0.1 --directory "$(dirname "$0")"
