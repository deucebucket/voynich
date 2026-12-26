#!/usr/bin/env python3
"""Regenerate the human-label CSV datasets from the research/ source files.

Stdlib only. Run from anywhere:
    python3 data/human_labels/export_human_labels.py --source <checkout of the working repository>

Most source files are not in this kit (they carry the rater's name or free-text notes, so the kit's
export rules withhold them; see kit_tools/alignment.tsv). The CSVs here are the public copies;
maintainers regenerate them from the working repository with --source. Without --source the script
reads research/ and regenerates only the sets whose sources are present.

Policy: keep the owner's label/judgement fields, drop free text, and replace
any person identifier by the role "owner". The rater identifier is never
hard-coded: it is discovered from the data (key prefixes, key names, or the
single non-"auto" key) and replaced by the role name.
"""
import csv
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent.parent
RES = KIT / "research"
OUT = Path(__file__).resolve().parent


def jload(rel):
    return json.loads((RES / rel).read_text(encoding="utf-8"))


def write_csv(rel, header, rows):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    return len(rows)


def kappa(a, b):
    n = len(a)
    cats = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[c] * cb[c] for c in cats) / (n * n)
    return po, pe, (po - pe) / (1 - pe)


def r160c():
    rows = [json.loads(l) for l in (RES / "results160c/labels_export_160c.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    # rater key is "<rater>.p1" / "<rater>.p2": take the part after the last dot
    out, p1s, p2s = [], [], []
    for r in rows:
        lab = {k.rsplit(".", 1)[1]: v for k, v in r["labels"].items()}
        b = r["box_px"]
        out.append([r["blind_id"], r["instance"], r["page"], r["line"], r["unit"], r["word"], r["hand"],
                    r["hygiene"], r["conf"], b[0], b[1], b[2], b[3], lab["p1"], lab["p2"]])
        p1s.append(lab["p1"]); p2s.append(lab["p2"])
    out.sort(key=lambda x: x[0])
    n = write_csv("R160c/gallows_crop_labels_R160c.csv",
                  ["blind_id", "instance", "page", "line", "gallows_unit", "eva_word", "hand", "hygiene_flag",
                   "detector_conf", "box_x0", "box_y0", "box_x1", "box_y1", "label_pass1", "label_pass2"], out)
    return n, kappa(p1s, p2s), Counter(p1s), Counter(p2s)


def r056():
    f = [x for x in (RES / "data56/objects").glob("*_annotations.json")]
    assert len(f) == 1
    ann = json.loads(f[0].read_text(encoding="utf-8"))
    rows = []
    for a in ann:
        tags = ";".join(t for t in a.get("tags", []))
        # the single tag-kind pin marks an anatomical detail; its label is published as the category only
        tag_text = "anatomical" if a["kind"] == "tag" else ""
        rows.append([a["id"], a["page"], round(a["point"][0], 4), round(a["point"][1], 4), a["kind"], tags, tag_text])
    return write_csv("R056/workshop_pins_R056.csv",
                     ["pin_id", "page", "x_frac", "y_frac", "kind", "tags", "tag_category_if_kind_tag"], rows)


def r059():
    d = jload("results59/counts.json")
    ks = list(d)
    rater = ks[ks.index("missing_in_raterA") + 1]  # owner's per-page counts sit after this key
    rows = []
    for page, parts in d[rater].items():
        for part, v in parts.items():
            rows.append([page, part, v])
    return write_csv("R059/plant_part_counts_R059.csv", ["page", "part", "count"], rows)


def r021():
    d = jload("results21/counter_validation.json")["f3v_calibration"]
    rater = [k for k in d if k != "auto"][0]
    c = d[rater]
    rows = [["f3v", p, c[p]] for p in ("leaves", "flowers", "knots", "total")]
    return write_csv("R021/f3v_calibration_count_R021.csv", ["page", "part", "count"], rows)


def r017():
    d = jload("results17/split_gallows.json")
    rows = []
    for c in d["cases"]:
        key = [k for k in c if k.startswith("labelled_by_")][0]
        rows.append([c["locus"], c["reading"], int(c["has_left"]), int(c["has_right"]), int(c[key])])
    return write_csv("R017/split_gallows_cases_R017.csv",
                     ["locus", "zl_reading", "has_left_half", "has_right_half", "labelled_by_owner"], rows)


def r095():
    v = jload("results95/font_v3/votes.json")["outcomes"]
    rows = []
    for vid, o in v.items():
        _, family, glyph = vid.split(":", 2)
        for x in o["votes"]:
            date = datetime.fromtimestamp(x["ts_ms"] / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
            rows.append([vid, family, glyph, o["kind"], o["version"], x["value"], int(bool(x["pick"])),
                         x.get("carried_over_from", ""), date, o["outcome"]])
    rows.sort(key=lambda r: r[0])
    return write_csv("R095/font_glyph_votes_R095.csv",
                     ["variant_id", "family", "glyph", "kind", "variant_version", "vote_value", "best_pick",
                      "carried_over_from_version", "vote_date_utc", "variant_outcome"], rows)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=RES, help="root of a research tree (default: research/)")
    RES = ap.parse_args().source.resolve()
    missing = [rel for rel in ("results160c/labels_export_160c.jsonl",) if not (RES / rel).exists()]
    if missing:
        raise SystemExit(f"source files not present under {RES}: {missing}; pass --source <working repository checkout>")
    n, (po, pe, k), d1, d2 = r160c()
    print("R160c rows", n, "po %.4f pe %.4f kappa %.4f" % (po, pe, k), dict(d1), dict(d2))
    print("R056 rows", r056())
    print("R059 rows", r059())
    print("R021 rows", r021())
    print("R017 rows", r017())
    print("R095 rows", r095())
