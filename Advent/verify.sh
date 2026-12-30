/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 7 tests/proof.blend --python-exit-code 1 -P verify.py >tests/qa.log 2>&1
tail -18 tests/qa.log
