#!/usr/bin/env python3
"""run_claude.py -n COUNT [-j WORKERS]. The same queue as run_order.py, written by the second Claude login instead of
agy: taken from the other end, into jobs-claude/, each run inside bubblewrap. Stops at the usage limit, or after three
failures in a row. Lives next to run_order.py on the queue's host."""
import argparse, json, re, shutil, subprocess, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import run_order as queue

ROOT, SERVER = queue.ROOT, queue.SERVER
AGY_JOBS, JOBS = ROOT / "jobs", ROOT / "jobs-claude"
HOME = Path("/root")
CONFIG, WIKI = HOME / ".claude-second", HOME / ".local/share/bg-wiki"
CLAUDE = (HOME / ".local/bin/claude").resolve()
MODEL = "sonnet"
TOOLS = "Bash,Read,Edit,Write,Glob,Grep"
# The whole suite takes minutes there and is run after the merge anyway.
NO_TESTS = "\nDon't run the unit tests (unittest): they are run after the merge. The quest checker is enough."
TICKS = ("\nLet the game tick every step it can: a \"done\" test for starting the quest, and for each key item or item the "
         "wiki names, as the instructions allow.")
queue.PHASE, queue.JOBS = "claude", JOBS  # for its log(), done() and prompt()

stop = threading.Event()
failed = 0
finished = 0


def sandbox(job):
    """Only what one job needs: the other services on this host stay out of sight."""
    box = ["bwrap", "--die-with-parent", "--unshare-pid", "--clearenv", "--proc", "/proc", "--dev", "/dev",
           "--tmpfs", "/tmp", "--tmpfs", str(HOME)]
    for path in ("/usr", "/etc/ssl", "/etc/ca-certificates", "/etc/resolv.conf", "/etc/hosts", "/etc/passwd",
                 "/etc/alternatives", CLAUDE, WIKI, SERVER):
        box += ["--ro-bind-try", str(path), str(path)]
    for name in ("bin", "sbin", "lib", "lib64"):
        box += ["--symlink", f"usr/{name}", f"/{name}"]
    for path in (CONFIG, job):
        box += ["--bind", str(path), str(path)]
    for key, value in (("HOME", HOME), ("CLAUDE_CONFIG_DIR", CONFIG), ("PATH", "/usr/bin:/bin"),
                       ("PYTHONDONTWRITEBYTECODE", "1")):
        box += ["--setenv", key, str(value)]
    return box + ["--chdir", str(job)]


def usage():
    env = dict(queue.ENV, CLAUDE_CONFIG_DIR=str(CONFIG))
    said = subprocess.run([str(CLAUDE), "-p", "/usage"], capture_output=True, text=True, stdin=subprocess.DEVNULL,
                          timeout=60, cwd="/tmp", env=env).stdout
    queue.log("usage: " + "; ".join(line.strip() for line in said.splitlines() if line.startswith("Current")))


def run(item):
    global failed, finished
    ident, group, q = item
    if stop.is_set() or (AGY_JOBS / ident).exists():  # agy got there since the start
        return
    job = JOBS / ident
    shutil.rmtree(job, ignore_errors=True)
    shutil.copytree(queue.REPO, job, ignore=shutil.ignore_patterns(".git"))
    command = sandbox(job) + [str(CLAUDE), "-p", queue.prompt(ident, group, q) + NO_TESTS + TICKS, "--model", MODEL,
                              "--output-format", "json", "--tools", TOOLS, "--allowedTools", TOOLS,
                              "--add-dir", str(SERVER), str(WIKI), "--strict-mcp-config"]
    out, err = JOBS / f"{ident}.json", JOBS / f"{ident}.err"
    start = time.time()
    with open(out, "w") as o, open(err, "w") as e:
        try:
            code = subprocess.run(command, stdout=o, stderr=e, stdin=subprocess.DEVNULL, timeout=1200).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    try:
        answer = json.loads(out.read_text())
    except ValueError:
        answer = {}
    said = str(answer.get("result", "")) + err.read_text()[-4000:]
    if answer.get("is_error") and (answer.get("api_error_status") == 429 or re.search(r"limit", said, re.I)):
        stop.set()
        shutil.rmtree(job)
        queue.log(f"{ident}: Claude limit reached, stopping: {said[:200]}")
        return
    ok = queue.done(ident)
    failed = 0 if ok else failed + 1
    finished += 1
    queue.log(f"{ident}: {'written' if ok else 'NOT written'}, exit {code}, {time.time() - start:.0f}s, "
              f"{answer.get('num_turns')} turns, ${answer.get('total_cost_usd') or 0:.2f} at list price")
    if finished % 10 == 0:
        usage()
    if failed >= 3:
        stop.set()
        queue.log("three failures in a row, stopping")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", type=int, required=True)
    parser.add_argument("-j", type=int, default=2)
    options = parser.parse_args()
    JOBS.mkdir(exist_ok=True)
    todo = [s for s in reversed(queue.stubs())
            if not queue.done(s[0]) and not (AGY_JOBS / s[0]).exists()][:options.n]
    queue.log(f"start: {len(todo)} to do, model {MODEL}, {options.j} at a time: " + ", ".join(s[0] for s in todo))
    usage()
    with ThreadPoolExecutor(options.j) as pool:
        list(pool.map(run, todo))
    usage()
    queue.log(f"end: {sum(queue.done(s[0]) for s in todo)} of {len(todo)} written")


if __name__ == "__main__":
    main()
