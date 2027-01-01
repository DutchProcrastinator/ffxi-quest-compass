"""What is in the add-on's files. A value of another type, in a file edited by hand or mixed up, is left out: unknown,
as if the add-on had not written it. What is not named here is kept as it is.

A shape is a type, [shape] for a list, (shape, ...) for a list of exactly those, {KEY: shape} for a table with any
keys of that kind, {name: shape} for the fields of a table, or a regular expression for text."""
import re

NUMBER = int, float
ID = re.compile(r"\d+")         # a key that is a number
NAME = re.compile(r".*")        # any key
BAD = object()

SHAPES = {
    "position": {"logged_in": bool, "zone": int, "x": NUMBER, "y": NUMBER, "z": NUMBER, "facing": NUMBER, "time": NUMBER,
                 "talking": str, "battlefield": bool, "points": [(str, NUMBER, NUMBER, NUMBER)]},
    "progress": {
        "character": int, "key_items": [int], "items": {ID: int}, "quests": {ID: str}, "events": [str], "teleports": str,
        "menus": {NAME: str}, "jobs": {ID: int}, "gear": [int], "warps": {ID: NUMBER}, "bonus": [int], "spells": [int],
        "gil": int, "bag": (int, int), "exp": (int, int), "currencies": {ID: (NUMBER, str)}, "kept": bool, "petition": int,
        "unity": bool, "records": {"active": str, "bytes": str, "done": {ID: str}, "of_unity": int}, "session": int,
        "arrived": NUMBER, "warp_ring": bool, "timed": [(NUMBER, re.compile(r"\d+:\d+"), NUMBER)]},
    "profile": {
        "character": int, "name": str, "main_job": int, "sub_job": int, "jobs": {NAME: int},
        "job_points": {NAME: {"jp": int, "jp_spent": int, "cp": int}}, "merits": {NAME: int}, "skills": {NAME: int},
        "status": {NAME: int}, "masters": {ID: int}, "merit_points": {"limit": int, "points": int, "max": int},
        "eminence": str, "played": int, "trusts": [int], "spells": [int]},
    "items": {"character": int, "bags": {NAME: {"size": int, "items": [(int, int)]}}, "equipment": {NAME: int}},
}
WHOLE = {"merit_points"}        # shown only with all of its fields


def fit(value, shape):
    """The value without what has the wrong type, BAD when nothing of it can be used."""
    if isinstance(shape, re.Pattern):
        return value if isinstance(value, str) and shape.fullmatch(value) else BAD
    if isinstance(shape, list):
        if value == {}:         # the add-on writes an empty list as {}
            return []
        if not isinstance(value, list):
            return BAD
        return [kept for one in value if (kept := fit(one, shape[0])) is not BAD]
    if isinstance(shape, tuple) and shape != NUMBER:
        if not isinstance(value, list) or len(value) != len(shape):
            return BAD
        found = [fit(one, part) for one, part in zip(value, shape)]
        return BAD if BAD in found else found
    if isinstance(shape, dict):
        if not isinstance(value, dict):
            return BAD
        keys = next((key for key in shape if isinstance(key, re.Pattern)), None)
        found = {}
        for key, one in value.items():
            if keys and not keys.fullmatch(key):
                continue
            part = shape[keys] if keys else shape.get(key)
            kept = one if part is None else fit(one, part)
            if kept is not BAD:
                found[key] = kept
        return found
    # True and False count as numbers in Python, not here.
    return value if isinstance(value, shape) and (shape is bool or not isinstance(value, bool)) else BAD


def checked(name, data):
    """One of the add-on's files, by its name, with only values of the right type."""
    found = fit(data, SHAPES[name])
    for key in WHOLE & found.keys():
        if found[key].keys() < SHAPES[name][key].keys():
            del found[key]
    if name == "position" and any(key in data and key not in found for key in "xyz"):
        for key in "xyz":       # a position is whole or not at all
            found.pop(key, None)
    return found
