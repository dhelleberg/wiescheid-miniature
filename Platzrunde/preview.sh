set -e
BL=/Applications/Blender.app/Contents/MacOS/Blender
for f in "$@"; do
 "$BL" -b --factory-startup -t 8 tests/trial.blend --python-exit-code 1 -P ../Nord/photograph.py -- 07 tests/f"$f" 1120 730 5 "$f" >tests/f"$f".log 2>&1
done
