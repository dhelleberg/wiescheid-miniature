/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 8 tests/open.blend --python-exit-code 1 -P install.py > tests/build.log 2>&1
tail -18 tests/build.log
