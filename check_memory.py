#!/usr/bin/env python3
"""Read and compare two JSON memory-window descriptions. Never touches hardware."""
import argparse
import json
from pathlib import Path
import sys

LIMIT = 1 << 64
MAX_INPUT = 4096

def parse_window(path):
    with Path(path).open("rb") as src:
        raw = src.read(MAX_INPUT + 1)
    if len(raw) > MAX_INPUT:
        raise ValueError("input exceeds 4096 bytes")

    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("duplicate field")
            obj[key] = value
        return obj

    obj = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(obj, dict) or set(obj) != {"base", "size"}:
        raise ValueError("expected exactly base and size")
    base, size = obj["base"], obj["size"]
    if type(base) is not int or type(size) is not int:
        raise ValueError("base and size must be JSON integers")
    if not 0 <= base < LIMIT or not 0 < size < LIMIT or base + size > LIMIT:
        raise ValueError("window must fit in the unsigned 64-bit address space")
    return base, size

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observed", help="JSON window from a trusted input record")
    parser.add_argument("expected", help="JSON window from the expected configuration")
    args = parser.parse_args(argv)
    try:
        observed = parse_window(args.observed)
        expected = parse_window(args.expected)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    if observed != expected:
        print("MISMATCH: memory windows differ", file=sys.stderr)
        return 1
    print("MATCH: memory windows agree")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
