"""A desktop notification when the new day a step waits for starts. A systemd user timer sends it,
so it arrives with the app closed too; on Windows the system's scheduled notifications do. No GUI code."""
import os
import subprocess
import sys
import time

from .setup import APP_ID

UNIT = "quest-compass-newday"


def run(command, env=None):
    """Whether it worked. env: variables on top of ours."""
    try:
        if env is None:
            return subprocess.run(command, capture_output=True, timeout=5).returncode == 0
        return subprocess.run(command, capture_output=True, timeout=20, env=os.environ | env,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


class Notifier:
    """One timer, for the wait of the current step. It stays when the player looks at another quest."""
    def __init__(self, run=run):
        self.run, self.set, self.off = run, None, False      # set: (quest, step, when) of the timer

    def cancel(self):
        self.run(["systemctl", "--user", "stop", f"{UNIT}.timer"])
        self.set = None

    def schedule(self, when, title, text):
        """Whether it worked."""
        stamp = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(when))
        # No desktop-entry hint: GNOME then ties the notification to the app and drops it as soon as notify-send exits.
        return self.run(["systemd-run", "--user", "--collect", "--quiet", f"--unit={UNIT}", f"--on-calendar={stamp}",
                         "--timer-property=AccuracySec=1s", "--", "notify-send", "--app-name=Quest Compass", f"--icon={APP_ID}",
                         "--", title, text])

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
            if not self.schedule(when, title, text):
                print("Can't set the new-day notification.", file=sys.stderr)
            self.set = quest, step, when        # also after a failure: don't try again five times a second
        elif not due and self.set and self.set[0] == quest and self.set[1] != step:
            self.cancel()       # the step was done or taken back


# Windows keeps a scheduled notification itself, so it arrives with the app closed, also after a restart.
# What to say goes in variables, never in the script.
TOAST = r"""
$ErrorActionPreference = 'Stop'
[void][Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
[void][Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime]
$key = "HKCU:\Software\Classes\AppUserModelId\$env:QC_APP"
if (-not (Test-Path $key)) { [void](New-Item $key -Force) }
Set-ItemProperty $key DisplayName 'Quest Compass'
$notifier = [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($env:QC_APP)
foreach ($old in $notifier.GetScheduledToastNotifications()) { $notifier.RemoveFromSchedule($old) }
if ($env:QC_AT) {
    $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
    $xml.LoadXml('<toast><visual><binding template="ToastGeneric"><text/><text/></binding></visual></toast>')
    $texts = $xml.GetElementsByTagName('text')
    [void]$texts.Item(0).AppendChild($xml.CreateTextNode($env:QC_TITLE))
    [void]$texts.Item(1).AppendChild($xml.CreateTextNode($env:QC_TEXT))
    $at = [DateTimeOffset]::FromUnixTimeSeconds([long]$env:QC_AT)
    $notifier.AddToSchedule((New-Object Windows.UI.Notifications.ScheduledToastNotification $xml, $at))
}
"""
POWERSHELL = ["powershell", "-NoProfile", "-NonInteractive", "-Command", "Invoke-Expression $env:QC_SCRIPT"]


class WindowsNotifier(Notifier):
    def toast(self, at="", title="", text=""):
        """Replaces the scheduled notification; without a time only removes it."""
        return self.run(POWERSHELL, {"QC_SCRIPT": TOAST, "QC_APP": APP_ID, "QC_AT": str(at), "QC_TITLE": title, "QC_TEXT": text})

    def cancel(self):
        self.toast()
        self.set = None

    def schedule(self, when, title, text):
        return self.toast(int(when), title, text)
