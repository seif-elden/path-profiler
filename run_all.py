#!/usr/bin/env python3
"""Repeats everything in the report: inputs, tests, examples and evaluation.

    Linux:    python3 run_all.py
    Windows:  python run_all.py
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = [("sheet3.cpp", "sheet3.txt", "sheet3"),
            ("sheet3.cpp", "sheet3_small.txt", "sheet3_small"),
            ("grades.c", "grades_100.txt", "grades")]


def start(*command):
    return subprocess.Popen([sys.executable, *command], cwd=ROOT)


def check(process):
    if process.wait() != 0:
        sys.exit("FAILED: " + " ".join(process.args[1:]))


def main():
    check(start("make_inputs.py"))

    # these two mostly sleep (the lecture example takes 8 seconds), so run them together
    tests = start("tests/test_profiler.py")
    lecture = start("profiler.py", "examples/lecture.c", "--out", "outputs/lecture")
    check(tests)
    check(lecture)

    for source, data, folder in EXAMPLES:
        check(start("profiler.py", "examples/" + source, "--input", "inputs/" + data,
                    "--out", "outputs/" + folder))

    # alone, so that nothing disturbs the timing
    check(start("evaluate.py"))
    print("Everything finished. The results are in the outputs folder.")


if __name__ == "__main__":
    main()
