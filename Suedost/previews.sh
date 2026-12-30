set -e
../.venv/bin/python details.py
zsh build.sh
zsh shot.sh 12 tests/Bend2 1296 864 6 1004 >tests/bend2.log 2>&1
zsh shot.sh 10 tests/Hotel2 1152 768 6 1 >tests/hotel2.log 2>&1
zsh shot.sh 11 tests/Night 1008 672 5 577 >tests/night.log 2>&1
