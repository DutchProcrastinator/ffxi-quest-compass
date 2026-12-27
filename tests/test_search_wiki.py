"""Run: python3 -B -m unittest discover tests   (uses made-up pages, not the real copy)"""
import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import search_wiki   # noqa: E402


class SearchWikiTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        texts = {"Red Stone Guide": "x", "Cave": "Intro\nDrops a Red\nA red stone here", "Red Stone": "y", "Red Hat": "z"}
        for name, some in zip(search_wiki.FILES, (texts, {"Category:Stones": "red"})):
            with gzip.open(self.folder / name, "wt", encoding="utf8") as file:
                for title, text in some.items():
                    file.write(json.dumps({"title": title, "wikitext": text}) + "\n")

    def test_order_and_line(self):
        found = search_wiki.search(self.folder, ["Red", "stone"])
        self.assertEqual([p["title"] for p, _ in found], ["Red Stone", "Red Stone Guide", "Cave", "Category:Stones"])
        self.assertEqual(found[2][1], "A red stone here")


if __name__ == "__main__":
    unittest.main()
