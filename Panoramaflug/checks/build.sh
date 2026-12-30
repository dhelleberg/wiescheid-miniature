set -eu
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec -t 6 Wiescheid-Platzrunde.blend --python-exit-code 1 -P Panoramaflug/build.py > Panoramaflug/checks/build.log 2>&1 || { tail -20 Panoramaflug/checks/build.log;exit 1; }
tail -10 Panoramaflug/checks/build.log
