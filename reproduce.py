#!/usr/bin/env python3
"""Re-run a round's scripts into a fresh results directory and compare with the committed results.

    python3 reproduce.py --list                  # rounds, their scripts and status notes
    python3 reproduce.py --round 171             # one round (keys as in the ledger: 1, 10, 15b, 160c, ae3, z, ...)
    python3 reproduce.py --round 26 49 104       # several
    python3 reproduce.py --smoke                 # the smoke set listed in kit_tools/rounds.json
    python3 reproduce.py --all                   # every round (hours; many image rounds need inputs not shipped)
    python3 reproduce.py --round 171 --keep      # keep the run directory for inspection

How it works
  The round is run in a shadow copy of research/ under .reproduce/<round>/root/: the round's own scripts
  and data directories are copied, its results directories start EMPTY (except files listed as `seed`
  inputs in kit_tools/rounds.json), and every other directory is a symlink to research/ (read-only use).
  Scripts find the repository root from their own location, so they write into the fresh results dirs.
  Then every JSON/JSONL file that exists both in the fresh run and in the committed results is compared
  leaf by leaf: numbers within a relative tolerance (default 1e-6, per round in rounds.json), strings and
  structure exactly. Keys that only record run metadata (time, host, versions) are ignored.

Verdicts per round
  MATCH        every compared file agrees within tolerance (EXACT if bit-identical numbers)
  DIFF         at least one compared value differs; the first differences are printed
  ERROR        a command failed (files produced before the failure are still compared)
  TIMEOUT      the round did not finish within --timeout seconds (files produced so far are still compared)
  NO-OUTPUT    the commands ran but produced none of the committed JSON files
  NO-REFERENCE there is no committed results JSON to compare against (the note says whether the source project
               never committed outputs for the round or the kit withholds them)
  NEEDS-INPUT  a script stopped on an input the kit does not ship (named in the output; see kit_tools/inputs.tsv),
               or the round declares such an input in rounds.json (`needs_input`) and it is absent
  SKIPPED      the round is known to need inputs the kit does not ship (rounds.json `skip`)
  Known non-reproducible rounds (rounds.json `known_issue`) are run and reported, never hidden.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

KIT = Path(__file__).resolve().parent
RESEARCH = KIT / "research"
CONTRIB = KIT / "rounds"
WORK = KIT / ".reproduce"
CONF = KIT / "kit_tools" / "rounds.json"

META_KEYS = re.compile(r"(?i)(^|_)(time|timestamp|elapsed|runtime|duration|seconds|secs|wall|date|datetime|started|finished|"
                       r"generated|generated_at|host|hostname|cwd|python|python_version|numpy|numpy_version|platform|"
                       r"git_commit|commit|run_id|pid)($|_)")
META_EXACT = {"written", "written_utc", "written_at"}   # write-time stamps
HELPER = re.compile(r"^(common|lib|util|helpers?|_)", re.I)


def natural(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def load_conf():
    if CONF.exists():
        return json.loads(CONF.read_text())
    return {"rounds": {}, "smoke": []}


def discover():
    """{key: {"scripts": [dir], "results": [dir], "data": [dir], "root": Path}} for project and contributed rounds."""
    rounds = {}
    sdirs = sorted([p.name for p in RESEARCH.glob("scripts*") if p.is_dir()], key=natural)
    suffix = {d: d[len("scripts"):] for d in sdirs}
    keys = {d: (s or "1").lstrip("_") for d, s in suffix.items()}
    for d in sdirs:
        rounds[keys[d]] = {"scripts": [d], "results": [], "data": [], "root": RESEARCH}
    for kind in ("results", "data"):
        for p in sorted(RESEARCH.glob(kind + "*"), key=lambda p: natural(p.name)):
            if not p.is_dir():
                continue
            s = p.name[len(kind):]
            best = None
            for d, t in suffix.items():
                if t == "" and s and not s.startswith(("_", "b", "c", "d")) and s != "":
                    continue
                if s.startswith(t) and (len(s) == len(t) or not s[len(t)].isdigit()):
                    if best is None or len(t) > len(suffix[best]):
                        best = d
            if best is not None:
                rounds[keys[best]][kind].append(p.name)
    for c in sorted(CONTRIB.glob("c[0-9]*")):
        if (c / "scripts").is_dir():
            rounds[c.name] = {"scripts": ["scripts"], "results": ["results"], "data": ["data"] if (c / "data").is_dir() else [],
                              "root": c}
    return rounds


ARGLESS = {}   # scripts skipped by default_commands: they need arguments and their docstring gives no usage line
_ARGV1 = re.compile(r"sys\.argv\[1\]")


def needs_args(text: str) -> bool:
    """True when the script indexes sys.argv[1] without guarding on len(sys.argv)."""
    for ln in text.splitlines():
        if _ARGV1.search(ln) and "len(sys.argv)" not in ln and not ln.lstrip().startswith(("#", "if ")):
            return True
    return False


def docstring_commands(text: str, sd: str, name: str):
    """Usage lines 'python3 <sd>/<name> ARGS' from the script's own docstring (placeholders skipped)."""
    out = []
    for m in re.finditer(rf"python3\s+{re.escape(sd)}/{re.escape(name)}((?:[ \t]+[^\s>|#]+)*)", text):
        args = re.sub(r"(\s+[-+])+$", "", m.group(1)).strip()
        if not args or re.search(r"[A-Z]{3,}|<|\.\.\.|\[", args):
            continue
        c = f"python3 {sd}/{name} {args}"
        if c not in out:
            out.append(c)
    return out


def default_commands(info):
    """Every numbered script in order; a script that needs arguments runs the usage lines of its docstring."""
    cmds = []
    for sd in info["scripts"]:
        for f in sorted((info["root"] / sd).glob("*.py"), key=lambda p: natural(p.name)):
            if re.match(r"^\d", f.name) and not HELPER.match(f.name):
                text = f.read_text(errors="replace")
                if needs_args(text):
                    dc = docstring_commands(text, sd, f.name)
                    if dc:
                        cmds.extend(dc)
                    else:
                        ARGLESS.setdefault(sd, []).append(f.name)
                else:
                    cmds.append(f"python3 {sd}/{f.name}")
    return cmds


# ---------------------------------------------------------------- comparison

def leaves_diff(a, b, path, rtol, atol, out, limit, ignore):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if META_KEYS.search(str(k)) or str(k) in META_EXACT or any(re.search(p, f"{path}/{k}") for p in ignore):
                continue
            if k not in a or k not in b:
                out.append((f"{path}/{k}", "missing in " + ("fresh" if k not in b else "committed"), None))
                continue
            leaves_diff(a[k], b[k], f"{path}/{k}", rtol, atol, out, limit, ignore)
        return
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append((path, f"length {len(a)} vs {len(b)}", None))
            return
        for i, (x, y) in enumerate(zip(a, b)):
            leaves_diff(x, y, f"{path}[{i}]", rtol, atol, out, limit, ignore)
        return
    if isinstance(a, bool) or isinstance(b, bool):
        if a != b:
            out.append((path, f"{a!r} vs {b!r}", None))
        return
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
            return
        if a == b:
            return
        err = abs(a - b) / max(abs(a), abs(b), 1e-300)
        if math.isclose(a, b, rel_tol=rtol, abs_tol=atol):
            out.append((path, "tol", err))
        else:
            out.append((path, f"{a!r} vs {b!r}", err))
        return
    if a != b:
        out.append((path, f"{str(a)[:60]!r} vs {str(b)[:60]!r}", None))


def load_any(p: Path):
    txt = p.read_text(errors="replace")
    if p.suffix == ".jsonl":
        return [json.loads(l) for l in txt.splitlines() if l.strip()]
    return json.loads(txt)


def compare_file(committed: Path, fresh: Path, rtol, atol, ignore):
    try:
        a, b = load_any(committed), load_any(fresh)
    except Exception as e:  # unreadable
        return {"verdict": "DIFF", "n_diff": 1, "examples": [f"unreadable: {e}"], "max_rel": None, "n_tol": 0}
    out = []
    leaves_diff(a, b, "", rtol, atol, out, 50, ignore)
    unordered = False
    if (committed.suffix == ".jsonl" and [d for d in out if d[1] != "tol"] and isinstance(a, list)
            and isinstance(b, list) and len(a) == len(b)):
        # JSON-lines files written by worker pools are in completion order: compare them as a set of records
        def key(r):   # the record's identifying (non-numeric) fields
            if isinstance(r, dict):
                ident = {k: v for k, v in r.items() if isinstance(v, (str, bool)) and not META_KEYS.search(str(k))}
                return json.dumps(ident or r, sort_keys=True, default=str)
            return json.dumps(r, sort_keys=True, default=str)
        out2 = []
        leaves_diff(sorted(a, key=key), sorted(b, key=key), "", rtol, atol, out2, 50, ignore)
        if len([d for d in out2 if d[1] != "tol"]) < len([d for d in out if d[1] != "tol"]):
            out, unordered = out2, True
    real = [d for d in out if d[1] != "tol"]
    tol = [d for d in out if d[1] == "tol"]
    rels = [d[2] for d in out if d[2] is not None]
    res = {"verdict": "DIFF" if real else ("MATCH" if tol else "EXACT"), "n_diff": len(real), "n_tol": len(tol),
           "max_rel": max(rels) if rels else 0.0, "examples": [f"{p}: {m}" for p, m, _ in real[:5]]}
    if unordered:
        res["unordered"] = True
    return res


def _load_inputs():
    p = KIT / "kit_tools" / "inputs.tsv"
    out = {}
    if p.exists():
        for ln in p.read_text().splitlines()[1:]:
            c = ln.split("\t")
            if len(c) >= 5:
                out[c[0]] = c[4]
    return out


INPUTS = _load_inputs()
_MISSING = re.compile(r"(?:FileNotFoundError|No such file or directory)[^\n]*?'([^'\n]+)'|ModuleNotFoundError: No module named '([^']+)'")


def missing_input(run: Path):
    """The path (relative to the research tree) of a missing input named in the last failing log, if any."""
    logs = sorted(run.glob("log_*.txt"))
    if not logs:
        return None
    text = logs[-1].read_text(errors="replace")
    m = None
    for m in _MISSING.finditer(text):
        pass
    if not m:
        return None
    if m.group(2):
        return f"python module {m.group(2)}"
    p = m.group(1)
    if "/root/" in p:
        p = p.split("/root/", 1)[1]
    elif p.startswith(str(RESEARCH)):
        p = p[len(str(RESEARCH)) + 1:]
    return p


# ---------------------------------------------------------------- running

def build_shadow(key, info, conf):
    run = WORK / key
    if run.exists():
        shutil.rmtree(run)
    root = run / "root"
    root.mkdir(parents=True)
    src = info["root"]
    own = set(info["scripts"]) | set(info["data"]) | set(conf.get("copy", []))
    fresh = set(info["results"]) | set(conf.get("extra_results", []))
    if src != RESEARCH:  # contributed round: copy of the round dir with research/ linked inside
        for e in src.iterdir():
            if e.name in fresh:
                (root / e.name).mkdir()
            elif e.is_dir():
                shutil.copytree(e, root / e.name, symlinks=True)
            else:
                shutil.copy2(e, root / e.name)
        (root / "research").symlink_to(RESEARCH)
        for d in fresh:
            (root / d).mkdir(exist_ok=True)
    else:
        for e in RESEARCH.iterdir():
            if e.name in fresh:
                (root / e.name).mkdir()
            elif e.name in own and e.is_dir():
                shutil.copytree(e, root / e.name, symlinks=True)
            else:
                (root / e.name).symlink_to(e)
    for pattern in conf.get("seed", []):
        for f in src.glob(pattern):
            rel = f.relative_to(src)
            dst = root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            if f.is_file():
                shutil.copy2(f, dst)
    return run, root


def run_round(key, info, conf, timeout, keep=False, verbose=False):
    rc = conf.get("rounds", {}).get(key, {})
    if not rc and info["root"] != RESEARCH and (info["root"] / "round.json").exists():
        rc = json.loads((info["root"] / "round.json").read_text()).get("reproduce", {})
    res = {"round": key, "commands": [], "files": {}, "verdict": None, "note": rc.get("known_issue") or rc.get("note", "")}
    if rc.get("skip"):
        res["verdict"] = "SKIPPED"
        res["note"] = rc["skip"]
        return res
    need = [n for n in rc.get("needs_input", []) if not (info["root"] / n).exists()]
    if need:
        res["verdict"] = "NEEDS-INPUT"
        res["error"] = "missing input not in the kit: " + ", ".join(need) + (
            "; " + rc["needs_input_note"] if rc.get("needs_input_note") else "")
        return res
    cmds = rc.get("commands") or default_commands(info)
    if not rc.get("commands"):
        skipped = [n for sd in info["scripts"] for n in ARGLESS.get(sd, [])]
        if skipped:
            res["note"] = (res["note"] + "; " if res["note"] else "") + (
                "not run (need arguments, no usage line in the script): " + ", ".join(skipped))
    if not cmds:
        res["verdict"] = "SKIPPED"
        res["note"] = "no runnable numbered scripts"
        return res
    run, root = build_shadow(key, info, rc)
    t0 = time.time()
    failed = None
    env = dict(os.environ, PYTHONHASHSEED=rc.get("pythonhashseed", os.environ.get("PYTHONHASHSEED", "0")),
               MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")
    for c in cmds:
        remaining = timeout - (time.time() - t0)
        if remaining <= 0:
            failed = f"timeout before: {c}"
            break
        logf = run / f"log_{len(res['commands']):02d}.txt"
        with open(logf, "w") as lf:
            try:
                p = subprocess.run(shlex.split(c), cwd=root, stdout=lf, stderr=subprocess.STDOUT, timeout=remaining, env=env)
                ok = p.returncode == 0
            except subprocess.TimeoutExpired:
                ok = False
                failed = f"timeout after {timeout} s in: {c}"
        res["commands"].append({"cmd": c, "ok": ok, "log": str(logf.relative_to(KIT))})
        if verbose:
            print(f"  [{key}] {'ok ' if ok else 'ERR'} {c}", flush=True)
        if not ok:
            failed = failed or f"exit != 0: {c} (see {logf.relative_to(KIT)})"
            if not rc.get("continue_on_error"):
                break
    res["seconds"] = round(time.time() - t0, 1)
    rtol = rc.get("rtol", 1e-6)
    atol = rc.get("atol", 1e-12)
    ignore = rc.get("ignore", [])
    src = info["root"]
    for rd in set(info["results"]) | set(rc.get("extra_results", [])):
        cdir, fdir = src / rd, root / rd
        if not cdir.exists():
            continue
        for cf in sorted(cdir.rglob("*")):
            if cf.suffix not in (".json", ".jsonl") or not cf.is_file():
                continue
            rel = cf.relative_to(src).as_posix()
            if any(re.search(p, rel) for p in rc.get("exclude_files", [])):
                continue
            ff = fdir / cf.relative_to(cdir)
            if not ff.exists() or ff.is_symlink():
                res["files"][rel] = {"verdict": "NOT-PRODUCED"}
                continue
            res["files"][rel] = compare_file(cf, ff, rtol, atol, ignore)
    compared = {k: v for k, v in res["files"].items() if v["verdict"] != "NOT-PRODUCED"}
    if not res["files"]:
        res["verdict"] = "ERROR" if failed else "NO-REFERENCE"
        why = ("the source project never committed results for this round" if not info["results"] else
               "no committed results JSON for this round (outputs are images or text, or withheld; "
               "see kit_tools/excluded_summary.tsv)")
        res["note"] = (res["note"] + "; " if res["note"] else "") + why
    elif not compared:
        res["verdict"] = "ERROR" if failed else "NO-OUTPUT"
    elif any(v["verdict"] == "DIFF" for v in compared.values()):
        res["verdict"] = "DIFF"
    else:
        res["verdict"] = "MATCH" if not failed else "ERROR"
        if res["verdict"] == "MATCH" and all(v["verdict"] == "EXACT" for v in compared.values()):
            res["exact"] = True
    if failed:
        res["error"] = failed
        if failed.startswith("timeout") and res["verdict"] in ("ERROR", "MATCH", "NO-OUTPUT", "NO-REFERENCE"):
            res["verdict"] = "TIMEOUT"
        missing = missing_input(run) if not failed.startswith("timeout") else None
        if missing:
            res["verdict"] = "NEEDS-INPUT"
            res["error"] = f"missing input not in the kit: {missing}" + (
                " (listed in kit_tools/inputs.tsv: " + INPUTS.get(missing, "") + ")" if missing in INPUTS else "")
    if not keep:
        shutil.rmtree(root, ignore_errors=True)
    return res


def summarize(results):
    lines = ["| Round | Verdict | Files compared | Exact / within tol / differ | Not produced | Time (s) | Note |",
             "|---|---|---|---|---|---|---|"]
    for r in results:
        f = r["files"]
        comp = [v for v in f.values() if v["verdict"] != "NOT-PRODUCED"]
        ex = sum(v["verdict"] == "EXACT" for v in comp)
        tol = sum(v["verdict"] == "MATCH" for v in comp)
        dif = sum(v["verdict"] == "DIFF" for v in comp)
        np_ = sum(v["verdict"] == "NOT-PRODUCED" for v in f.values())
        note = r.get("error") or ""
        if r.get("note"):
            note = (r["note"] + ("; " + note if note else ""))
        lines.append(f"| {r['round']} | {r['verdict']} | {len(comp)} | {ex} / {tol} / {dif} | {np_} | {r.get('seconds', '')} | {note[:160]} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--round", nargs="+", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--fast", action="store_true", help="the CI subset (rounds.json fast)")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--timeout", type=int, default=None, help="seconds per round (default rounds.json or 3600)")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--report", default=str(WORK / "report.json"))
    a = ap.parse_args()
    conf = load_conf()
    rounds = discover()
    if a.list:
        for k in sorted(rounds, key=natural):
            rc = conf.get("rounds", {}).get(k, {})
            info = rounds[k]
            tag = "SKIP: " + rc["skip"] if rc.get("skip") else (rc.get("known_issue") or "")
            print(f"{k:8s} scripts={','.join(info['scripts'])} results={','.join(info['results']) or '-'} "
                  f"cmds={len(rc.get('commands') or default_commands(info))} {tag}")
        return 0
    keys = list(a.round)
    if a.smoke:
        keys += conf.get("smoke", [])
    if a.fast:
        keys += conf.get("fast", [])
    if a.all:
        keys = sorted(rounds, key=natural)
    if not keys:
        ap.print_help()
        return 2
    missing = [k for k in keys if k not in rounds]
    if missing:
        print("unknown round(s):", ", ".join(missing), file=sys.stderr)
        return 2
    WORK.mkdir(exist_ok=True)
    results = []
    for k in keys:
        rc = conf.get("rounds", {}).get(k, {})
        timeout = a.timeout or rc.get("timeout", conf.get("default_timeout", 3600))
        if not a.quiet:
            print(f"== round {k}", flush=True)
        r = run_round(k, rounds[k], conf, timeout, keep=a.keep, verbose=not a.quiet)
        results.append(r)
        Path(a.report).write_text(json.dumps(results, indent=1))   # written after every round
        if not a.quiet:
            print(f"   -> {r['verdict']}" + (f" ({r.get('error')})" if r.get("error") else ""), flush=True)
            for fn, v in r["files"].items():
                if v["verdict"] == "DIFF":
                    print(f"      DIFF {fn}: {v['n_diff']} values; " + "; ".join(v["examples"][:3]))
    Path(a.report).write_text(json.dumps(results, indent=1))
    print()
    print(summarize(results))
    counts = {}
    for r in results:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    print()
    print("verdicts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    bad = [r for r in results if r["verdict"] not in ("MATCH", "SKIPPED", "NEEDS-INPUT", "NO-REFERENCE")
           and not conf.get("rounds", {}).get(r["round"], {}).get("known_issue")]
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
