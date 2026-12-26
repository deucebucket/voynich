#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Hypothesis Tournament scoreboard (phase 1).

Reads hypotheses/registry/*.yaml and hypotheses/constraints/*.yaml and writes
hypotheses/SCOREBOARD.md, hypotheses/constraint_matrix.json and (when a wiki/ working copy
exists) wiki/Hypothesis-Scoreboard.md. Pure stdlib; uses PyYAML when installed, otherwise a tiny
parser for the restricted YAML subset the registry files use (JSON-quoted scalars, block
lists, one nested `gates:` map).  `--mini` forces the fallback parser.

Design: docs/superpowers/specs/2026-11-18-hypothesis-tournament-design.md
"""
import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "hypotheses" / "registry"
CONSTRAINTS = ROOT / "hypotheses" / "constraints"
OUT_JSON = ROOT / "hypotheses" / "constraint_matrix.json"
OUT_LOCAL = ROOT / "hypotheses" / "SCOREBOARD.md"
OUT_WIKI = ROOT / "wiki" / "Hypothesis-Scoreboard.md"
CONVERGENCE = ROOT / "hypotheses" / "convergence.md"
GH = "https://github.com/the project's working repository"
NOT_RUN = ("untested", "unstated")
STRENGTHS = ("robust", "consistent", "exploratory")
RELATIONS = ("predicts", "compatible", "contradicts", "silent", "unknown")
SYMBOL = {"predicts": "+", "compatible": "~", "contradicts": "X", "silent": ".", "unknown": "?"}
LEG = "x"  # contradicts one leg of a multi-part contender
DECISIVE = ("robust", "consistent")  # exploratory constraints never eliminate a contender
GROUPS = [
    ("consistent", "Consistent / robust",
     "Voynich shows the signature beyond its own-shuffle nulls (G4). Nothing here is proven; 'robust' needs G5 and none has it in full."),
    ("rejected", "Rejected",
     "The pre-fixed test failed, worded as narrowly as the test. Not a refutation of anything broader."),
    ("blind", "Blind",
     "The method failed its own positive control, so it cannot judge the idea. Not refuted."),
    ("untested", "Untested",
     "No decisive test has been run (stated or unstated; some have partial context noted in the evidence)."),
]


# ---------------------------------------------------------------- loading
def mini_yaml(text):
    """Parse the registry subset: `key: json`, `key:` + `  - json` items, nested maps."""
    lines = [(len(r) - len(r.lstrip()), r.strip()) for r in text.splitlines()
             if r.strip() and not r.lstrip().startswith("#")]
    root = {}
    stack = [(-1, root)]
    for i, (ind, s) in enumerate(lines):
        while stack[-1][0] >= ind:
            stack.pop()
        parent = stack[-1][1]
        if s.startswith("- "):
            parent.append(json.loads(s[2:]))
            continue
        key, _, val = s.partition(":")
        val = val.strip()
        if val:
            parent[key] = json.loads(val)
        else:
            nxt = lines[i + 1] if i + 1 < len(lines) else (0, "")
            child = [] if nxt[1].startswith("- ") and nxt[0] > ind else {}
            parent[key] = child
            stack.append((ind, child))
    return root


def load_yaml(path, force_mini=False):
    text = path.read_text()
    if not force_mini:
        try:
            import yaml
            return yaml.safe_load(text)
        except ImportError:
            pass
    return mini_yaml(text)


def load_registry(force_mini=False):
    items = [load_yaml(p, force_mini) for p in sorted(REGISTRY.glob("*.yaml"))]
    for c in items:
        for key in ("owner_words", "owner_sources", "issues", "predictions",
                    "positive_controls", "nulls"):
            c[key] = c.get(key) or []
        missing = [g for g in ("G1", "G2", "G3", "G4", "G5") if g not in c["gates"]]
        if missing:
            raise SystemExit(f"{c['id']}: missing gates {missing}")
    return items


def load_constraints(force_mini=False):
    items = [load_yaml(p, force_mini) for p in sorted(CONSTRAINTS.glob("*.yaml"))]
    for k in items:
        k["cells"] = k.get("cells") or []
        k["evidence"] = k.get("evidence") or []
        k["caveats"] = k.get("caveats") or []
        if k["strength"] not in STRENGTHS:
            raise SystemExit(f"{k['id']}: strength must be one of {STRENGTHS}")
        for e in k["cells"]:
            if e["r"] not in RELATIONS:
                raise SystemExit(f"{k['id']}: bad relation {e['r']!r} for {e['c']}")
    return sorted(items, key=lambda k: k["code"])


# ---------------------------------------------------------------- scoring
def status(c, gate):
    return c["gates"][gate]["status"]


def classify(c):
    if status(c, "G4") == "consistent":
        return "consistent"
    if status(c, "G4") == "rejected":
        return "rejected"
    if status(c, "G2") == "blind":
        return "blind"
    return "untested"


def best_gate(c):
    """Highest gate with a result, e.g. (4, 'G4 rejected'); (0, 'G0 unstated') if none."""
    best = (0, "G0 unstated")
    for n in range(1, 6):
        st = status(c, f"G{n}")
        if st not in NOT_RUN:
            best = (n, f"G{n} {st}")
    if best[0] == 1 and status(c, "G1") == "stated":
        best = (1, "G1 stated")
    return best


def evidence_paths(c):
    seen = []
    for g in ("G1", "G2", "G3", "G4", "G5"):
        for m in re.findall(r"[A-Za-z0-9_./-]+\.(?:md|json|py)\b", c["gates"][g]["evidence"]):
            if (ROOT / m).is_file() and m not in seen:
                seen.append(m)
    return seen


# ---------------------------------------------------------------- rendering
def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def link_path(path, wiki):
    url = f"{GH}/blob/main/{path}" if wiki else f"../{path}"
    return f"[{Path(path).name}]({url})"


def row(c, wiki):
    issues = ", ".join(f"[#{n}]({GH}/issues/{n})" for n in c["issues"]) or "none"
    tag = " (Owner)" if c["owner_words"] else ""
    ev = ", ".join(link_path(p, wiki) for p in evidence_paths(c)) or "none"
    return (f"| **{cell(c['title'])}**{tag}<br>`{c['id']}` | {c['family']} | {best_gate(c)[1]} "
            f"| {cell(c['verdict'])} | {issues} | {ev} |")


# ---------------------------------------------------------------- constraint matrix
def build_matrix(items, constraints):
    """cells[contender_id][code] = {r, why, scope}; unlisted pairs are `unknown`."""
    ids = {c["id"] for c in items}
    cells = {c["id"]: {} for c in items}
    for k in constraints:
        for e in k["cells"]:
            if e["c"] not in ids:
                raise SystemExit(f"{k['id']}: cell for unknown contender {e['c']}")
            cells[e["c"]][k["code"]] = {"r": e["r"], "why": e.get("why") or "", "scope": e.get("scope")}
    for c in items:
        for k in constraints:
            cells[c["id"]].setdefault(k["code"], {"r": "unknown", "why": "", "scope": None})
    return cells


def tally(c, cells, constraints, strengths=None):
    """Counts of relations for one contender; `x` counts leg-only contradictions."""
    t = {"predicts": 0, "compatible": 0, "contradicts": 0, "contradicts_leg": 0, "silent": 0, "unknown": 0}
    for k in constraints:
        if strengths and k["strength"] not in strengths:
            continue
        e = cells[c["id"]][k["code"]]
        if e["r"] == "contradicts" and e["scope"] == "leg":
            t["contradicts_leg"] += 1
        else:
            t[e["r"]] += 1
    return t


def standing(items, cells, constraints):
    """Not rejected at G4 and no full contradiction against a robust or consistent constraint."""
    rows = []
    for c in items:
        full = [k["code"] for k in constraints if k["strength"] in DECISIVE
                and cells[c["id"]][k["code"]]["r"] == "contradicts" and cells[c["id"]][k["code"]]["scope"] != "leg"]
        t = tally(c, cells, constraints, DECISIVE)
        rows.append({"id": c["id"], "title": c["title"], "family": c["family"], "class": classify(c),
                     "descriptive": classify(c) == "consistent", "contradicted_by": full, "tally": t,
                     "standing": classify(c) != "rejected" and not full})
    return rows


def matrix_json(items, constraints, cells, stand):
    by_id = {r["id"]: r for r in stand}
    return {
        "generated": str(datetime.date.today()),
        "symbols": {**SYMBOL, "contradicts_leg": LEG},
        "constraints": [{"code": k["code"], "id": k["id"], "title": k["title"], "strength": k["strength"],
                         "kind": k["kind"], "statement": k["statement"], "evidence": k["evidence"],
                         "caveats": k["caveats"]} for k in constraints],
        "contenders": [{"id": c["id"], "title": c["title"], "family": c["family"], "class": classify(c),
                        "best_gate": best_gate(c)[1], "standing": by_id[c["id"]]["standing"],
                        "contradicted_by": by_id[c["id"]]["contradicted_by"], "tally": by_id[c["id"]]["tally"],
                        "cells": cells[c["id"]]} for c in items],
        "none_of_the_above": "An explanation not in the registry is always possible; it cannot be contradicted by any cell here.",
    }


MATRIX_INTRO = """## Constraint matrix: cornering by the combined results

Each **constraint** is one established finding (a result at G4 consistent or robust, or a clear narrow rejection that rules out a class), kept in `hypotheses/constraints/*.yaml` with its evidence path and caveats. Every contender is crossed with every constraint:

| Symbol | Meaning |
|---|---|
| `+` | predicts: the contender's own registered signature or mechanism says this should be seen |
| `~` | compatible: allowed by the contender, not required |
| `X` | contradicts: the contender's own registered prediction fails against this constraint |
| `x` | contradicts one leg of a multi-part contender only; the other legs are not touched |
| `.` | silent: the contender says nothing about this (a different level of claim, or no signatures stated) |
| `?` | unknown: not determined by the registry text. This is the default, and most cells are `?` |

Strength: **R** robust (replicated on a second corpus version, transcription variant or section, controls pass), **C** consistent (controls and nulls pass, one run), **E** exploratory (small n, a control narrowly missed, or one sample). Only R and C constraints eliminate; E constraints are shown but never count against a contender.

Read this carefully:
- **The tests are not independent.** Several constraints come from one battery, one transliteration or one set of nulls, so counting `+` and `X` over-counts the evidence.
- **"Standing" is not "true".** It means only that none of the registered tests has contradicted the contender. A contender that is silent or unknown everywhere stands trivially. Contenders whose own signature is a constraint (the descriptive signatures) predict it by definition and prove nothing beyond it.
- **A cell is filled only where the contender's own registry signatures or family logic clearly decide it.** Cells were not invented to make a contender look better or worse; everything else is `?`.
- **An unlisted explanation is always possible.** The row "none of the above" is kept explicitly; no cell here can contradict it.
"""


def render_matrix(items, constraints, cells, stand, wiki):
    n_cells = len(items) * len(constraints)
    rel_counts = {r: 0 for r in RELATIONS}
    legs = 0
    for c in items:
        for k in constraints:
            e = cells[c["id"]][k["code"]]
            rel_counts[e["r"]] += 1
            legs += e["r"] == "contradicts" and e["scope"] == "leg"
    out = ["## Constraint ledger", "", MATRIX_INTRO,
           f"{len(constraints)} constraints ({sum(k['strength'] == 'robust' for k in constraints)} robust, "
           f"{sum(k['strength'] == 'consistent' for k in constraints)} consistent, "
           f"{sum(k['strength'] == 'exploratory' for k in constraints)} exploratory) x {len(items)} contenders = {n_cells} cells: "
           + ", ".join(f"{rel_counts[r]} {r}" for r in RELATIONS) + f" ({legs} of the contradicts are leg-only).", "",
           "### Constraints", "", "| Code | Constraint | Strength | Kind | Evidence |", "|---|---|---|---|---|"]
    for k in constraints:
        ev = ", ".join(link_path(e, wiki) for e in k["evidence"])
        out.append(f"| **{k['code']}** | {cell(k['title'])}<br>{cell(k['statement'])}<br>_Caveats:_ {cell(' '.join(k['caveats']))} "
                   f"| {k['strength']} | {k['kind']} | {ev} |")
    out += ["", "### Matrix", ""]
    head = "| Contender | " + " | ".join(f"{k['code'][1:]}{k['strength'][0].upper()}" for k in constraints) + " |"
    out += [head, "|---|" + "---|" * len(constraints)]
    fams = sorted({c["family"] for c in items})
    for fam in fams:
        out.append(f"| **{fam}** |" + " |" * len(constraints))
        for c in sorted((c for c in items if c["family"] == fam), key=lambda c: c["id"]):
            syms = []
            for k in constraints:
                e = cells[c["id"]][k["code"]]
                syms.append(LEG if e["r"] == "contradicts" and e["scope"] == "leg" else SYMBOL[e["r"]])
            tag = {"consistent": "C", "rejected": "rej", "blind": "blind", "untested": ""}[classify(c)]
            out.append(f"| `{c['id']}` {tag} | " + " | ".join(syms) + " |")
    out.append("| **none of the above** | " + " | ".join("-" for _ in constraints)
               + " |")
    out += ["", "Columns are constraint number plus strength letter (for example `19R` is K19, robust). "
            "`-` in the last row: an unlisted explanation is not contradicted by any cell. In the contender column, "
            "`C` = G4 consistent (a descriptive signature, itself a constraint), `rej` = rejected at G4, `blind` = method blind.", ""]

    # still standing
    live = [r for r in stand if r["standing"]]
    withp = sorted((r for r in live if r["tally"]["predicts"] > 0),
                   key=lambda r: (-r["tally"]["predicts"], -r["tally"]["compatible"], r["id"]))
    silent = sorted(r["id"] for r in live if r["tally"]["predicts"] == 0)
    out += ["### Still standing", "",
            "Contenders not rejected at G4 and with no full contradiction against a robust or consistent constraint. "
            "**Standing is not true.** The tests are not independent; a contender can stand because nothing was ever "
            "registered against it; and an explanation that is in none of the rows can stand just as well "
            "(the **none of the above** row is kept). Sorted by number of `+` (own signature seen).", "",
            f"{len(live)} of {len(items)} contenders stand; {len(withp)} of them have at least one `+`. "
            "Constraint counts below are over robust and consistent constraints only.", "",
            "| Contender | Family | Class | + | ~ | x (leg) | . | ? | Note |", "|---|---|---|---|---|---|---|---|---|"]
    for r in withp:
        t = r["tally"]
        note = "descriptive: its own signature is a constraint" if r["descriptive"] else ""
        out.append(f"| `{r['id']}` | {r['family']} | {r['class']} | {t['predicts']} | {t['compatible']} | {t['contradicts_leg']} "
                   f"| {t['silent']} | {t['unknown']} | {note} |")
    out += ["", f"Standing with no `+` ({len(silent)}): they stand by silence or by unknowns, not by fit: "
            + ", ".join(f"`{i}`" for i in silent) + ".", ""]
    # contradicted
    hit = sorted((r for r in stand if r["contradicted_by"]), key=lambda r: (-len(r["contradicted_by"]), r["id"]))
    out += ["### Contradicted by a robust or consistent constraint", "",
            "| Contender | Class | Contradicted by | Already rejected at G4 |", "|---|---|---|---|"]
    for r in hit:
        out.append(f"| `{r['id']}` | {r['class']} | {', '.join(r['contradicted_by'])} | {'yes' if r['class'] == 'rejected' else 'NO'} |")
    legs_l = sorted((r for r in stand if r["tally"]["contradicts_leg"] and not r["contradicted_by"]), key=lambda r: r["id"])
    out += ["", "Contradicted on one leg only (not eliminated by that cell; the contender is narrowed): "
            + "; ".join(f"`{r['id']}` ({', '.join(k['code'] for k in constraints if cells[r['id']][k['code']]['r'] == 'contradicts' and cells[r['id']][k['code']]['scope'] == 'leg')})"
                        for r in legs_l) + ".", ""]
    return out


LEGEND = """## Legend: the gates

Every contender goes through the same gates in order. Design: [hypothesis tournament design](%s).

| Gate | Question | If it fails |
|---|---|---|
| G1 Stated | Predictions written as measurable signatures, pass/fail fixed in advance | `unstated` |
| G2 Detectable | A positive control shows the method detects the hypothesis in known data built to have it | `blind` (cannot judge; not refuted) |
| G3 Distinct | The method separates this contender's simulator output from the other contenders' (confusion matrix) | `not-separable` |
| G4 Voynich | Voynich shows the signature beyond its own-shuffle nulls (30+ seeds) | `rejected`, worded as narrowly as the test |
| G5 Robust | The result holds across a second transcription, glyph carvings, Currier A/B, hands and sections | `fragile` |

Best gate reached is the highest gate with a recorded result; it is not a score. `partial` at G5 means some of the G5 splits were run and held, the rest were not; `partial` at G4 means only some legs of a multi-part contender were tested (the evidence names which, and the verdict says what is left). G3 is `untested` for most contenders: simulators exist only for the grille, verbose or squeezed encoding, abbreviation and generator families (rounds 37, 47, 53, 54, 58), so most contenders cannot yet be ranked against another. The ranking in the design applies only to contenders at G4 or beyond, and "proven" is never used.

For historical-context contenders the dossier (`docs/history/`) grades evidence rather than running statistics. A G4 `rejected` there (for example the 1912 forgery) means refuted by physical evidence graded [P], not by a null-shuffle test.

Statuses wording: a contender is grouped by its G4 result (consistent or rejected), else Blind if G2 is blind, else Untested. Every gate in each registry file cites its evidence; if a gate has no cited run it is `untested`.
"""


def render(items, wiki, constraints=None, cells=None, stand=None):
    counts = {k: 0 for k, _, _ in GROUPS}
    for c in items:
        counts[classify(c)] += 1
    out = ["# Hypothesis scoreboard", "",
           f"Generated by `hypotheses/scoreboard.py` from `hypotheses/registry/*.yaml` on {datetime.date.today()}. Do not edit by hand.",
           "",
           "Every idea about what the manuscript is is a **contender**, judged by the same gates; the data ranks them. "
           "Nothing is left out (untestable ideas are marked blind or untested) and nothing is proven. "
           "No decipherment is claimed and no meaning is assigned to any word. "
           f"{len(items)} contenders: " + ", ".join(f"{counts[k]} {t.lower()}" for k, t, _ in GROUPS) + ".",
           "", "Ideas proposed by the owner are tagged (Owner); in the public copy their wording is referenced to the ledger's Research Questions. "
           "The constraint ledger and matrix after the gate tables cross every contender with every established finding.", ""]
    if CONVERGENCE.is_file():
        out += [CONVERGENCE.read_text().rstrip(), ""]
    out.append(LEGEND % (f"{GH}/blob/main/docs/superpowers/specs/2026-11-18-hypothesis-tournament-design.md" if wiki
                         else "../docs/superpowers/specs/2026-11-18-hypothesis-tournament-design.md"))
    for key, title, blurb in GROUPS:
        members = sorted((c for c in items if classify(c) == key),
                         key=lambda c: (-best_gate(c)[0], c["family"], c["id"]))
        out += [f"## {title} ({len(members)})", "", blurb, ""]
        if members:
            out += ["| Contender | Family | Best gate | Verdict | Issues | Evidence |",
                    "|---|---|---|---|---|---|"]
            out += [row(c, wiki) for c in members]
        out.append("")
    fam = {}
    for c in items:
        fam[c["family"]] = fam.get(c["family"], 0) + 1
    if constraints:
        out += render_matrix(items, constraints, cells, stand, wiki)
    out += ["## Contenders per family", "", "| Family | Contenders |", "|---|---|"]
    out += [f"| {f} | {n} |" for f, n in sorted(fam.items())]
    out.append("")
    return "\n".join(out)


def main():
    mini = "--mini" in sys.argv
    items = load_registry(force_mini=mini)
    constraints = load_constraints(force_mini=mini)
    cells = build_matrix(items, constraints)
    stand = standing(items, cells, constraints)
    OUT_LOCAL.write_text(render(items, False, constraints, cells, stand))
    OUT_JSON.write_text(json.dumps(matrix_json(items, constraints, cells, stand), indent=1, ensure_ascii=False) + "\n")
    wrote = [OUT_LOCAL, OUT_JSON]
    if OUT_WIKI.parent.is_dir():  # wiki/ is a separate working copy (gitignored); skip when absent
        OUT_WIKI.write_text(render(items, True, constraints, cells, stand))
        wrote.append(OUT_WIKI)
    counts = {}
    for c in items:
        counts[classify(c)] = counts.get(classify(c), 0) + 1
    print(f"{len(items)} contenders: {counts}; {len(constraints)} constraints")
    print(f"standing: {sum(r['standing'] for r in stand)}")
    print("wrote " + ", ".join(str(w.relative_to(ROOT)) for w in wrote))


if __name__ == "__main__":
    main()
