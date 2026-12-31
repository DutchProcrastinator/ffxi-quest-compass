#!/usr/bin/env python3
"""run_order.py [-n COUNT] [-j WORKERS]. Queue: one agy run per stub, each in its own copy of the project, in agy's own
sandbox (--mode auto). Resumable: finished stubs are skipped.
Stops at the Gemini quota, or after six failures in a row.   run.py [-n COUNT] [-j WORKERS]"""
import argparse, json, re, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path("/root/quest-compass-agy")
REPO, SERVER, JOBS = ROOT / "repo", ROOT / "server", ROOT / "jobs"
MODEL = "gemini-4-neon-low"
# SSH_CONNECTION: without it agy does not find its login under systemd.
ENV = {"HOME": "/root", "PATH": "/root/.local/bin:/usr/local/bin:/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "SSH_CONNECTION": "127.0.0.1 1 127.0.0.1 22"}


SECTIONS = {"acp": "A Crystalline Prophecy", "amk": "A Moogle Kupo d'Etat", "asa": "A Shantotto Ascension"}


PHASE = "order"
# The owner's order (2026-12-30): Abyssea, then the main missions from the start of the game, then the other quests.
MISSIONS = ["bastok", "sandoria", "windurst", "zilart", "toau", "cop"]
LABELS = ["Bastok quest", "San d'Oria quest", "Windurst quest", "Jeuno quest", "Other areas quest",
          "Outlands quest", "Aht Urhgan quest", "Crystal War quest"]


def stubs():
    found = []
    for path in (REPO / "quests").glob("*.json"):
        q = json.loads(path.read_text())
        if not isinstance(q, dict) or not q.get("stub"):
            continue
        series, label, order = q.get("current", {}).get("series"), q.get("label", ""), q.get("order", 0)
        if label == "Abyssea quest":
            rank = (0, 0)
        elif "quest" not in label:
            rank = (1, MISSIONS.index(series) if series in MISSIONS else len(MISSIONS))
        else:
            rank = (2, LABELS.index(label) if label in LABELS else len(LABELS))
        found.append((rank, order, path.stem, series or "quest", q))
    return [(ident, group, q) for _, _, ident, group, q in sorted(found, key=lambda f: f[:3])]


def prompt(ident, group, q):
    keep = {k: v for k, v in q.items() if k not in ("stub", "about", "steps")}
    kind = "quest" if "quest" in q.get("label", "") else "mission"
    page = q.get("page", q["name"])
    return f'''Read AGENTS.md and docs/adding-quests.md in {JOBS / ident} and follow them (above all "Stubs") to write the real steps for one {kind}: "{q["name"]}". Work only in {JOBS / ident}. SERVER is {SERVER}, already complete.
The stub is quests/{ident}.json. Replace it, keeping these exactly: {json.dumps(keep, ensure_ascii=False)}. Leave out "stub". "about" is one short sentence without spoilers. The wiki page: python3 -B tools/search_wiki.py --page "{page}". The player belongs to Bastok. Where the wiki or script names something needed first, say it in the first step's text.
Look for its script under {SERVER}/scripts/missions/ or {SERVER}/scripts/quests/; older ones are spread over the NPC scripts in {SERVER}/scripts/zones/ (grep for the {kind}'s name in capitals with underscores). If there is none or only a TODO, use the wiki, with positions from {SERVER}/data/zones/<zone>/npcs.yaml: a missing script is expected, do not stop for it. Steps without a proven test get "done": [], except that the last step stays [{{"completed": true}}] when the stub has "completed", else as in the stub. Some zones have no teleporter or zone line yet: still add their spots. Follow "How many steps": split the {kind} into one step for each thing the player does; one step only when there is a single thing. More than one step needs its lines in LOCAL in tools/build_wiki.py (step 7).
Different from the instructions, because others are written at the same time and the game is not installed here:
- Skip step 5 (build_roads.py); don't edit roads.json, walks.json, DRAWN or the tests. That is done later. Ignore test failures that come from that or from missing GTK.
- Add new spots at the end of their zone's list in places.json (a new zone at the end of the zones); never change or rename existing ones. Use an existing spot when it is the same person or place.
- Zones with several maps are allowed: use the wiki's map square, leave "map" out on new spots, and report each one.
- For an instance or battlefield zone, the spot is the entrance outside it.
- A checker ERROR only about the stub's name against the server's spelling is expected; don't rename.
bg-wiki/ holds only this quest's file, on purpose: don't remake the others, and ignore test failures that come from that.
Don't update HANDOFF, TASKS or DECISIONS. No git. Finish with the report, short.'''


stop = threading.Event()
failed = 0


def log(text):
    line = f"{time.strftime('%F %T %Z')} {text}"
    print(line, flush=True)
    with open(ROOT / f"{PHASE}.log", "a") as out:
        out.write(line + "\n")


def done(ident):
    try:
        return not json.loads((JOBS / ident / "quests" / f"{ident}.json").read_text()).get("stub")
    except (OSError, ValueError):
        return False


def copy_repo(job, ident):
    """The repo without .git, and of bg-wiki/ only this quest's file and the licence: a full copy per job ran the disk
    out of inodes. The writers read the wiki from ~/.local/share/bg-wiki (tools/search_wiki.py), not from bg-wiki/."""
    def skip(folder, names):
        if Path(folder) == REPO / "bg-wiki":
            return [n for n in names if n not in (f"{ident}.json", "licence.json", "README.md")]
        return [n for n in names if n == ".git"]
    shutil.copytree(REPO, job, ignore=skip)


def run(item):
    global failed
    ident, group, q = item
    if stop.is_set() or (ROOT / "jobs-claude" / ident).exists():  # run_claude.py has it
        return
    job = JOBS / ident
    shutil.rmtree(job, ignore_errors=True)
    copy_repo(job, ident)
    command = ["/root/.local/bin/agy", "--no-server", "--add-dir", "/root/.local/share/bg-wiki", "--add-dir", str(SERVER), "--mode", "auto",
                      "--model", MODEL, "--output-format", "json", "-p", prompt(ident, group, q)]
    out, err = JOBS / f"{ident}.json", JOBS / f"{ident}.err"
    start = time.time()
    with open(out, "w") as o, open(err, "w") as e:
        try:
            code = subprocess.run(command, stdout=o, stderr=e, stdin=subprocess.DEVNULL, timeout=1200, cwd=job, env=ENV).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    try:
        answer = json.loads(out.read_text())
    except ValueError:
        answer = {}
    bad = answer.get("status") != "SUCCESS"
    said = (json.dumps(answer) if bad else "") + err.read_text()[-4000:]
    if re.search(r"RESOURCE_EXHAUSTED|quota reached|code 429", said):
        stop.set()
        shutil.rmtree(job)
        log(f"{ident}: Gemini quota reached, stopping")
        return
    ok = done(ident)
    failed = 0 if ok else failed + 1
    log(f"{ident}: {'written' if ok else 'NOT written'}, exit {code}, {time.time() - start:.0f}s")
    if failed >= 6:
        stop.set()
        log("six failures in a row, stopping")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", type=int)
    parser.add_argument("-j", type=int, default=3)
    options = parser.parse_args()
    all_stubs = stubs()
    todo = [s for s in all_stubs if not done(s[0])][:options.n]
    log(f"start: {len(todo)} to do of {len(all_stubs)}, model {MODEL}, {options.j} at a time")
    with ThreadPoolExecutor(options.j) as pool:
        list(pool.map(run, todo))
    log(f"end: {sum(done(s[0]) for s in all_stubs)} of {len(all_stubs)} written")


if __name__ == "__main__":
    main()
