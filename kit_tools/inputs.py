#!/usr/bin/env python3
"""Inputs that the kit does not ship (licence or size), with the sha256 the published results were computed from.

    python3 kit_tools/inputs.py status                 # which inputs are present / verified / missing
    python3 kit_tools/inputs.py fetch [--group G ...]  # download inputs that have a public URL, verify sha256
    python3 kit_tools/inputs.py build                  # run the documented build commands (needs fetched raw inputs)
    python3 kit_tools/inputs.py copy --from DIR        # copy from a mirror laid out like research/ (e.g. a maintainer
                                                       # checkout or a backup), verify sha256
    python3 kit_tools/inputs.py record --source DIR    # maintainers: rebuild kit_tools/inputs.tsv from a source checkout

kit_tools/inputs.tsv columns: path (relative to research/), sha256, bytes, group, obtain, licence.
`obtain` is `url:<URL>`, `build:<command>` (run from research/), `bundled` (shipped under inputs/bundled/ at the
same path, copied into place by `fetch`), or `mirror` (no public source is known; the file is listed so that a
copy from any mirror can be verified; rounds that need it report NEEDS-INPUT). A sha256 mismatch after a fetch means the upstream
file changed since the published run; results built from it may then differ, and reproduce.py will show where.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
RESEARCH = KIT / "research"
TSV = KIT / "kit_tools" / "inputs.tsv"
UA = "Mozilla/5.0 (compatible; research-reproduction-fetch/1.0)"

# (path prefix, group, obtain, licence). First match wins. Order of build commands matters (see BUILD_ORDER).
RULES = [
    ("data10/raw/latinlibrary_caesar/", "latin-library", "build:python3 scripts10/fetch_raw10.py", "The Latin Library (no licence stated; public-domain work)"),
    ("data10/raw/wikisource_decameron/", "wikisource", "build:python3 scripts10/fetch_raw10.py", "Wikisource CC BY-SA 4.0"),
    ("data/corpora2.json", "derived", "build:python3 scripts2/10_build_corpora2.py", "derived (see DATA_LICENSES.md)"),
    ("data/bede_words.json", "derived", "build:python3 scripts/02_baseline_stats.py", "derived (see DATA_LICENSES.md)"),
    ("data10/full_texts10.json", "derived", "build:python3 scripts10/01_build_corpora10.py", "derived (see DATA_LICENSES.md)"),
    ("data10/corpora10.json", "derived", "build:python3 scripts10/01_build_corpora10.py", "derived (see DATA_LICENSES.md)"),
    ("data10/corpora10b.json", "derived", "build:python3 scripts10/02_build_corpora10b.py", "derived (see DATA_LICENSES.md)"),
    ("data20/genres20.json", "derived", "build:python3 scripts20/10_build_genres.py", "Wikisource CC BY-SA 4.0 / Latin Library derived"),
    ("data38/celsus_tokens.json", "derived", "build:python3 scripts38/381_build_celsus.py", "LacusCurtius (status per page)"),
    ("data/bede1.html", "latin-library", "url:https://www.thelatinlibrary.com/bede/{stem}.shtml", "The Latin Library (no licence stated; public-domain work)"),
    ("data/bede2.html", "latin-library", "url:https://www.thelatinlibrary.com/bede/{stem}.shtml", "The Latin Library (no licence stated; public-domain work)"),
    ("data/bede3.html", "latin-library", "url:https://www.thelatinlibrary.com/bede/{stem}.shtml", "The Latin Library (no licence stated; public-domain work)"),
    ("data/bede4.html", "latin-library", "url:https://www.thelatinlibrary.com/bede/{stem}.shtml", "The Latin Library (no licence stated; public-domain work)"),
    ("data/bede5.html", "latin-library", "url:https://www.thelatinlibrary.com/bede/{stem}.shtml", "The Latin Library (no licence stated; public-domain work)"),
    ("ledger/sources/voynich_nu_transliterations/index.html", "voynich-nu", "url:https://www.voynich.nu/transcr.html", "voynich.nu page (free use with acknowledgement)"),
    ("ledger/sources/voynich_nu_transliterations/v101", "voynich-nu", "url:https://www.voynich.nu/img/extra/{name}", "voynich.nu image (free use with acknowledgement)"),
    ("ledger/sources/voynich_nu_transliterations/FSG.txt", "voynich-nu", "mirror", "J. Reeds' 1994 FSG transcription; no longer at voynich.nu/data (verify any copy against the sha256)"),
    ("ledger/sources/voynich_nu_transliterations/", "voynich-nu", "url:https://www.voynich.nu/data/{name}", "voynich.nu transliteration files (CC0 per voynich.nu)"),
    ("data15/corpora/", "world-corpora", "build:python3 scripts15/150_fetch.py && python3 scripts15/151_build.py", "per source, see scripts15/world/sources.py"),
    ("data11/corpora/", "treebanks", "build:python3 scripts11/01_build_ud.py", "Universal Dependencies treebanks (per-treebank licences)"),
    ("data15/raw/americas_scans/", "ocr-text", "bundled", "project OCR of public-domain printed books (see data15/AMERICAS_SOURCES.md); CC BY 4.0"),
    ("results22/work/control_print/", "intermediate", "bundled", "project-made intermediate (git-ignored in the source); CC BY 4.0"),
    ("data11/raw/", "treebanks", "mirror", "Universal Dependencies treebank files from github.com/UniversalDependencies (per-treebank licences; verify any copy against the sha256)"),
    ("ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/gaskell_bowern_2022/data/meaningful/texts/", "third-party-code",
     "url:https://raw.githubusercontent.com/greshko/naibbe-cipher/5145f526b52741a6dca14201147f687e62c7162e/figure_utils/gaskell_bowern_2022/data/meaningful/texts/{qname}",
     "github.com/greshko/naibbe-cipher at commit 5145f52 (MIT); corpus texts compiled by Gaskell and Bowern (2022)"),
    ("ledger/sources/naibbe_2025_github/", "third-party-code", "mirror", "github.com/greshko/naibbe-cipher at commit 5145f52 (MIT); verify any copy against the sha256"),
    ("results17/cache/dark/", "intermediate", "build:python3 scripts17/171_measure.py", "derived from the Beinecke page images (needs the page images; see DATA_LICENSES.md)"),
    ("", "other", "mirror", "see DATA_LICENSES.md"),
]
RECORD_DIRS = ["data/bede", "data10/raw/latinlibrary_caesar", "data10/raw/wikisource_decameron", "data/corpora2.json",
               "data/bede_words.json", "data10/full_texts10.json", "data10/corpora10.json", "data10/corpora10b.json",
               "data20/genres20.json", "data38/celsus_tokens.json", "ledger/sources/voynich_nu_transliterations",
               "data15/corpora", "data11/corpora", "data20/raw", "data38/raw", "data62/raw", "data63/raw",
               "data63/units63.json", "data79/corpora", "data79/lines", "ledger/sources/herbals113",
               "ledger/sources/stolfi_pages", "ledger/sources/msi",
               "results22/work/control_print/transcription_auto.json", "data11/raw",
               "ledger/sources/naibbe_2025_github", "results17/cache/dark"] + [
               f"data15/raw/americas_scans/{b}/ocr" for b in ("catecismo_mexicano_1758", "doctrina_1584",
               "nahuatl_poetry_1887", "ollanta_1875", "popol_vuh_1861", "tercero_1585")]


def sha256f(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rule_for(path: str):
    for prefix, group, obtain, lic in RULES:
        if path.startswith(prefix):
            name = path.rsplit("/", 1)[-1]
            return group, obtain.format(name=name, stem=name.rsplit(".", 1)[0], qname=urllib.parse.quote(name)), lic
    raise AssertionError


def load():
    rows = []
    if TSV.exists():
        for ln in TSV.read_text().splitlines()[1:]:
            if ln.strip():
                p = ln.split("\t")
                rows.append(dict(path=p[0], sha256=p[1], bytes=int(p[2]), group=p[3], obtain=p[4], licence=p[5]))
    return rows


def record(source: Path):
    rows = []
    for d in RECORD_DIRS:
        base = source / d
        cands = [base] if base.is_file() else sorted(base.rglob("*")) if base.is_dir() else sorted(source.glob(d + "*"))
        for f in cands:
            if not f.is_file() or f.name.startswith("."):
                continue
            rel = f.relative_to(source).as_posix()
            if any(r[0] == rel for r in rows):
                continue
            g, o, lic = rule_for(rel)
            rows.append([rel, sha256f(f), str(f.stat().st_size), g, o, lic])
    TSV.write_text("path\tsha256\tbytes\tgroup\tobtain\tlicence\n" + "\n".join("\t".join(r) for r in rows) + "\n")
    print(f"inputs.tsv: {len(rows)} inputs recorded")


def status(rows, quiet=False):
    ok = bad = miss = 0
    for r in rows:
        p = RESEARCH / r["path"]
        if not p.exists():
            miss += 1
            st = "missing"
        elif sha256f(p) == r["sha256"]:
            ok += 1
            st = "ok"
        else:
            bad += 1
            st = "sha-differs"
        if not quiet and st != "ok":
            print(f"{st:12s} {r['path']}  ({r['obtain']})")
    print(f"inputs: {ok} verified, {bad} present but differ from the published run, {miss} missing (of {len(rows)})")
    return ok, bad, miss


def fetch(rows, groups):
    for r in rows:
        if not r["obtain"].startswith("url:") or (groups and r["group"] not in groups):
            continue
        p = RESEARCH / r["path"]
        if p.exists() and sha256f(p) == r["sha256"]:
            continue
        url = r["obtain"][4:]
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as resp:
                p.write_bytes(resp.read())
            time.sleep(1.0)
            ok = sha256f(p) == r["sha256"]
            print(f"{'ok  ' if ok else 'DIFF'} {r['path']} <- {url}")
        except Exception as e:  # report and continue
            print(f"FAIL {r['path']} <- {url}: {e}")


BUILD_ORDER = ["python3 scripts10/fetch_raw10.py", "python3 scripts/01_build_corpus.py",
               "python3 scripts/02_baseline_stats.py", "python3 scripts2/10_build_corpora2.py",
               "python3 scripts10/01_build_corpora10.py", "python3 scripts10/02_build_corpora10b.py"]


def _restore_tracked():
    """Build scripts also rewrite some committed files; put those back so the published record is unchanged."""
    try:
        out = subprocess.run(["git", "-C", str(KIT), "status", "--porcelain", "--", "research"],
                             capture_output=True, text=True, check=True).stdout
    except Exception:
        return []
    changed = [l[3:] for l in out.splitlines() if l[:2].strip() in ("M", "D")]
    if changed:
        subprocess.run(["git", "-C", str(KIT), "checkout", "--", *changed], check=False)
    return changed


def build(extra):
    failed = []
    for cmd in BUILD_ORDER + extra:
        print("+", cmd, flush=True)
        for part in cmd.split(" && "):
            r = subprocess.run(part.split(), cwd=RESEARCH)
            if r.returncode != 0:
                failed.append(part)
                print(f"  build step failed (continuing): {part}", flush=True)
                break
        restored = _restore_tracked()
        if restored:
            print(f"  restored {len(restored)} committed file(s) that the step rewrote", flush=True)
    if failed:
        print("build steps that failed:", *failed, sep="\n  ")
    return failed


def copy_bundled(rows):
    n = 0
    for r in rows:
        if r["obtain"] != "bundled":
            continue
        s, d = KIT / "inputs" / "bundled" / r["path"], RESEARCH / r["path"]
        if d.exists() and sha256f(d) == r["sha256"]:
            continue
        if s.is_file() and sha256f(s) == r["sha256"]:
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, d)
            n += 1
    if n:
        print(f"copied {n} bundled inputs into place")


def copy(rows, src: Path):
    n = 0
    for r in rows:
        s = src / r["path"]
        d = RESEARCH / r["path"]
        if d.exists() and sha256f(d) == r["sha256"]:
            continue
        if s.is_file() and sha256f(s) == r["sha256"]:
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, d)
            n += 1
    print(f"copied {n} verified inputs from mirror")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    f = sub.add_parser("fetch")
    f.add_argument("--group", nargs="*", default=[])
    b = sub.add_parser("build")
    b.add_argument("--with", dest="extra", nargs="*", default=[], help="extra build commands, e.g. the data15 world corpora")
    c = sub.add_parser("copy")
    c.add_argument("--from", dest="src", required=True, type=Path)
    r = sub.add_parser("record")
    r.add_argument("--source", required=True, type=Path)
    a = ap.parse_args()
    rows = load()
    if a.cmd == "record":
        record(a.source)
    elif a.cmd == "status":
        _, bad, miss = status(rows)
        return 1 if (bad or miss) else 0
    elif a.cmd == "fetch":
        copy_bundled(rows)
        fetch(rows, set(a.group))
        status(rows, quiet=True)
    elif a.cmd == "build":
        failed = build(a.extra)
        status(rows, quiet=True)
        return 1 if failed else 0
    elif a.cmd == "copy":
        copy(rows, a.src)
        status(rows, quiet=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
