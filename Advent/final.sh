set -e
BL=/Applications/Blender.app/Contents/MacOS/Blender
function photograph_view {
 "$BL" -b --factory-startup -t 9 ../Wiescheid-Weihnachtshaus.blend --python-exit-code 1 -P shot.py -- "$@" >tests/final"$1".log 2>&1
}
photograph_view 16 Weihnachtshaus 1800 1160 10 332
photograph_view 18 Rentierschlitten 1440 936 8 577
photograph_view 17 Lichtergarten 1320 858 6 577
