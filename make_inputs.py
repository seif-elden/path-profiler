#!/usr/bin/env python3
"""Create the input text files. The seed is fixed, so they are always the same.

    python3 make_inputs.py              all the files in inputs/
    python3 make_inputs.py 5000         print a grades input with 5000 students
"""
import os
import random
import sys


def grades(n):
    rng = random.Random(n)
    lines = [str(n)]
    for i in range(n):
        marks = [rng.randint(30, 100) for _ in range(4)]
        lines.append(" ".join(map(str, [1000 + i] + marks)))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(grades(int(sys.argv[1])), end="")
    else:
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")
        os.makedirs(folder, exist_ok=True)
        files = {"sheet3.txt": "99 49 49\n",         # the loops in the C code sheet
                 "sheet3_small.txt": "10 10 49\n",   # the run in the Event_Log sheet
                 "grades_100.txt": grades(100)}
        for name, text in files.items():
            with open(os.path.join(folder, name), "w") as f:
                f.write(text)
            print("wrote inputs/" + name)
