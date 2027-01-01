"""How fast you get through cutscenes: the add-on times each from its start to your answer, its scripted pauses are
taken off, and the median words a minute of the rest, over the last 50, says how fast you read. You can also set your
speed yourself, or count what is outside the limits below. As lib/pace.lua in Quest Companion."""

KEPT, LEAST = 50, 5     # cutscenes counted, and how many are needed before they say anything
SHORT = 50              # words: an event with less is a menu or a few lines, not a cutscene
# Words a minute nobody reads: the scene was skipped, or it was a menu whose many lines are mostly never shown.
MOST = 400
SLOWEST = 50            # words a minute: below this you were away from the game, not reading
OWN = 10, 2000          # words a minute you can set yourself


def readable(words, seconds, slow=False, fast=False):
    """slow, fast: also count what is below or above the limits."""
    return seconds > 0 and (slow or SLOWEST <= words / seconds * 60) and (fast or words / seconds * 60 <= MOST)


def own(value):
    """A speed you typed, None when it isn't one. A fraction is cut off: 150.5 is 150."""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return int(value) if OWN[0] <= value <= OWN[1] else None


def kept(reading, slow=False, fast=False):
    """The saved samples that count."""
    return [sample for sample in reading.get("samples", ()) if readable(*sample, slow, fast)]


def speed(reading, slow=False, fast=False):
    """Words a minute, None until enough cutscenes are timed."""
    speeds = sorted(words / seconds * 60 for words, seconds in kept(reading, slow, fast))
    if len(speeds) < LEAST:
        return None
    middle = (len(speeds) - 1) / 2
    return (speeds[int(middle)] + speeds[int(middle + 0.5)]) / 2


def take(reading, timed, count, on, slow=False, fast=False):
    """Takes over the answers the add-on timed, each once. reading: what is kept, {"samples", "seen"}.
    timed: [when, "zone:event", seconds] of the latest ones. count(zone, event): (words, seconds of pauses), or None
    when it can't tell (without the game's files): those are tried again the next time.
    on: False marks them as seen only. Returns whether reading changed."""
    seen = reading.get("seen", [])
    taken = []
    for when, key, seconds in timed:
        if f"{when}/{key}" in seen:
            continue
        counted = count(*map(int, key.split(":"))) if on else (0, 0)
        if counted is None:
            continue
        taken.append(f"{when}/{key}")
        words, pause = counted
        seconds -= pause
        if words >= SHORT and readable(words, seconds, slow, fast):
            reading["samples"] = [*reading.get("samples", ()), [words, seconds]][-KEPT:]
    if taken:
        reading["seen"] = [*seen, *taken][-KEPT:]
    return bool(taken)


def note(reading, on, manual=None, slow=False, fast=False):
    """What the settings say about it."""
    found, timed = speed(reading, slow, fast), len(kept(reading, slow, fast))
    if manual:
        measured = f" Measured: {int(found + 0.5)}." if on and found else ""
        return f"Reading times count {manual} words a minute, as you set.{measured}"
    if not on:
        return "Off: reading times count 200 words a minute."
    if found:
        return f"Your speed: {int(found + 0.5)} words a minute, from your last {timed} cutscenes."
    return f"{timed} of {LEAST} cutscenes timed. Until then reading times count 200 words a minute."
