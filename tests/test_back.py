"""Go back: the window returns to where you were before a click on a link."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from questcompass.controller import Controller, Dirs


class Back(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        dirs = Dirs(*(Path(folder.name) / name for name in ("config.json", "state.json", "cache", "maps")))
        front = SimpleNamespace(evaluate=lambda script: None)
        self.control = Controller(front, dirs, {}, False, None)
        self.control.maps = True
        self.control.guide = SimpleNamespace(by_id={"one": {}, "two": {}}, routes={"Jeuno": [(1, None)]},
                                             sold=lambda item: [(1, "", "")] if item == "Map of Jeuno" else [])

    def send(self, **message):
        self.control.on_message(message)

    def test_a_quest_and_a_route_opened_by_links(self):
        self.send(quest="one", link=True)
        self.send(destination=["Jeuno", 0], link=True)
        self.send(page="")
        self.assertEqual((self.control.destination, len(self.control.back)), ((1, None), 2))
        self.send(back=True)
        self.assertEqual((self.control.destination, self.control.memory()["quest"]), (None, "one"))
        self.send(back=True)
        self.assertEqual((self.control.memory()["quest"], self.control.back), (None, []))

    def test_a_map_on_upgrades(self):
        self.send(page="upgrades")
        self.send(seller="Map of Jeuno", link=True, page="")
        self.assertEqual((self.control.destination, self.control.page), ("Map of Jeuno", ""))
        self.send(back=True)
        self.assertEqual((self.control.destination, self.control.page), (None, "upgrades"))

    def test_going_elsewhere_yourself_forgets(self):
        for message in ({"quest": "two"}, {"destination": None, "link": True}, {"nation": "bastok"}):
            self.send(quest="one", link=True)
            self.send(**message)
            self.assertEqual(self.control.back, [], message)


if __name__ == "__main__":
    unittest.main()
