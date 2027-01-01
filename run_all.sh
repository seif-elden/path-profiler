#!/bin/sh
# Repeats everything in the report: inputs, tests, the examples, the evaluation.
set -e
cd "$(dirname "$0")"
python3 make_inputs.py

# these two mostly sleep (the lecture example takes 8 seconds), so run them together
python3 tests/test_profiler.py & tests=$!
python3 profiler.py examples/lecture.c --out outputs/lecture > /dev/null & lecture=$!
wait $tests
wait $lecture
cat outputs/lecture/report.txt

python3 profiler.py examples/sheet3.cpp --input inputs/sheet3.txt       --out outputs/sheet3
python3 profiler.py examples/sheet3.cpp --input inputs/sheet3_small.txt --out outputs/sheet3_small
python3 profiler.py examples/grades.c   --input inputs/grades_100.txt   --out outputs/grades

# alone, so that nothing disturbs the timing
python3 evaluate.py
