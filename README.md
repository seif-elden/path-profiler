# Path profiler for C/C++ programs

Measures a C or C++ program made of functions that call each other. It adds
instrumentation code to every function, runs the program and saves:

- **`path_profile.txt`**: every call path, how many times it ran and its time
- **`event_log.txt`**: every function start and end, with the time and the caller
- **`report.txt`**: who called whom, time per function, call tree, hot path

Project for Software Performance Evaluation (CSE433), Ain Shams University.

## Install

You need Python 3, `gcc`, `g++` and `gprof`. No Python packages.
We used Ubuntu 24.04, Python 3.12 and gcc 13.3.

### Linux (Ubuntu)

    sudo apt update
    sudo apt install python3 gcc g++ binutils git

### Windows 10 or 11

Use WSL, which runs Ubuntu inside Windows.

1. Open **PowerShell as administrator** and run:

       wsl --install

2. Restart the computer, then open **Ubuntu** from the Start menu. The first time,
   it asks you to choose a user name and password.
3. In the Ubuntu window, run the two Linux commands above.

Run all the commands below in the Ubuntu window too, not in PowerShell.

- To see the results in Windows, run `explorer.exe outputs` inside the project folder.
- Your Windows files are under `/mnt/c`. For example, `C:\Users\Ali\test.c` is
  `/mnt/c/Users/Ali/test.c`.

## Repeat our work

    git clone https://github.com/seif-elden/path-profiler.git
    cd path-profiler
    bash run_all.sh

This creates the inputs, runs the tests, runs the examples and measures the
overhead. It takes about 30 seconds. Frequencies will be the same as ours. Times
depend on the computer.

If you have the zip file instead, unzip it and run `bash run_all.sh` inside the
`path-profiler` folder.

## Measure your own program

    python3 profiler.py myprogram.c --input myinput.txt --out outputs/myprogram

| Option | Meaning |
|---|---|
| `--input FILE` | text file given to the program as its keyboard input |
| `--out FOLDER` | where to put the results |
| `--cflags "-O2 -lm"` | extra compiler options |
| `--no-log` | only the path profile, for programs with millions of calls |

The results are printed and also saved in the `--out` folder:

| File | What is inside |
|---|---|
| `path_profile.txt` | path number, frequency, time and path |
| `event_log.txt` | time, Start or End, function, caller |
| `report.txt` | the summary |
| `instrumented.c` / `.cpp` | the source after our code was added |
| `program_output.txt` | what the program itself printed |
| `input.txt` | a copy of the input, if there was one |

## Example

    python3 profiler.py examples/sheet3.cpp --input inputs/sheet3.txt --out outputs/sheet3

The last part of the report:

```
3. CALL TREE (frequency and inclusive time)
main             x1         0.000355 s
|-- square       x148       0.000010 s
|-- cube         x99        0.000002 s
|-- f1           x49        0.000051 s
|   |-- square   x245       0.000013 s
|   `-- cube     x245       0.000009 s
`-- f2           x43        0.000058 s
    |-- square   x215       0.000006 s
    `-- cube     x430       0.000014 s

4. RESULT
Hot path:         main -> f2 -> cube
Slowest function: main  (65.7% of the time is inside it)
Most used path:   main -> f2 -> cube  (frequency 430)
```

The first lines of the event log:

```
Time(s)        Event  Function             Caller
0.000000100    Start  main                 -
0.000011991    Start  square               main
0.000012029    End    square               main
0.000017665    Start  cube                 main
0.000017700    End    cube                 main
```

The full results are in [`outputs/sheet3`](outputs/sheet3).

| Example | What it shows |
|---|---|
| `examples/sheet3.cpp` | the course example, with known path counts to compare with |
| `examples/lecture.c` | the timed example from the lecture, with known times |
| `examples/grades.c` | finding the slow function in a program that reads a file |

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

| File or folder | What it is |
|---|---|
| `profiler.py` | the program to run |
| `src/` | the instrumentation code, the instrumenter and the analysis |
| `examples/` | the C/C++ programs we measured |
| `make_inputs.py`, `inputs/` | input generator and the input text files |
| `outputs/` | our results, including the instrumented source of each example |
| `evaluate.py` | measures the overhead: original, gprof and our profiler. Writes `outputs/evaluation.txt` |
| `tests/` | automatic checks: `python3 tests/test_profiler.py` |
| `run_all.sh` | runs all of the above |

## Limits

- No recursion and no classes. Recursion is detected and refused with a message.
- One source file. Overloaded functions are refused.
- Calls hidden in macros or function pointers stop the run with a message.
  Passing a function directly, as in `qsort(..., compare)`, works.
- Very short functions look slower than they are, because reading the clock also
  takes time.
