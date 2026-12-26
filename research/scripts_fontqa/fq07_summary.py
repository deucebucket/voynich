#!/usr/bin/env python3
"""Font QA step 7: before / after table per font and the list of glyphs that do not reach PASS.

-> results_fontqa/summary.json, results_fontqa/summary.md
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402

FAMS = ["VoynichWorkshop"] + [f"VoynichWorkshop-Hand{i}" for i in range(1, 6)]
TRACED = ["VoynichBest"] + [f"VoynichWriter{i}" for i in range(1, 6)]


BLANKS = {
    "u": "0 clean instances; the 5 located ones are labelled AMBIGUOUS / INTRUSION / DAMAGED and none holds a u by eye",
    "z": "1 clean instance (f58r:24), crop too small to verify; the other (f17r:7) is AMBIGUOUS",
    "@211": "f72r2:32, hand-4 zodiac ring text: line not in the line map, no located instance",
    "@212": "f72r3:26, hand-4 zodiac ring text: line not in the line map, no located instance",
    "@213": "fRos:33, rosettes ring text: line not in the line map, no located instance",
    "@214": "fRos:134, rosettes ring text: line not in the line map, no located instance",
    "w": "does not occur in the transcription (placeholder kept for the EVA alphabet)",
}


def load(tag, stem):
    f = K.OUT / "qa" / tag / f"{stem}.json"
    return json.loads(f.read_text()) if f.exists() else None


def counts(d):
    c = dict(PASS=0, FIX=0, EYE=0, EMPTY=0)
    for g in d["glyphs"].values():
        c[g["grade"]] = c.get(g["grade"], 0) + 1
    return c


def main():
    rows, notpass, eye = [], {}, {}
    for stem in FAMS + TRACED:
        b = load("before", stem)
        a = load("after", stem)
        if not b:
            continue
        cb = counts(b)
        ca = counts(a) if a else None
        rows.append(dict(font=stem, before=cb, after=ca))
        if a:
            notpass[stem] = {n: dict(coverage=g.get("coverage"), spurious=g.get("spurious"), gaps=g.get("gaps"),
                                     missing=len(g.get("missing_segments", [])), weight=g.get("weight_ratio"),
                                     shape_iou=g.get("shape_iou"), extent=g.get("extent"), n=g.get("n_used"))
                             for n, g in a["glyphs"].items() if g["grade"] == "FIX"}
            eye[stem] = sorted(n for n, g in a["glyphs"].items() if g["grade"] == "EYE")
    K.dump(K.OUT / "summary.json", dict(rows=rows, not_pass_after=notpass, eye_after=eye))
    L = ["| font | before PASS | before FIX | EYE (too few clean instances) | EMPTY | after PASS | after FIX |",
         "|---|---|---|---|---|---|---|"]
    for r in rows:
        b, a = r["before"], r["after"] or {}
        L.append(f"| {r['font']} | {b['PASS']} | {b['FIX']} | {b['EYE']} | {b['EMPTY']} | {a.get('PASS', '-')} | {a.get('FIX', '-')} |")
    ov = json.loads((K.OUT / "eye_overrides.json").read_text()) if (K.OUT / "eye_overrides.json").exists() else {}
    L += ["", "## Still FIX after v4 (per family)", ""]
    L += [f"- {s}: {', '.join(sorted(v)) or '-'}" for s, v in notpass.items()]
    L += ["", "## Kept v3 by eye review (reasons)", ""]
    L += [f"- `{k}`: {v}" for k, v in sorted(ov.get("_reasons", {}).items())]
    L += ["", "## Blank slots (placeholder boxes, not filled: #506 says fill through the dashboard voting system)", ""]
    L += [f"- `{k}`: {v}" for k, v in BLANKS.items()]
    (K.OUT / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    for s, v in notpass.items():
        if v:
            print(s, "still FIX:", ", ".join(sorted(v)))


if __name__ == "__main__":
    main()
