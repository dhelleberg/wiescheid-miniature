set -e
BL=/Applications/Blender.app/Contents/MacOS/Blender
zsh ../Suedost/check.sh castle.py >tests/build.log 2>&1
for n in 05 13 14 15;do
 "$BL" -b --factory-startup -t 9 tests/proof.blend --python-exit-code 1 -P ../Nord/photograph.py -- "$n" tests/castle"$n" 1080 720 4 1004 >tests/r"$n".log 2>&1
done
