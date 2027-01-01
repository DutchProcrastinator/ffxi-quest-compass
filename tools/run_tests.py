#!/usr/bin/env python3
"""Runs the checks side by side, one process per group of tests.

    python3 -B tools/run_tests.py                          everything, before a push
    python3 -B tools/run_tests.py test_talk test_records   only these test files, while working
    python3 -B tools/run_tests.py --python                 the Python tests alone (the Windows build)
"""
import os
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
CHUNK = 6       # tests in one process: small enough to spread the slow ones over the cores


def cases(suite):
    for item in suite:
        yield from cases(item) if isinstance(item, unittest.TestSuite) else (item,)


def groups(files):
    """The test names, a few of one class together. A file that can't be imported runs whole, to show why."""
    sys.path[:0] = [str(TESTS), str(ROOT)]
    classes = {}
    for case in cases(unittest.defaultTestLoader.discover(str(TESTS))):
        broken = type(case).__module__ == "unittest.loader"
        module = case._testMethodName if broken else type(case).__module__
        if not files or module in files:
            key = module if broken else f"{module}.{type(case).__qualname__}"
            classes.setdefault(key, []).append(module if broken else case.id())
    return {f"{key} #{i // CHUNK + 1}": names[i:i + CHUNK]
            for key, names in classes.items() for i in range(0, len(names), CHUNK)}


def run(command, env):
    start = time.monotonic()
    done = subprocess.run(command, cwd=ROOT, env=env, text=True, errors="replace",
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.returncode, done.stdout, time.monotonic() - start


def main():
    only_python = "--python" in sys.argv
    files = {Path(name).stem for name in sys.argv[1:] if name != "--python"}
    start = time.monotonic()
    env = os.environ | {"PYTHONPATH": os.pathsep.join((str(TESTS), str(ROOT)))}
    python = [sys.executable, "-B", "-m", "unittest"]
    jobs = {name: (python + names, env) for name, names in groups(files).items()}
    if files - {name.split(".")[0] for name in jobs}:
        sys.exit(f"No such test file: {', '.join(sorted(files - {n.split('.')[0] for n in jobs}))}")
    with tempfile.TemporaryDirectory() as folder:
        if not files and not only_python:
            (Path(folder) / "data").mkdir()
            jobs["add-on of the app"] = (["luajit", "tests/test_addon.lua"], env | {"QC_TMP": folder})
            jobs["add-on in the game"] = (["luajit", "companion/tests/test_addon.lua"], env)
            jobs["page script"] = (["node", "--check", "ui/app.js"], env)
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            results = dict(zip(jobs, pool.map(lambda job: run(*job), jobs.values())))
    failed = [name for name, (code, _, _) in results.items() if code]
    for name in failed:
        print(f"== {name}\n{results[name][1]}")
    slowest = max(results, key=lambda name: results[name][2])
    print(f"{len(jobs)} groups in {time.monotonic() - start:.0f} s (slowest: {slowest}, {results[slowest][2]:.0f} s)")
    print(f"FAILED: {', '.join(failed)}" if failed else "OK")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
