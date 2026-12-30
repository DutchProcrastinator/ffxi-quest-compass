"""merge.py FETCHED PROJECT [--write]: quest files, new spots, wiki terms and LOCAL lines from finished agy jobs."""
import ast, json, math, re, sys, textwrap
from pathlib import Path
R, P = Path(sys.argv[1]), Path(sys.argv[2]); B = R / "repo"
J = lambda v: json.dumps(v, ensure_ascii=False)
load = lambda f: json.loads(f.read_text())
def lit(text, pattern): return ast.literal_eval(re.search(pattern, text, re.S)[1])
pages_of = lambda t: lit(t, r"\nPAGES = (\{.*?\})[ \t]*\n\n")
terms_of = lambda t: [x.strip() for x in re.search(r'TERMS = """(.*?)"""', t, re.S)[1].replace("\n", " ").split(",")]
local_of = lambda t: lit(t, r"\nLOCAL = (\{.*?\n\})")
# What gets written builds on the project, which may have moved on since the queue took its copy of the repo.
base_wiki = (P / "questcompass/wiki.py").read_text(); have = terms_of(base_wiki); old_pages = pages_of(base_wiki)
base_local = local_of((P / "tools/build_wiki.py").read_text())
base = load(B / "quests/places.json"); places = load(P / "quests/places.json")
new, terms, pages, local, files, nolocal = [], [], {}, {}, {}, []
for job in sorted((R / "jobs").iterdir()):
    if not job.is_dir(): continue
    i = job.name
    if not json.loads((P / "quests" / f"{i}.json").read_text()).get("stub"): continue
    q, stub = load(job / "quests" / f"{i}.json"), load(B / "quests" / f"{i}.json")
    for k in ("name", "label", "page", "order", "mission", "current", "completed", "requires"):
        if q.get(k) != stub.get(k): print("HEAD", i, k, J(stub.get(k)), "->", J(q.get(k)))
    if q.get("checked") is not False or q.get("stub"): print("FLAG", i)
    mine = load(job / "quests/places.json")
    if {k: v for k, v in base.items() if k != "zones"} != {k: v for k, v in mine.items() if k != "zones"}: print("PLACES-EXTRA", i)
    text = (job / "quests" / f"{i}.json").read_text(); rename = {}
    for z, v in mine["zones"].items():
        old = base["zones"].get(z, {}).get("spots", {})
        for n, s in old.items():
            if v["spots"].get(n) != s: print("CHANGED-SPOT", i, z, n)
        for n, s in v.get("spots", {}).items():
            if n in old: continue
            spots = places["zones"].setdefault(z, {"spots": {}})["spots"]
            same = [m for m, t in spots.items() if math.dist(*zip(*zip(t["world"], s["world"]))) < 3 and t.get("map", 0) == s.get("map", 0) and t["label"].split(",")[0] == s["label"].split(",")[0]]
            if same: m = same[0]
            else:
                m, k = n, 2
                while m in spots: m, k = f"{n}-{k}", k + 1
                spots[m] = s; new.append((z, m, s))
            if m != n: rename[z, n] = m
    for (z, a), b in rename.items():
        a, b, e = re.escape(a), b, z
        text = re.sub(rf'("zone": {e},\s*"spot": )"{a}"', rf'\1"{b}"', text)
        text = re.sub(rf'(\[\s*{e},\s*)"{a}"(?=\s*\])', rf'\1"{b}"', text)
        text = re.sub(rf'("{e}":\s*)"{a}"', rf'\1"{b}"', text)
    for step in json.loads(text)["steps"]:
        if "spot" in step and step["spot"] not in places["zones"].get(str(step.get("zone")), {}).get("spots", {}):
            print("NO-SPOT", i, step.get("zone"), step["spot"])
    # The project's own heading wins: it may have been set again since the queue's copy of the repo.
    now, made = load(P / "quests" / f"{i}.json"), json.loads(text)
    keys = [k for k in ("name", "label", "page", "order", "mission", "current", "completed", "requires", "finale") if made.get(k) != now.get(k)]
    if keys:
        print("KEPT", i, " ".join(keys))
        for k in keys:
            if k in now: made[k] = now[k]
            else: made.pop(k, None)
        text = json.dumps(made, indent=2, ensure_ascii=False) + "\n"
    files[i] = text
    wiki = (job / "questcompass/wiki.py").read_text()
    terms += [t for t in terms_of(wiki) if t not in have and t not in terms]
    for k, v in pages_of(wiki).items():
        if k not in old_pages:
            if pages.get(k, v) != v: print("PAGE-VARIES", i, k, v, pages[k])
            pages[k] = v
    mine_local = local_of((job / "tools/build_wiki.py").read_text())
    if i in mine_local and i not in base_local: local[i] = mine_local[i]
    elif len(q["steps"]) > 1 and i not in base_local: nolocal.append((i, len(q["steps"])))
print(len(files), "quests,", len(new), "spots,", len(terms), "terms,", len(pages), "pages,", len(local), "LOCAL;", "multi-step without LOCAL:", len(nolocal))
print(" ".join(f"{i}:{n}" for i, n in nolocal))
if "--write" not in sys.argv: sys.exit()
for i, text in files.items(): (P / "quests" / f"{i}.json").write_text(text)
f = P / "quests/places.json"; t = f.read_text(); d = json.loads(t); add = {}
for z, n, s in new:
    s["world"] = [round(v, 1) for v in s["world"]]
    add.setdefault(z, []).append(f"{J(n)}: {J(s)}")
for z in sorted(add, key=int):
    body = ",\n      ".join(add[z])
    if z in d["zones"]:
        start = t.index(f'    "{z}": {{'); a = t.index("{", t.index('"spots"', start)); depth = 0
        for i in range(a, len(t)):
            depth += (t[i] == "{") - (t[i] == "}")
            if depth == 0: break
        deep = '\n      "spots"' in t[start:a]
        t = t[:i].rstrip() + (",\n" if d["zones"][z]["spots"] else "\n") + ("        " + body.replace("\n      ", "\n        ") if deep else "      " + body) + t[i:]
    else:
        e = t.index('\n  },\n  "sources"'); t = t[:e] + f',\n    "{z}": {{"spots": {{\n      {body}}}}}' + t[e:]
json.loads(t); f.write_text(t)
w = P / "questcompass/wiki.py"; s = w.read_text()
raw = re.search(r'TERMS = """(.*?)"""', s, re.S)[1]
s = s.replace(raw, "\n".join(textwrap.wrap(", ".join(terms_of(s) + terms), 128, break_on_hyphens=False)), 1)
rows, line = [], ""
for k, v in {**old_pages, **pages}.items():
    one = f"{J(k)}: " + (repr(v) if '"' in v else J(v))
    if line and len(line) + len(one) > 125: rows.append(line + ","); line = one
    else: line += (", " if line else "") + one
s = re.sub(r"\nPAGES = \{.*?\}[ \t]*\n\n", lambda _: "\nPAGES = {" + "\n         ".join(rows + [line]) + "}\n\n", s, count=1, flags=re.S)
compile(s, "wiki", "exec"); w.write_text(s)
w = P / "tools/build_wiki.py"; s = w.read_text()
rows = "".join(f"    {J(i)}: ({n}, {J(v)}),\n" for i, (n, v) in sorted(local.items()))
s = re.sub(r"(\nLOCAL = \{.*?\n)\}", lambda m: m[1] + rows + "}", s, count=1, flags=re.S)
compile(s, "build_wiki", "exec"); w.write_text(s)
