"""A desktop notification when the new day a step waits for starts. A systemd user timer sends it,
so it arrives with the app closed too. No GUI code."""
import subprocess
import sys
import time

from .setup import APP_ID

UNIT = "quest-compass-newday"


def run(command):
    """Whether it worked."""
    try:
        return subprocess.run(command, capture_output=True, timeout=5).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


class Notifier:
    """One timer, for the wait of the current step. It stays when the player looks at another quest."""
    def __init__(self, run=run):
        self.run, self.set, self.off = run, None, False      # set: (quest, step, when) of the timer

    def cancel(self):
        self.run(["systemctl", "--user", "stop", f"{UNIT}.timer"])
        self.set = None

    def update(self, on, quest, step, due):
        """due: (seconds since 1970, title, text) when this step waits for a day that has not started, else None."""
        if not on:
            if not self.off:        # also one set by an earlier run of the app
                self.cancel()
            self.off = True
            return
        self.off = False
        if due and self.set != (quest, step, due[0]):
            self.cancel()
            when, title, text = due
            stamp = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(when))
            if not self.run(["systemd-run", "--user", "--collect", "--quiet", f"--unit={UNIT}", f"--on-calendar={stamp}",
                         "--timer-property=AccuracySec=1s", "--", "notify-send", "--app-name=Quest Compass", f"--icon={APP_ID}",
                         f"--hint=string:desktop-entry:{APP_ID}", "--", title, text]):
                print("Can't set the new-day notification: systemd-run failed.", file=sys.stderr)
            self.set = quest, step, when        # also after a failure: don't try again five times a second
        elif not due and self.set and self.set[0] == quest and self.set[1] != step:
            self.cancel()       # the step was done or taken back
