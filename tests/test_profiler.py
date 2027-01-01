#!/usr/bin/env python3
"""Checks that the profiler gives the right answers:  python3 tests/test_profiler.py"""
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXE = ".exe" if os.name == "nt" else ""      # nt = Windows
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, ROOT)
from analyze import per_call, per_function, read_event_log, read_path_profile, replay
from instrument import InstrumentError, instrument
from make_inputs import grades


class ProfilerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

    def file(self, name, text=None):
        path = os.path.join(self.temp.name, name)
        if text is not None:
            with open(path, "w") as f:
                f.write(text)
        return path

    def profile(self, source, input_file=None):
        """Run the profiler and return the path profile without unused paths."""
        command = [sys.executable, os.path.join(ROOT, "profiler.py"), source,
                   "--out", self.file("out")]
        if input_file:
            command += ["--input", input_file]
        run = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.log = self.file("out/event_log.txt")
        profile = read_path_profile(self.file("out/path_profile.txt"))
        used = {p: n for p, n in profile.items() if n[0]}
        self.assertEqual(used, replay(read_event_log(self.log)))
        return used

    def profile_text(self, code):
        return self.profile(self.file("test.c", code))

    def example(self, name):
        return os.path.join(ROOT, "examples", name)

    def test_same_path_counts_as_the_excel_sheet(self):
        result = self.profile(self.example("sheet3.cpp"), self.file("in", "99 49 49"))
        counts = {" calls ".join(p): n[0] for p, n in result.items()}
        self.assertEqual(counts["main calls square"], 148)
        self.assertEqual(counts["main calls f1 calls square"], 245)
        self.assertEqual(counts["main calls f2 calls square"], 215)
        self.assertEqual(counts["main calls cube"], 99)
        self.assertEqual(counts["main calls f1 calls cube"], 245)
        self.assertEqual(counts["main calls f2 calls cube"], 430)

    def test_same_event_log_as_the_excel_sheet(self):
        self.profile(self.example("sheet3.cpp"), self.file("in", "10 10 49"))
        ours = [f"{event.lower()} {f}" for _, event, f in read_event_log(self.log)]
        with open(os.path.join(HERE, "sheet3_expected_log.txt")) as f:
            self.assertEqual(ours, f.read().split("\n")[:-1])

    def test_same_times_as_the_lecture(self):
        result = per_function(self.profile(self.example("lecture.c")))
        calls = {f: n[0] for f, n in result.items()}
        self.assertEqual(calls, {"main": 1, "f1": 1, "f2": 1, "cube": 3, "square": 2})
        inclusive = {"main": 8, "f1": 2, "f2": 3, "cube": 6, "square": 2}
        exclusive = {"main": 0, "f1": 0, "f2": 0, "cube": 6, "square": 2}
        for f in calls:
            self.assertAlmostEqual(result[f][1] / 1e9, inclusive[f], delta=0.1)
            self.assertAlmostEqual(result[f][2] / 1e9, exclusive[f], delta=0.1)

    def test_swap_count_is_right(self):
        """Bubble sort swaps once for every pair that is in the wrong order."""
        text = grades(300)
        sums = [sum(map(int, line.split()[1:])) for line in text.split("\n")[1:-1]]
        wrong = sum(a < b for i, a in enumerate(sums) for b in sums[i + 1:])
        result = self.profile(self.example("grades.c"), self.file("in", text))
        self.assertEqual(result["main", "sort_students", "swap"][0], wrong)

    def test_same_calls_as_gprof(self):
        text = self.file("in", grades(300))
        result = per_function(self.profile(self.example("grades.c"), text))
        program = self.file("g" + EXE)
        subprocess.run(["gcc", "-pg", "-no-pie", self.example("grades.c"),
                        "-o", program], check=True)
        with open(text) as f:
            subprocess.run([program], stdin=f, stdout=subprocess.DEVNULL,
                           cwd=self.temp.name, check=True)
        flat = subprocess.run(["gprof", "-b", "-p", program, self.file("gmon.out")],
                              capture_output=True, text=True, check=True).stdout
        found = re.findall(r'^\s*[\d.]+\s+[\d.]+\s+[\d.]+\s+(\d+).*?(\w+)$', flat, re.M)
        gprof = {name: int(calls) for calls, name in found}
        ours = {f: n[0] for f, n in result.items() if f != "main"}
        gprof.pop("main", None)
        self.assertEqual(ours, gprof)

    def test_program_output_does_not_change(self):
        text = self.file("in", grades(50))
        self.profile(self.example("grades.c"), text)
        program = self.file("plain" + EXE)
        subprocess.run(["gcc", self.example("grades.c"), "-o", program], check=True)
        with open(text) as f:
            plain = subprocess.run([program], stdin=f, capture_output=True).stdout
        with open(self.file("out/program_output.txt"), "rb") as f:
            self.assertEqual(f.read(), plain)

    def test_comments_strings_and_early_returns(self):
        result = self.profile_text('''
            #include <stdio.h>
            /* b() { */ // b(); }
            int b(int x) { if (x) return 1; return 0; }
            int a(int x) { printf("b() } {\\n"); char c = '}'; (void)c; return b(x) + b(0); }
            int main(void) { a(1); return 0; }''')
        self.assertEqual(per_call(result), {("main", "a"): 1, ("a", "b"): 2})

    def test_exit_inside_a_function(self):
        result = self.profile_text('''
            #include <stdlib.h>
            void stop(void) { exit(0); }
            void a(void) { stop(); }
            int main(void) { a(); return 0; }''')
        self.assertEqual(result["main", "a", "stop"][0], 1)

    def test_function_given_to_qsort(self):
        result = self.profile_text('''
            #include <stdlib.h>
            int cmp(const void *a, const void *b) { return *(int*)a - *(int*)b; }
            int main(void) { int v[] = {2, 1}; qsort(v, 2, sizeof(int), cmp); return 0; }''')
        self.assertEqual(result["main", "cmp"][0], 1)

    def test_log_bigger_than_the_buffer(self):
        result = self.profile_text('''
            void a(void) {}
            int main(void) { int i; for (i = 0; i < 100000; i++) a(); return 0; }''')
        self.assertEqual(result["main", "a"][0], 100000)
        times = [t for t, _, _ in read_event_log(self.log)]
        self.assertEqual(times, sorted(times))

    def test_every_path_gets_its_own_number(self):
        _, graph, paths, inc = instrument('''
            void d() {} void c() { d(); } void b() { d(); c(); }
            void a() { b(); c(); } int main() { a(); d(); b(); }''')
        for r, path in enumerate(paths):
            self.assertEqual(sum(inc[e] for e in zip(path, path[1:])), r)
        self.assertEqual(len(set(map(tuple, paths))), len(paths))

    def test_recursion_is_refused(self):
        with self.assertRaisesRegex(InstrumentError, "a calls b calls a"):
            instrument("void b(); void a() { b(); } void b() { a(); } int main() { a(); }")

    def test_overloading_is_refused(self):
        with self.assertRaisesRegex(InstrumentError, "a is defined twice"):
            instrument("int a(int x) {} int a(double x) {} int main() { a(1); }")

    def test_hidden_call_stops_with_a_message(self):
        source = self.file("test.c", '''
            #define SQ(x) square(x)
            int square(int x) { return x * x; }
            int main(void) { return SQ(0); }''')
        run = subprocess.run([sys.executable, os.path.join(ROOT, "profiler.py"),
                              source, "--out", self.file("out")],
                             capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("square was called from main, but that call was not found",
                      run.stderr)


if __name__ == "__main__":
    unittest.main()
