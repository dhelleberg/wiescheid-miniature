#!/bin/zsh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 3 ../Wiescheid-Nord.blend --python-exit-code 1 -P testmove.py > tests/measure.log 2>&1 && ../.venv/bin/python audit.py
