#!/usr/bin/env python3
"""Search the local copy of BG Wiki (see AGENTS.md, "Local BG Wiki").

    tools/search_wiki.py gnole claw          pages with all these words, titles first
    tools/search_wiki.py --page "Gnole Claw" the whole page, as wiki source text

The copy comes from https://github.com/ffxi-dev/wiki-dumps and stays outside this repository.
"""
import argparse
import gzip
import json
import sys
from pathlib import Path

FOLDER = Path("~/.local/share/bg-wiki").expanduser()
FILES = ("bg-wiki.jsonl.gz", "bg-wiki-categories.jsonl.gz")


def pages(folder):
    for name in FILES:
        with gzip.open(Path(folder) / name, "rt", encoding="utf8") as file:
            for line in file:
                yield json.loads(line)


def search(folder, words):
    """[(page, line with a match)]: exact title, then all words in the title, then all words in the text."""
    words = [w.lower() for w in words]
    found = []
    for page in pages(folder):
        title, text = page["title"].lower(), page["wikitext"]
        if all(w in title for w in words):
            rank = 0 if title == " ".join(words) else 1
        elif all(w in title or w in text.lower() for w in words):
            rank = 2
        else:
            continue
        # the line that has the most of the words
        best = max(text.splitlines() or [""], key=lambda line: sum(w in line.lower() for w in words))
        found.append((rank, len(title), page, best.strip()))
    found.sort(key=lambda f: f[:2])
    return [(page, line) for _, _, page, line in found]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("words", nargs="+")
    parser.add_argument("--page", action="store_true", help="print the page with this title")
    parser.add_argument("-n", type=int, default=15, help="how many results (15)")
    parser.add_argument("--folder", type=Path, default=FOLDER)
    args = parser.parse_args()
    if missing := [name for name in FILES if not (args.folder / name).exists()]:
        sys.exit(f"Not in {args.folder}: {', '.join(missing)}. Get them from https://github.com/ffxi-dev/wiki-dumps/releases")
    if args.page:
        title = " ".join(args.words).replace("_", " ").lower()
        page = next((p for p in pages(args.folder) if p["title"].lower() == title), None)
        if not page:
            sys.exit("No page with that title; search for it without --page.")
        print(f"{page['title']}\n{page['url']}\nLast edited {page['timestamp'][:10]}\n\n{page['wikitext']}")
        return
    found = search(args.folder, args.words)
    for page, line in found[:args.n]:
        print(f"{page['title']}  ({page['timestamp'][:10]})  {page['url']}\n    {line[:200]}")
    print(f"{len(found)} pages" + (f", {args.n} shown" if len(found) > args.n else ""))


if __name__ == "__main__":
    main()
