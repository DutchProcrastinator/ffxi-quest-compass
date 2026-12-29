import unittest

from questcompass.notify import Notifier

DUE = (1_800_000_000, "A new day has dawned", "You can continue A Quest.")


class TestNotifier(unittest.TestCase):
    def setUp(self):
        self.ran = []
        self.notifier = Notifier(lambda command: self.ran.append(command) or True)

    def timers(self):
        return [c for c in self.ran if c[0] == "systemd-run"]

    def test_sets_one_timer_per_wait(self):
        self.notifier.update(True, "a", 1, DUE)
        self.notifier.update(True, "a", 1, DUE)
        self.assertEqual(len(self.timers()), 1)
        self.assertIn("--on-calendar=2027-01-15 08:00:00 UTC", self.timers()[0])
        self.assertEqual(self.timers()[0][-2:], list(DUE[1:]))
        self.assertFalse([a for a in self.timers()[0] if "desktop-entry" in a])      # GNOME would drop it at once

    def test_kept_when_the_day_started_or_another_quest_is_shown(self):
        self.notifier.update(True, "a", 1, DUE)
        count = len(self.ran)
        self.notifier.update(True, "a", 1, None)
        self.notifier.update(True, "b", 0, None)
        self.assertEqual(len(self.ran), count)

    def test_cancelled_when_the_step_changes_or_turned_off(self):
        self.notifier.update(True, "a", 1, DUE)
        self.notifier.update(True, "a", 2, None)
        self.assertEqual(self.ran[-1][:3], ["systemctl", "--user", "stop"])
        self.notifier.update(False, "a", 1, DUE)
        count = len(self.ran)
        self.notifier.update(False, "a", 1, DUE)
        self.assertEqual(len(self.ran), count)
        self.assertEqual(len(self.timers()), 1)


if __name__ == "__main__":
    unittest.main()
