#!/usr/bin/env python3
"""Re-export the research tree from the private source repository into this kit.

The kit's research/ directory is a filtered export of the source repository at one commit. Every kit file
keeps its source path under research/ (research/<source path>), so scripts that find the repo root from
their own location run unchanged. This script is the only way research/ should change.

    python3 kit_tools/sync_from_private.py export --source <path to source checkout> --commit <ref> [--out research]
    python3 kit_tools/sync_from_private.py record --source <checkout> --commit <ref> --path research/X --status REDACTED --reason "..."
    python3 kit_tools/sync_from_private.py manifest            # rebuild kit_tools/alignment.tsv only

export
  1. `git archive <commit>` of the source checkout into a temporary directory (the checkout is never
     modified; no branch is switched).
  2. Each file is classified (results, data, script, report, prereg, doc, other) and filtered by
     kit_tools/export_rules.json (exclusions with a reason: private material, licence, size).
     Paths that contain a withheld personal name are excluded and listed only by hash.
  3. Recorded redactions (kit_tools/redactions.tsv) are applied (REDACTED: owner quotes or names removed from a
     report, prereg, doc or script comment; ADAPTED: code path fixes only). Results and data files are
     never patched: they are copied byte-identical or excluded.
  4. Every resulting file is scanned with kit_tools/scan_private.py. A file with an unreviewed finding is
     held back (EXCLUDED, "held: scan") until a patch or an allowlist entry is recorded for it.
  5. kit_tools/alignment.tsv, kit_tools/public_paths.tsv and kit_tools/source_commit.txt are rewritten.

record
  After editing a file under research/ by hand (a redaction or path fix), store the difference from the
  source as a patch so later exports re-apply it. One reason per file; it is listed in alignment.tsv.

The script embeds no private paths or credentials; the source checkout is given on the command line.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
TOOLS = KIT / "kit_tools"
PATCH_INDEX = TOOLS / "redactions.tsv"
RULES = TOOLS / "export_rules.json"
ALIGN = TOOLS / "alignment.tsv"
PUBLIC_PATHS = TOOLS / "public_paths.tsv"
SRC_COMMIT = TOOLS / "source_commit.txt"
PUBLIC_BLOB = "https://github.com/deucebucket/voynich/blob/main/"

sys.path.insert(0, str(TOOLS))
import scan_private as SP  # noqa: E402


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def kind_of(path: str) -> str:
    name = path.rsplit("/", 1)[-1]
    top = path.split("/", 1)[0]
    in_rd = bool(re.match(r"(results|data)", top))
    if re.match(r"PREREG", name, re.I) and (name.endswith(".md") or not in_rd):
        return "prereg"
    if re.match(r"REPORT", name) and name.endswith(".md"):
        return "report"
    if in_rd and name.endswith(".md"):
        return "doc"  # README/notes inside results and data directories are documentation, reviewed like docs
    if re.match(r"results", top):
        return "results"
    if re.match(r"data", top):
        return "data"
    if name.endswith((".py", ".sh", ".rs", ".js", ".ts", ".toml")):
        return "script"
    if name.endswith((".md", ".txt", ".rst")):
        return "doc"
    return "other"


PATCHABLE = {"prereg", "report", "script", "doc", "other"}


def _private_rules_file() -> Path:
    named = os.environ.get("KIT_PRIVATE_EXPORT_RULES")
    if named:
        return Path(named)
    return SP._user_terms_file().with_name("export_rules.private.json")


def load_rules():
    """Public exclusion rules with the maintainer's private rules inserted at the marker row. The export refuses
    to run without the private rules file, because those rules keep private directories out of the kit."""
    r = json.loads(RULES.read_text())["exclude"]
    pf = _private_rules_file()
    if not pf.is_file():
        raise SystemExit(f"private export rules not found ({pf.name} in the maintainer configuration directory, or "
                         "KIT_PRIVATE_EXPORT_RULES); refusing to export")
    priv = json.loads(pf.read_text())["exclude"]
    out = []
    for x in r:
        out.extend(priv if "private_rules" in x else [x])
    if not any("private_rules" in x for x in r):
        out = priv + out
    return out


def manifest_exclusions(srcdir: Path):
    """Per-item licence rules driven by a manifest CSV in the source (e.g. crops whose licence is unverified)."""
    import csv
    out = {}
    for mr in json.loads(RULES.read_text()).get("manifest_rules", []):
        m = srcdir / mr["manifest"]
        if not m.exists():
            continue
        with open(m, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                path = mr["path_template"].format(**row)
                lic = row.get(mr["field"], "")
                if re.search(mr["deny_regex"], lic) or not re.search(mr["allow_regex"], lic):
                    out[path] = mr["reason"]
    return out


def match_rule(path: str, rules):
    for rule in rules:
        g = rule["glob"]
        if fnmatch.fnmatchcase(path, g) or (g.endswith("/") and path.startswith(g)):
            return rule["reason"]
    return None


def withheld_path(path: str) -> bool:
    return SP.private_term_hits(path) > 0


_WITHHELD_IDS: dict[str, int] = {}


def shown_path(path: str) -> str:
    """Paths that contain a private term are never written out; a running counter stands in for them."""
    if not withheld_path(path):
        return path
    return f"<withheld-path-{_WITHHELD_IDS.setdefault(path, len(_WITHHELD_IDS) + 1)}>"


import image_meta as IM  # noqa: E402

IMAGE_NOTE = "image metadata removed (EXIF/GPS/XMP/ICC/text); pixels verified identical"
NUMBERS_NOTE = "string values redacted (private term, local path, private link); every number verified identical"
STRING_ONLY_RULES = {"private-term", "home-path", "account-handle", "private-link", "session-path", "private-layout"}
REDACTABLE_EXT = (".json", ".jsonl", ".csv", ".tsv", ".txt", ".log", ".out", ".md", ".yaml", ".yml", ".svg")


def _unallowed(finds, allow):
    """Findings that remain after the reviewed allowlist. Line-hash rows never suppress a hard rule."""
    out = []
    for f in finds:
        if f[2] not in SP.HARD_RULES and ((f[0], f[2], SP.line_sha(f[4])) in allow or (f[0], f[2], "*") in allow):
            continue
        out.append(f)
    return out


def redact_strings(path: str, data: bytes):
    """Scrub a results/data text file; return the new bytes only if every number is unchanged."""
    if not path.endswith(REDACTABLE_EXT):
        return None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    import scrub
    new = scrub.scrub_text(text, ".json" if path.endswith((".json", ".jsonl")) else Path(path).suffix)
    if new == text:
        return None
    import check_numbers as CN
    return new.encode("utf-8") if CN.numbers_identical(path, data, new.encode("utf-8")) else None


_GRAMS = None


def grams_cache():
    return _GRAMS or {}


# ---------------------------------------------------------------- patches

IDX_COLS = ["path", "status", "reason", "source_commit", "source_sha256", "kit_sha256", "changed_lines"]


def load_patch_index():
    """Recorded redactions/adaptations. The kit file under research/ IS the redacted content; no source text is
    stored in the kit. On a later export with a changed source file, the old source is read from the source
    repository's history (source_commit) to carry the change over."""
    idx = {}
    if PATCH_INDEX.exists():
        for ln in PATCH_INDEX.read_text().splitlines()[1:]:
            if ln.strip():
                idx[ln.split("\t")[0]] = dict(zip(IDX_COLS, ln.split("\t")))
    return idx


def save_patch_index(idx):
    rows = ["\t".join(IDX_COLS)]
    for p in sorted(idx):
        rows.append("\t".join(str(idx[p].get(c, "")).replace("\t", " ") for c in IDX_COLS))
    PATCH_INDEX.parent.mkdir(parents=True, exist_ok=True)
    PATCH_INDEX.write_text("\n".join(rows) + "\n")


def changed_lines(src: str, dst: str) -> str:
    import difflib
    sm = difflib.SequenceMatcher(None, src.splitlines(), dst.splitlines(), autojunk=False)
    spans = [f"{j1 + 1}-{j2}" if j2 - j1 > 1 else f"{j1 + 1}" for tag, i1, i2, j1, j2 in sm.get_opcodes()
             if tag != "equal" and j2 > j1]
    s = ",".join(spans)
    return s if len(s) < 300 else s[:300] + ",..."


def make_patch(src: str, dst: str, path: str) -> str:
    import difflib
    a = src.splitlines(keepends=True)
    b = dst.splitlines(keepends=True)
    return "".join(difflib.unified_diff(a, b, "a/" + path, "b/" + path, n=2))


HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def apply_patch(src: str, patch: str) -> str | None:
    """Apply a unified diff to src. Context must match exactly (searching +-200 lines). None on failure."""
    lines = src.splitlines(keepends=True)
    plines = patch.splitlines(keepends=True)
    out, pos, i = [], 0, 0
    while i < len(plines) and not plines[i].startswith("@@"):
        i += 1
    while i < len(plines):
        m = HUNK.match(plines[i])
        if not m:
            return None
        start = int(m.group(1)) - 1 if m.group(2) != "0" else int(m.group(1))
        i += 1
        old, new = [], []
        while i < len(plines) and not plines[i].startswith("@@"):
            ln = plines[i]
            if ln.startswith("\\"):
                i += 1
                continue
            tag, body = ln[:1], ln[1:]
            if tag in (" ", "-"):
                old.append(body)
            if tag in (" ", "+"):
                new.append(body)
            i += 1
        found = None
        for off in sorted(range(-200, 201), key=abs):
            s = start + off
            if s < pos or s + len(old) > len(lines):
                continue
            if lines[s:s + len(old)] == old:
                found = s
                break
        if found is None:
            return None
        out.extend(lines[pos:found])
        out.extend(new)
        pos = found + len(old)
    out.extend(lines[pos:])
    return "".join(out)


# ---------------------------------------------------------------- source access

def archive(source: Path, commit: str, dest: Path) -> str:
    sha = subprocess.run(["git", "-C", str(source), "rev-parse", commit], check=True,
                         capture_output=True, text=True).stdout.strip()
    proc = subprocess.run(["git", "-C", str(source), "archive", "--format=tar", sha], check=True, capture_output=True)
    with tarfile.open(fileobj=io.BytesIO(proc.stdout)) as t:
        t.extractall(dest, filter="data")
    return sha


def git_show(source: Path, commit: str, path: str):
    p = subprocess.run(["git", "-C", str(source), "show", f"{commit}:{path}"], capture_output=True)
    return p.stdout if p.returncode == 0 else None


def walk(root: Path):
    for p in sorted(root.rglob("*")):
        if p.is_file() and not p.is_symlink():
            yield p.relative_to(root).as_posix(), p


# ---------------------------------------------------------------- ledger coverage

def provenance_paths(srcdir: Path):
    """Paths cited by the public ledger's Provenance and Evidence sheets (markdown export in the source)."""
    md = srcdir / "docs" / "ledger" / "VOYNICH_EVIDENCE_LEDGER.md"
    cited = {}
    if not md.exists():
        return cited
    sec = None
    header = None
    for ln in md.read_text(errors="replace").splitlines():
        if ln.startswith("## "):
            sec, header = ln[3:].strip(), None
            continue
        if not ln.startswith("|") or sec is None:
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split(" | ")]
        if header is None:
            header = cells
            continue
        if set(ln) <= set("|-: "):
            continue
        row = dict(zip(header, cells))
        doc = row.get("Document") or row.get("Source report path") or ""
        for col in ("Source report path", "Scripts directory", "Results directories", "Source", "Report path", "Source path"):
            v = row.get(col, "")
            for part in re.split(r"[;,]\s*|\s+", v):
                part = part.strip("`/ ")
                if not part or " " in part or part.startswith("http"):
                    continue
                if re.match(r"^(REPORT|PREREG|scripts|results|data|docs|hypotheses|review|audit|ledger)[\w./-]*$", part):
                    cited.setdefault(part, set()).add(f"{sec}:{doc[:40]}")
    return cited


# ---------------------------------------------------------------- echo check (redacted text reappearing elsewhere)

ECHO_N = 5
_WRX = re.compile(r"[a-z0-9']+")


def _grams(text: str, n: int = ECHO_N):
    w = _WRX.findall(text.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def removed_grams(old_src: str, kit: str):
    """Word 5-grams present in the removed/replaced source segments and absent from the redacted file."""
    import difflib
    a, b = old_src.splitlines(), kit.splitlines()
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    removed = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("replace", "delete"):
            removed.append("\n".join(a[i1:i2]))
    g = set()
    for seg in removed:
        g |= _grams(seg)
    return {x for x in g - _grams(kit) if _distinctive(x)}


_STOP = set("the a an of in on to for and or but is are was were be by with as at from that this it its "
            "not no if then than so we he his she her they them their there which who what when where".split())


def _distinctive(gram: str) -> bool:
    """Drop word sequences that are common English or unit/glyph strings (e.g. EVA letter runs)."""
    w = gram.split()
    return sum(t in _STOP for t in w) <= 2 and sum(len(t) <= 2 for t in w) <= 2


def echo_grams(source: Path, pidx, kit_contents):
    grams = {}
    for path, e in pidx.items():
        if e.get("status") != "REDACTED":
            continue
        old = git_show(source, e["source_commit"], path)
        cur = kit_contents.get(path)
        if old is None or cur is None:
            continue
        for g in removed_grams(old.decode("utf-8", "replace"), cur.decode("utf-8", "replace")):
            grams.setdefault(g, set()).add(path)
    return grams


def echo_hits(data: bytes, grams) -> int:
    if not grams or b"\x00" in data[:4096]:
        return 0
    try:
        t = data.decode("utf-8")
    except UnicodeDecodeError:
        return 0
    n = len(_grams(t) & grams.keys())
    return n if n >= 2 else 0  # a single shared 5-word sequence is usually coincidence

# ---------------------------------------------------------------- export

def export(source: Path, commit: str, out: Path, dry: bool = False, stage: bool = False):
    rules = load_rules()
    pidx = load_patch_index()
    prev_kit = {p: (out / p).read_bytes() for p in pidx if (out / p).is_file()}
    reapplied = False
    allow = SP.load_allowlist(TOOLS / "scan_allowlist.tsv")
    rows = []
    with tempfile.TemporaryDirectory() as td:
        srcdir = Path(td) / "src"
        srcdir.mkdir()
        sha = archive(source, commit, srcdir)
        staged = Path(td) / "out"
        staged.mkdir()
        mexcl = manifest_exclusions(srcdir)
        global _GRAMS
        _GRAMS = echo_grams(source, pidx, {p: v for p, v in prev_kit.items()})
        for path, p in walk(srcdir):
            data = p.read_bytes()
            ssha = sha256(data)
            k = kind_of(path)
            base = dict(source_path=shown_path(path), source_sha256=ssha, kind=k)
            if withheld_path(path):
                rows.append(dict(base, kit_path="", kit_sha256="", status="EXCLUDED",
                                 note="path contains a withheld personal name"))
                continue
            reason = match_rule(path, rules) or mexcl.get(path)
            if reason:
                rows.append(dict(base, kit_path="", kit_sha256="", status="EXCLUDED", note=reason))
                continue
            status, note = "IDENTICAL", ""
            if path in pidx:
                e = pidx[path]
                if k not in PATCHABLE:
                    import check_numbers as CN
                    cur0 = prev_kit.get(path)
                    if cur0 is None or not CN.numbers_identical(path, data, cur0):
                        rows.append(dict(base, kit_path="", kit_sha256="", status="EXCLUDED",
                                         note="held: recorded results/data redaction changes a number"))
                        continue
                cur = prev_kit.get(path)
                if cur is None or sha256(cur) != e["kit_sha256"]:
                    rows.append(dict(base, kit_path="", kit_sha256="", status="EXCLUDED",
                                     note="held: recorded redaction missing or kit file changed outside `record`"))
                    continue
                if ssha == e["source_sha256"]:
                    data = cur
                    status, note = e["status"], e["reason"]
                else:
                    old_src = git_show(source, e["source_commit"], path)
                    new = None
                    if old_src is not None:
                        new = apply_patch(data.decode("utf-8"), make_patch(old_src.decode("utf-8"), cur.decode("utf-8"), path))
                    if new is None:
                        rows.append(dict(base, kit_path="", kit_sha256="", status="EXCLUDED",
                                         note="held: source changed and the recorded redaction no longer applies; re-review"))
                        continue
                    data = new.encode("utf-8")
                    status, note = e["status"], e["reason"] + " (carried over to a changed source; re-review)"
                    e.update(source_commit=sha, source_sha256=ssha, kit_sha256=sha256(data),
                             changed_lines=changed_lines(p.read_text(errors="replace"), new))
                    reapplied = True
                note = (note + f" [lines {e['changed_lines']}]") if e.get("changed_lines") else note
            kitrel = "research/" + path
            # 1. images: remove metadata (EXIF/GPS/XMP/ICC/text); pixels must decode identically
            try:
                stripped = IM.strip(data) if data[:3] in (b"\x89PN", b"\xff\xd8\xff") else data
            except ValueError:
                stripped = data  # malformed image: left as is; the scanner's image rules decide
            if stripped != data:
                if not IM.pixels_equal(data, stripped):
                    rows.append(dict(base, kit_path="", kit_sha256="", status="EXCLUDED",
                                     note="held: image metadata could not be removed losslessly"))
                    continue
                data = stripped
                if status == "IDENTICAL":
                    status, note = "ADAPTED", IMAGE_NOTE
            finds = _unallowed(SP.scan_bytes(kitrel, data), allow)
            # 2. results/data held only by hard identity rules (name, path, handle, link): redact string values only,
            #    numbers verified identical by parsing both versions
            if finds and k in ("results", "data") and {f[2] for f in finds} <= STRING_ONLY_RULES:
                red = redact_strings(path, data)
                if red is not None and not _unallowed(SP.scan_bytes(kitrel, red), allow) and not echo_hits(red, grams_cache()):
                    data, finds = red, []
                    status, note = "REDACTED", NUMBERS_NOTE
            if finds:
                rules_hit = sorted({f[2] for f in finds})
                if not stage or k in ("results", "data"):
                    rows.append(dict(base, kit_path="", kit_sha256="", status="EXCLUDED",
                                     note="held: private-info scan (" + ",".join(rules_hit) + ")"))
                    continue
                status, note = "PENDING-REVIEW", "scan: " + ",".join(rules_hit)
            dst = staged / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            rows.append(dict(base, kit_path=kitrel, kit_sha256=sha256(data), status=status, note=note))
        # Echo check: text removed by a recorded redaction must not reappear in any other exported file.
        kit_now = {r["source_path"]: (staged / r["source_path"]).read_bytes() for r in rows
                   if r["status"] in ("REDACTED",) and (staged / r["source_path"]).exists()}
        grams = echo_grams(source, pidx, kit_now)
        echo_allow = {e["path"] for e in json.loads(RULES.read_text()).get("echo_allow", [])}
        for r in rows:
            if not r["kit_path"] or r["status"] == "REDACTED" or r["source_path"] in echo_allow:
                continue
            f = staged / r["source_path"]
            n = echo_hits(f.read_bytes(), grams)
            if n:
                f.unlink()
                hold_text = r["kind"] not in ("results", "data") and stage
                r.update(kit_path="" if not hold_text else r["kit_path"], kit_sha256="" if not hold_text else r["kit_sha256"],
                         status="PENDING-REVIEW" if hold_text else "EXCLUDED",
                         note=f"held: contains {n} word sequences of a redacted owner quotation (echo check)")
                if hold_text:
                    f.write_bytes((source and git_show(source, sha, r["source_path"])) or b"")
        cited = provenance_paths(srcdir)
        if dry:
            return sha, rows, cited
        # Update research/ in place: write only files whose bytes changed, remove files a previous export wrote
        # that are no longer exported, and keep locally generated, git-ignored inputs (e.g. data10/corpora10.json).
        new_paths = {r["source_path"] for r in rows if r["kit_path"]}
        if out.exists() and RESEARCH_ROWS.exists():
            for ln in RESEARCH_ROWS.read_text().splitlines()[1:]:
                kp = ln.split("\t", 1)[0]
                if kp.startswith("research/") and kp[len("research/"):] not in new_paths:
                    f = out / kp[len("research/"):]
                    if f.is_file():
                        f.unlink()
        elif out.exists():
            shutil.rmtree(out)
        for rel in sorted(new_paths):
            src_f, dst = staged / rel, out / rel
            data = src_f.read_bytes()
            if dst.is_file() and dst.read_bytes() == data:
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
        for d in sorted((p for p in out.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
            if not any(d.iterdir()):
                d.rmdir()
    SRC_COMMIT.write_text(sha + "\n")
    if reapplied:
        save_patch_index(pidx)
    write_research_rows(rows, sha)
    write_public_paths(cited, rows)
    write_manifest()
    return sha, rows, cited


RESEARCH_ROWS = TOOLS / "research_export.tsv"
COLS = ["kit_path", "source_path", "source_commit", "source_sha256", "kit_sha256", "status", "kind", "note"]


EXCLUDED_SUMMARY = TOOLS / "excluded_summary.tsv"


def _category(note: str) -> str:
    if note.startswith("held: private-info scan"):
        return "privacy: held by the private-information scan"
    if "echo check" in note:
        return "privacy: contains text of a redacted owner quotation"
    if note.startswith("path contains"):
        return "privacy: path contains a private term"
    if note.startswith("held:"):
        return "held for review"
    return note.split(" (")[0]


def write_research_rows(rows, sha):
    """Shipped files only (one row each). Excluded source files are not listed by name or hash; their counts
    by category go to excluded_summary.tsv."""
    lines = ["\t".join(COLS)]
    for r in sorted((r for r in rows if r["kit_path"]), key=lambda r: r["source_path"]):
        r = dict(r, source_commit=sha[:12])
        lines.append("\t".join(str(r.get(c, "")).replace("\t", " ") for c in COLS))
    RESEARCH_ROWS.write_text("\n".join(lines) + "\n")
    from collections import Counter
    cnt = Counter((r["kind"], _category(r["note"])) for r in rows if r["status"] == "EXCLUDED")
    out = ["kind\treason\tfiles"] + [f"{k}\t{c}\t{n}" for (k, c), n in sorted(cnt.items())]
    EXCLUDED_SUMMARY.write_text("\n".join(out) + "\n")


def write_public_paths(cited, rows):
    present = {}
    excluded = {}
    for r in rows:
        sp = r["source_path"]
        if r["status"] == "EXCLUDED":
            excluded[sp] = r["note"]
        else:
            present[sp] = r["kit_path"]
    lines = ["private_path\tpublic_path\tpublic_url\tstatus\tcited_by"]
    for p in sorted(cited):
        by = "; ".join(sorted(cited[p]))[:200]
        shown = shown_path(p)
        if p in present:
            lines.append(f"{shown}\t{present[p]}\t{PUBLIC_BLOB}{present[p]}\tpresent\t{by}")
        elif any(k.startswith(p + "/") for k in present):
            n = sum(1 for k in present if k.startswith(p + "/"))
            ne = sum(1 for k in excluded if k.startswith(p + "/"))
            st = "present" if not ne else f"present ({n} files; {ne} excluded, see alignment.tsv)"
            lines.append(f"{shown}\tresearch/{p}/\t{PUBLIC_BLOB.replace('/blob/', '/tree/')}research/{p}\t{st}\t{by}")
        elif p in excluded:
            lines.append(f"{shown}\t\t\texcluded: {excluded[p]}\t{by}")
        elif any(k.startswith(p + "/") for k in excluded):
            lines.append(f"{shown}\t\t\texcluded: all files of this directory (see alignment.tsv)\t{by}")
        else:
            lines.append(f"{shown}\t\t\tnot in source at this commit\t{by}")
    PUBLIC_PATHS.write_text("\n".join(lines) + "\n")


def write_manifest():
    """alignment.tsv = research export rows + every kit-only file (as git sees them: ignored files excluded)."""
    rows = []
    src_commit = SRC_COMMIT.read_text().strip()[:12] if SRC_COMMIT.exists() else ""
    research = {}
    if RESEARCH_ROWS.exists():
        for ln in RESEARCH_ROWS.read_text().splitlines()[1:]:
            r = dict(zip(COLS, ln.split("\t")))
            rows.append(r)
            if r["kit_path"]:
                research[r["kit_path"]] = r
    listed = subprocess.run(["git", "-C", str(KIT), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                            capture_output=True, check=True).stdout.decode().split("\0")
    for rel in sorted(f for f in listed if f):
        p = KIT / rel
        if not p.is_file():
            continue
        if rel.startswith("research/") and not rel.endswith("/BEINECKE_ATTRIBUTION.md"):
            continue  # research/ rows come from the export, except the kit's attribution notes
        if rel in ("kit_tools/alignment.tsv",) or rel.startswith(".reproduce/"):
            continue
        h = sha256(p.read_bytes())
        rows.append(dict(kit_path=rel, source_path="", source_commit="", source_sha256="", kit_sha256=h,
                         status="KIT-ONLY", kind="kit", note=""))
    lines = ["\t".join(COLS)] + ["\t".join(str(r.get(c, "")) for c in COLS) for r in rows]
    ALIGN.write_text("\n".join(lines) + "\n")
    return rows


def record(source: Path, commit: str, path: str, status: str, reason: str):
    assert status in ("REDACTED", "ADAPTED")
    path = path[len("research/"):] if path.startswith("research/") else path
    sha = subprocess.run(["git", "-C", str(source), "rev-parse", commit], check=True, capture_output=True, text=True).stdout.strip()
    src = git_show(source, sha, path)
    if src is None:
        sys.exit(f"{path}: not in source at {sha[:12]}")
    kit = (KIT / "research" / path).read_bytes()
    if kind_of(path) not in PATCHABLE:
        import check_numbers as CN
        if status != "REDACTED" or not CN.numbers_identical(path, src, kit):
            sys.exit(f"refusing: {path} is a {kind_of(path)} file; it may only be REDACTED with every number identical")
    if src == kit:
        print(f"{path}: identical to source; nothing to record")
        return
    idx = load_patch_index()
    idx[path] = dict(path=path, status=status, reason=reason.replace("\t", " "), source_commit=sha,
                     source_sha256=sha256(src), kit_sha256=sha256(kit),
                     changed_lines=changed_lines(src.decode("utf-8", "replace"), kit.decode("utf-8", "replace")))
    save_patch_index(idx)
    print(f"recorded {status}: {path} (lines {idx[path]['changed_lines']})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export")
    e.add_argument("--source", required=True, type=Path)
    e.add_argument("--commit", default="origin/main")
    e.add_argument("--out", type=Path, default=KIT / "research")
    e.add_argument("--dry-run", action="store_true")
    e.add_argument("--stage", action="store_true", help="working mode: write text files that fail the scan (status PENDING-REVIEW) so they can be redacted; results/data are still held. Never publish a staged export.")
    r = sub.add_parser("record")
    r.add_argument("--source", required=True, type=Path)
    r.add_argument("--commit", default=None, help="defaults to kit_tools/source_commit.txt")
    r.add_argument("--path", required=True, nargs="+")
    r.add_argument("--status", required=True, choices=["REDACTED", "ADAPTED"])
    r.add_argument("--reason", required=True)
    sub.add_parser("manifest")
    sub.add_parser("refresh", help="update research_export.tsv rows for redactions recorded since the last export")
    a = ap.parse_args()
    if a.cmd == "export":
        sha, rows, cited = export(a.source, a.commit, a.out, a.dry_run, a.stage)
        from collections import Counter
        c = Counter(r["status"] for r in rows)
        print(f"source commit {sha[:12]}: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
        held = [r for r in rows if r["note"].startswith("held")]
        print(f"held back for review: {len(held)}")
    elif a.cmd == "record":
        commit = a.commit or SRC_COMMIT.read_text().strip()
        for p in a.path:
            record(a.source, commit, p, a.status, a.reason)
    elif a.cmd == "refresh":
        idx = load_patch_index()
        lines = RESEARCH_ROWS.read_text().splitlines()
        out, n = [lines[0]], 0
        for ln in lines[1:]:
            r = dict(zip(COLS, ln.split("\t")))
            key = r["kit_path"][len("research/"):]
            if key in idx and (KIT / r["kit_path"]).is_file():
                e = idx[key]
                h = sha256((KIT / r["kit_path"]).read_bytes())
                if h != r["kit_sha256"] and h == e["kit_sha256"]:
                    r.update(status=e["status"], kit_sha256=h,
                             note=e["reason"] + (f" [lines {e['changed_lines']}]" if e.get("changed_lines") else ""))
                    n += 1
            out.append("\t".join(str(r.get(c, "")) for c in COLS))
        RESEARCH_ROWS.write_text("\n".join(out) + "\n")
        print(f"refreshed {n} rows")
    else:
        rows = write_manifest()
        print(f"alignment.tsv: {len(rows)} rows")


if __name__ == "__main__":
    main()
