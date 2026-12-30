set -e
BL=/Applications/Blender.app/Contents/MacOS/Blender
zsh check.sh build.py >tests/build.log 2>&1
for n in "$@"; do
 "$BL" -b --factory-startup -t 9 tests/proof.blend --python-exit-code 1 -P shot.py -- "$n" tests/v"$n" 1200 780 5 332 >tests/r"$n".log 2>&1
done
