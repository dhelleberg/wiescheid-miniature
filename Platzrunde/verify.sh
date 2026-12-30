/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 7 "$1" --python-exit-code 1 -P verify.py >tests/qa.log 2>&1
tail -15 tests/qa.log
