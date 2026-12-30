set -e
BL=/Applications/Blender.app/Contents/MacOS/Blender
zsh ../Suedost/check.sh castle.py >tests/build2.log 2>&1
for n in 14 15 13 05;do
 f=1004
 if [[ "$n" = "05" ]];then f=577;fi
 "$BL" -b --factory-startup -t 9 tests/proof.blend --python-exit-code 1 -P ../Nord/photograph.py -- "$n" tests/castleB"$n" 1080 720 5 "$f" >tests/b"$n".log 2>&1
done
