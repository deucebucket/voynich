#!/usr/bin/env python3
"""Number-identity check for REDACTED results and data files.

A results/data file may ship as REDACTED only when string values changed (a private term, a local path, a
private link) and every number is identical. JSON/JSONL files are parsed and walked in parallel (dict values
in order, list items by position; keys may be renamed); every number, boolean and null must be equal and the
shapes must match. Other text files must have the same sequence of numeric tokens.

    python3 kit_tools/check_numbers.py --source <private checkout>   # re-check every REDACTED results/data row
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
NUM = re.compile(rb"(?<![A-Za-z0-9_.])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def _walk_equal(a, b) -> bool:
    if isinstance(a, dict) and isinstance(b, dict):
        if len(a) != len(b):
            return False
        return all(_walk_equal(x, y) for x, y in zip(a.values(), b.values()))
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_walk_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, str) and isinstance(b, str):
        return True
    if isinstance(a, float) and isinstance(b, float) and a != a and b != b:
        return True  # NaN
    return type(a) is type(b) and a == b


def numbers_identical(path: str, a: bytes, b: bytes) -> bool:
    try:
        if path.endswith(".jsonl"):
            la = [json.loads(x) for x in a.decode("utf-8").splitlines() if x.strip()]
            lb = [json.loads(x) for x in b.decode("utf-8").splitlines() if x.strip()]
            return _walk_equal(la, lb)
        if path.endswith(".json"):
            return _walk_equal(json.loads(a), json.loads(b))
    except UnicodeDecodeError:
        return False
    except ValueError:
        pass  # a file that is not valid JSON (some published criteria files are not): compare the number tokens as text
    return NUM.findall(a) == NUM.findall(b)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", type=Path, required=True)
    a = ap.parse_args()
    lines = (KIT / "kit_tools" / "alignment.tsv").read_text().splitlines()
    cols = lines[0].split("\t")
    rows = [dict(zip(cols, l.split("\t"))) for l in lines[1:]]
    n = bad = 0
    for r in rows:
        if r["status"] != "REDACTED" or r["kind"] not in ("results", "data"):
            continue
        src = subprocess.run(["git", "-C", str(a.source), "show", f"{r['source_commit']}:{r['source_path']}"],
                             capture_output=True).stdout
        kit = (KIT / r["kit_path"]).read_bytes()
        n += 1
        if not numbers_identical(r["kit_path"], src, kit):
            bad += 1
            print("NUMBERS DIFFER:", r["kit_path"])
    print(f"check_numbers: {n} REDACTED results/data files, {bad} with any number changed")
    print("RESULT:", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
