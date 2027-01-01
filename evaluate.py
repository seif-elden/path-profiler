#!/usr/bin/env python3
"""How much does the profiler slow a program down?

Runs examples/grades.c with three input sizes in four versions and keeps the
fastest of several runs, because other programs can only make a run slower. Results go to outputs/evaluation.txt.
"""
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
EXE = ".exe" if os.name == "nt" else ""      # nt = Windows
sys.path.insert(0, os.path.join(ROOT, "src"))
from analyze import read_path_profile
from instrument import instrument
from make_inputs import grades

SIZES = [500, 1000, 2000]
REPEATS = 15


def main():
    source = os.path.join(ROOT, "examples", "grades.c")
    rows = [f"Program: grades.c, {REPEATS} runs each, fastest time in ms",
            f"{'students':<10} {'calls':<10} {'original':<10} {'gprof -pg':<11} "
            f"{'paths only':<12} {'paths + log':<12} log size"]
    with tempfile.TemporaryDirectory() as temp:
        new_source = os.path.join(temp, "new.c")
        with open(source) as f, open(new_source, "w") as out:
            out.write(instrument(f.read())[0])
        plain, gprof, ours = (os.path.join(temp, n + EXE) for n in ("plain", "gprof", "ours"))
        subprocess.run(["gcc", source, "-o", plain], check=True)
        subprocess.run(["gcc", "-pg", source, "-o", gprof], check=True)
        subprocess.run(["gcc", new_source, "-I", os.path.join(ROOT, "src"),
                        "-o", ours], check=True)
        versions = [(plain, "0"), (gprof, "0"), (ours, "0"), (ours, "1")]

        for size in SIZES:
            data = os.path.join(temp, "input.txt")
            with open(data, "w") as f:
                f.write(grades(size))
            times = [[] for _ in versions]
            for _ in range(REPEATS):
                for (program, log), result in zip(versions, times):
                    env = dict(os.environ, PROF_OUT=temp, PROF_LOG=log)
                    with open(data) as f:
                        begin = time.perf_counter()
                        subprocess.run([program], stdin=f, env=env, cwd=temp,
                                       stdout=subprocess.DEVNULL, check=True)
                        result.append((time.perf_counter() - begin) * 1000)
            ms = [f"{min(t):.1f}" for t in times]
            profile = read_path_profile(os.path.join(temp, "path_profile.txt"))
            calls = sum(n[0] for n in profile.values())
            log_mb = os.path.getsize(os.path.join(temp, "event_log.txt")) / 1e6
            rows.append(f"{size:<10} {calls:<10} {ms[0]:<10} {ms[1]:<11} "
                        f"{ms[2]:<12} {ms[3]:<12} {log_mb:.1f} MB")
    text = "\n".join(rows) + "\n"
    with open(os.path.join(ROOT, "outputs", "evaluation.txt"), "w") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
