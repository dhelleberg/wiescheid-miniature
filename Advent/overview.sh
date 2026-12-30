/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 9 ../Wiescheid-Weihnachtshaus.blend --python-exit-code 1 -P overview.py -P shot.py -- 20 tests/both 1200 840 5 300 >tests/both.log 2>&1
tail -10 tests/both.log
