#!/bin/zsh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 7 ../Wiescheid-Nord.blend --python-exit-code 1 -P roof_trim.py -- --save-test
