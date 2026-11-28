"""Command-line entry point."""

import argparse
import json
import sys

from .core import audit
from .input import InputError, load
from .report import render


def _limit(text):
    if not text.isascii() or not text.isdecimal() or len(text) > 2 or int(text) > 24:
        raise argparse.ArgumentTypeError("must be a decimal integer from 0 to 24")
    return int(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Find compatible-capacity shortages and useful extra slots.")
    parser.add_argument("snapshot", help="stable local UTF-8 JSON file")
    parser.add_argument("--json", action="store_true", help="emit the complete schema-1 report")
    parser.add_argument("--max-unmatched", type=_limit, help="exit 1 if unmatched count exceeds this bound")
    args = parser.parse_args(argv)
    try:
        result = audit(load(args.snapshot))
    except InputError as error:
        print(f"slot-witness: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True) if args.json else render(result))
    return int(args.max_unmatched is not None and result["unmatched_count"] > args.max_unmatched)


if __name__ == "__main__":
    raise SystemExit(main())
