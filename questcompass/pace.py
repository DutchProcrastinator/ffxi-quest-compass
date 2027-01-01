"""How fast you get through cutscenes: the add-on times each from its start to your answer, its scripted pauses are
taken off, and the median words a minute of the rest, over the last 50, says how fast you read. As lib/pace.lua in
Quest Companion."""

KEPT, LEAST = 50, 5     # cutscenes counted, and how many are needed before they say anything
SHORT = 50              # words: an event with less is a menu or a few lines, not a cutscene
# Words a minute nobody reads: the scene was skipped, or it was a menu whose many lines are mostly never shown.
MOST = 400
SLOWEST = 50            # words a minute: below this you were away from the game, not reading


def readable(words, seconds):
    return seconds > 0 and SLOWEST <= words / seconds * 60 <= MOST


def kept(reading):
    """The saved samples that count: earlier versions kept impossible ones."""
    return [sample for sample in reading.get("samples", ()) if readable(*sample)]


def speed(reading):
    """Words a minute, None until enough cutscenes are timed."""
    speeds = sorted(words / seconds * 60 for words, seconds in kept(reading))
    if len(speeds) < LEAST:
        return None
    middle = (len(speeds) - 1) / 2
    return (speeds[int(middle)] + speeds[int(middle + 0.5)]) / 2


def take(reading, timed, count, on):
    """Takes over the answers the add-on timed, each once. reading: what is kept, {"samples", "seen"}.
    timed: [when, "zone:event", seconds] of the latest ones. count(zone, event): (words, seconds of pauses) or None.
    on: False marks them as seen only. Returns whether reading changed."""
    seen = reading.get("seen", [])
    new = [entry for entry in timed if f"{entry[0]}/{entry[1]}" not in seen]
    for when, key, seconds in new:
        words, pause = (on and count(*map(int, key.split(":")))) or (0, 0)
        seconds -= pause
        if words >= SHORT and readable(words, seconds):
            reading["samples"] = [*kept(reading), [words, seconds]][-KEPT:]
    if new:
        reading["seen"] = [*seen, *(f"{when}/{key}" for when, key, _ in new)][-KEPT:]
    return bool(new)


def note(reading, on):
    """What the settings say about it."""
    if not on:
        return "Off: reading times count 200 words a minute."
    found, timed = speed(reading), len(kept(reading))
    if found:
        return f"Your speed: {int(found + 0.5)} words a minute, from your last {timed} cutscenes."
    return f"{timed} of {LEAST} cutscenes timed. Until then reading times count 200 words a minute."
