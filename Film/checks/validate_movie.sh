/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec -t 7 "$1" --python-exit-code 1 -P Film/checks/validate_stages.py -- --movie > Film/checks/validate_movie.log 2>&1
tail -15 Film/checks/validate_movie.log
