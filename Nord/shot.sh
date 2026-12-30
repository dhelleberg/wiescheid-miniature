#!/bin/zsh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 9 ../Wiescheid-Nord.blend --python-exit-code 1 -P "${0:A:h}/photograph.py" -- "$@"
