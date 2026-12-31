import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
try:
    import build_cutscenes
except ImportError:     # PyYAML, which only the tools need
    build_cutscenes = None

SCRIPT = """
[xi.zone.SOMEWHERE] =
{
    ['Old_Sage'] = quest:progressEvent(1),
    ['Gate_Guard'] =
    {
        onTrigger = function(player, npc)
            return quest:event(2)
        end,
    },
    onEventFinish =
    {
        [1] = function(player, csid, option, npc)
            quest:begin(player)
        end,
        [3] = function(player, csid, option, npc)
            quest:complete(player)
        end,
    },
},
"""


@unittest.skipUnless(build_cutscenes, "needs PyYAML")
class Matching(unittest.TestCase):
    def test_only_clear_answers(self):
        server = SimpleNamespace(zones={5: "somewhere"}, key_items={}, items={})
        step = lambda head, done: {"head": head, "zone": 5, "done": done}
        quest = {"steps": [step("Talk to the Old Sage", [{"active": True}]), step("Speak to the Gate Guard", []),
                           step("Go on", []), step("Return", [{"completed": True}])]}
        found = build_cutscenes.matches(quest, SCRIPT, server)
        self.assertEqual({i: event for i, (event, _) in found.items()}, {0: "5:1", 1: "5:2", 3: "5:3"})

    def test_a_scene_on_walking_in(self):
        script = """
[xi.zone.TOWN] =
{
    onZoneIn = function(player, prevZone)
        if prevZone == xi.zone.FIELD then
            return 7
        end
    end,
    onEventFinish =
    {
        [7] = function(player, csid, option, npc)
            mission:complete(player)
        end,
    },
},
"""
        server = SimpleNamespace(zones={5: "town", 6: "field", 8: "cave"}, key_items={}, items={})
        step = lambda zone: {"head": "Walk in", "zone": zone, "done": [{"completed": True}]}
        found = build_cutscenes.matches({"steps": [step(6)]}, script, server)
        self.assertEqual({i: event for i, (event, _) in found.items()}, {0: "5:7"})
        self.assertEqual(build_cutscenes.matches({"steps": [step(8)]}, script, server), {})

    def test_insert_keeps_the_layout(self):
        text = '{"steps": [\n  {"done": [],\n   "zone": 5},\n  {"done": [{"completed": true}], "zone": 5}\n]}\n'
        out = build_cutscenes.insert(text, {0: ("5:2", ""), 1: ("5:3", "")})
        self.assertEqual(out, text.replace('[],\n', '[], "cutscene": "5:2",\n')
                         .replace('true}]', 'true}], "cutscene": "5:3"'))
        self.assertEqual(json.loads(out)["steps"][1]["cutscene"], "5:3")


if __name__ == "__main__":
    unittest.main()
