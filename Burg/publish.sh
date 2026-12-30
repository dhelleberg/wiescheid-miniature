set -e
BL=/Applications/Blender.app/Contents/MacOS/Blender
"$BL" -b --factory-startup -t 9 tests/proof.blend --python-exit-code 1 -P finish.py >tests/publish.log 2>&1
for n in 05 13 14 15;do
 f=1004
 if [[ "$n" = "05" ]];then f=577;fi
 "$BL" -b --factory-startup -t 9 ../Wiescheid-Haus-Graven.blend --python-exit-code 1 -P ../Nord/photograph.py -- "$n" Haus-Graven-"$n" 1500 1000 9 "$f" >tests/final"$n".log 2>&1
done
