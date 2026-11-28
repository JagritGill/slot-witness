"""Bounded JSON loading and strict model validation; no network access."""

import json
import os
import re
import stat

MAX_BYTES = 65_536
MAX_ITEMS = 24
MAX_CAPACITY = 1_000_000_000
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,31}\Z")


class InputError(ValueError):
    """Unsupported or malformed input."""


def _fields(value, names, label):
    if type(value) is not dict or set(value) != set(names):
        raise InputError(f"{label} must contain exactly: {', '.join(names)}")


def _id(value):
    if type(value) is not str or ID.fullmatch(value) is None:
        raise InputError("IDs must be 1..32 ASCII letters/digits/_/-, starting with a letter")
    return value


def validate(value):
    """Return canonical fresh dictionaries, leaving caller input untouched."""
    _fields(value, ("resources", "requests"), "root")
    for label in ("resources", "requests"):
        if type(value[label]) is not list or len(value[label]) > MAX_ITEMS:
            raise InputError(f"{label} must be a list of at most {MAX_ITEMS} entries")
    capacities = {}
    for row in value["resources"]:
        _fields(row, ("id", "capacity"), "resource")
        name = _id(row["id"])
        if name in capacities:
            raise InputError("duplicate resource ID")
        capacity = row["capacity"]
        if type(capacity) is not int or not 0 <= capacity <= MAX_CAPACITY:
            raise InputError(f"capacity must be an integer from 0 to {MAX_CAPACITY}")
        capacities[name] = capacity
    options = {}
    for row in value["requests"]:
        _fields(row, ("id", "options"), "request")
        name = _id(row["id"])
        if name in options:
            raise InputError("duplicate request ID")
        choices = row["options"]
        if type(choices) is not list or len(choices) > MAX_ITEMS:
            raise InputError("options must be a list of at most 24 resource IDs")
        seen = set()
        for choice in choices:
            choice = _id(choice)
            if choice not in capacities or choice in seen:
                raise InputError("options must reference distinct declared resources")
            seen.add(choice)
        options[name] = tuple(sorted(seen))
    return dict(sorted(capacities.items())), dict(sorted(options.items()))


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError("duplicate JSON object key")
        result[key] = value
    return result


def _constant(_):
    raise InputError("non-finite JSON constants are unsupported")


def load(path):
    """Read a trusted stable regular file once, with a strict byte bound."""
    try:
        flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
        fd = os.open(path, flags)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
                raise InputError("input must be a regular file of at most 65536 bytes")
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise InputError("input exceeds 65536 bytes")
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_object,
                          parse_constant=_constant)
    except InputError:
        raise
    except (OSError, ValueError, RecursionError) as error:
        raise InputError("cannot read a regular UTF-8 JSON file (no final symlink or BOM)") from error
