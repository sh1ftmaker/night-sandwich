#!/bin/sh
# Blender's own Python, for its numpy.
exec "$(ls -d /Applications/Blender.app/Contents/Resources/*/python/bin/python3.1? | tail -1)" "$@"
