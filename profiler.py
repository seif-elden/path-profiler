#!/usr/bin/env python3
"""Measure a C/C++ program made of functions that call each other.

    python3 profiler.py examples/sheet3.cpp --input inputs/sheet3.txt --out outputs/sheet3
"""
import argparse
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXE = ".exe" if os.name == "nt" else ""      # nt = Windows
sys.path.insert(0, os.path.join(HERE, "src"))
from analyze import make_report
from instrument import InstrumentError, instrument


def main():
    ap = argparse.ArgumentParser(description="Path profiler for simple C/C++ programs")
    ap.add_argument("source", help="the C or C++ file to measure")
    ap.add_argument("--input", help="text file given to the program as its input")
    ap.add_argument("--out", default="outputs/run", help="folder for the results")
    ap.add_argument("--cflags", default="", help="extra compiler options, e.g. --cflags='-O2 -lm'")
    ap.add_argument("--no-log", action="store_true",
                    help="only write path_profile.txt (for very long runs)")
    args = ap.parse_args()

    # utf-8 so that comments in any language are kept as they are
    with open(args.source, encoding="utf-8", errors="surrogateescape") as f:
        source = f.read()
    try:
        new_source, _, paths, _ = instrument(source)
    except InstrumentError as e:
        sys.exit(f"{args.source}: {e}")

    os.makedirs(args.out, exist_ok=True)
    for old in ("event_log.txt", "path_profile.txt", "report.txt"):
        if os.path.exists(os.path.join(args.out, old)):
            os.remove(os.path.join(args.out, old))

    ext = os.path.splitext(args.source)[1]
    new_file = os.path.join(args.out, "instrumented" + ext)
    with open(new_file, "w", encoding="utf-8", errors="surrogateescape") as f:
        f.write(new_source)
    program = os.path.abspath(os.path.join(args.out, "program" + EXE))
    compiler = "gcc" if ext == ".c" else "g++"
    if not shutil.which(compiler):
        sys.exit(f"{compiler} was not found. See the Install part of README.md")
    build = [compiler, new_file, "-I", os.path.join(HERE, "src"),
             "-I", os.path.dirname(os.path.abspath(args.source)),
             "-o", program] + args.cflags.split()
    if subprocess.run(build).returncode != 0:
        sys.exit("the instrumented program did not compile")

    if args.input:
        shutil.copyfile(args.input, os.path.join(args.out, "input.txt"))
    env = dict(os.environ, PROF_OUT=os.path.abspath(args.out),
               PROF_LOG="0" if args.no_log else "1")
    stdin = open(args.input) if args.input else subprocess.DEVNULL
    with open(os.path.join(args.out, "program_output.txt"), "w") as out:
        code = subprocess.run([program], stdin=stdin, stdout=out, env=env).returncode
    os.remove(program)
    if not os.path.exists(os.path.join(args.out, "path_profile.txt")):
        sys.exit(f"the program stopped early (code {code}), nothing was saved")
    if code != 0:
        print(f"note: the program returned {code}")

    print(f"{len(paths)} paths found, results are in {args.out}/")
    if args.no_log:
        with open(os.path.join(args.out, "path_profile.txt")) as f:
            print(f.read())
        return
    report = make_report(os.path.join(args.out, "event_log.txt"),
                         os.path.join(args.out, "path_profile.txt"))
    with open(os.path.join(args.out, "report.txt"), "w") as f:
        f.write(report)
    print("\n" + report)


if __name__ == "__main__":
    main()
