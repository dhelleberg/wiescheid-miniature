../.venv/bin/python -u ground.py > tests/ground.log 2>&1 &
../.venv/bin/python -u -c 'from terrain import D; import streets; streets.build(D)' > tests/roads.log 2>&1 &
wait
tail -6 tests/ground.log; tail -10 tests/roads.log
