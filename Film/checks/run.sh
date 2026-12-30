#!/bin/zsh
set -eu
name="$1"; shift
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec -t 7 "$@" --python-exit-code 1 -P "Film/$name.py" > "Film/$name.log" 2>&1 || { tail -20 "Film/$name.log";exit 1; }
tail -10 "Film/$name.log"
