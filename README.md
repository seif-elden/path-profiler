# Path profiler for C/C++ programs

Measures a C or C++ program made of functions that call each other. It adds
instrumentation code to every function, runs the program and saves:

- **`path_profile.txt`**: every call path, how many times it ran and its time
- **`event_log.txt`**: every function start and end, with the time and the caller
- **`report.txt`**: who called whom, time per function, call tree, hot path

Project for Software Performance Evaluation (CSE433), Ain Shams University.

## What you need

Linux, Python 3.8 or newer, `gcc` and `g++`. No Python packages.
The tests also use `gprof` (part of binutils).

## Repeat our work

    git clone https://github.com/seif-elden/path-profiler.git
    cd path-profiler
    ./run_all.sh

This creates the inputs, runs the tests, runs the examples and measures the
overhead. It takes under a minute. Frequencies will be the same as ours. Times
depend on the computer.

## Measure your own program

    python3 profiler.py myprogram.c --input myinput.txt --out outputs/myprogram

| Option | Meaning |
|---|---|
| `--input FILE` | text file given to the program as its keyboard input |
| `--out FOLDER` | where to put the results |
| `--cflags "-O2 -lm"` | extra compiler options |
| `--no-log` | only the path profile, for programs with millions of calls |

## How it works

1. `src/instrument.py` reads the source and finds which function calls which.
2. It gives every path from `main` its own number `r`. Each call adds a fixed
   amount to `r` and each return takes it away.
3. It adds one line, `PROF_FUNCTION(F_name);`, to the top of every function.
4. `src/prof.h` is the code behind that line. It counts `count[r]++`, reads the
   clock and writes the event.
5. `src/analyze.py` rebuilds everything from the event log with a call stack, and
   checks that the result equals the path profile.

## Files

| | |
|---|---|
| `profiler.py` | the program to run |
| `src/` | the instrumentation code, the instrumenter and the analysis |
| `examples/` | the C/C++ programs we measured |
| `make_inputs.py`, `inputs/` | input generator and the input text files |
| `outputs/` | our results, including the instrumented source of each example |
| `evaluate.py` | overhead: original, gprof and our profiler |
| `tests/` | automatic checks |

## Limits

- No recursion and no classes. Recursion is detected and refused with a message.
- One source file. Overloaded functions are refused.
- Calls hidden in macros or function pointers stop the run with a message.
  Passing a function directly, as in `qsort(..., compare)`, works.
- Very short functions look slower than they are, because reading the clock also
  takes time.
