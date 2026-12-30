set -e
BL=/Applications/Blender.app/Contents/MacOS/Blender
"$BL" -b --factory-startup -t 9 ../Wiescheid-Weihnachtshaus.blend --python-exit-code 1 -P combine.py > tests/combine.log 2>&1
"$BL" -b --factory-startup -t 9 tests/combined.blend --python-exit-code 1 -P shot.py -- 20 Beide-Orte 2400 1680 8 302 >tests/overview.log 2>&1
