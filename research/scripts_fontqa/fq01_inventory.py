#!/usr/bin/env python3
"""Font QA step 1: inventory of every project font and every glyph in it.

For each TTF: family, version string, head created / modified dates, glyph count, glyphs with ink, empty glyphs,
placeholder boxes, the code points mapped, and per glyph its source (from the font's own build record where one
exists: results95/font_v3 README table + masters.json for v3, fontmap.json for round 114).  Also records which
file the live workshop serves (sha256 match against library/manuscripts/voynich/font, read-only).

-> results_fontqa/inventory.json, results_fontqa/inventory.md
"""
import os
import datetime
import hashlib
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402

MAIN = K.voyconfig.main_root()
FONTS = [
    ("v1 (round 22/30)", "results30/voynich_eva.ttf"),
    ("v1 workshop (round 30)", "results30/voynich_eva_workshop.ttf"),
    ("v2 (round 30)", "results30/v2/voynich_eva_v2.ttf"),
    ("v2 workshop (round 30)", "results30/v2/voynich_eva_v2_workshop.ttf"),
]
for fam in ["VoynichWorkshop"] + [f"VoynichWorkshop-Hand{i}" for i in range(1, 6)]:
    FONTS.append((f"v3 {fam}", f"results95/font_v3/fonts/{fam}/{fam}.ttf"))
    FONTS.append((f"v3 {fam} dashboard", f"results95/font_v3/fonts/{fam}/{fam}_dashboard.ttf"))
for a in ["bennett", "currier", "eva", "fsg", "rf1b", "stolfi", "takahashi", "v101"]:
    FONTS.append((f"round-114 alphabet {a}", f"results114/fonts/VoynichWorkshopAlphabet-{a}.ttf"))
for fam in ["VoynichWorkshop"] + [f"VoynichWorkshop-Hand{i}" for i in range(1, 6)]:
    FONTS.append((f"v4 {fam}", f"results_fontqa/fonts_v4/{fam}/{fam}.ttf"))
    FONTS.append((f"v4 {fam} dashboard", f"results_fontqa/fonts_v4/{fam}/{fam}_dashboard.ttf"))
# traced-only six-font set (issue #506), built off main (not in git): its folder comes from the env var
# VOYNICH_TRACED_SET_DIR or the config key traced_set_dir; skipped when neither is set
_TS = K.voyconfig.get("traced_set_dir")
if _TS:
    for fam in ["VoynichBest"] + [f"VoynichWriter{i}" for i in range(1, 6)]:
        FONTS.append((f"traced-set {fam} (off-main)", str(pathlib.Path(_TS) / fam / f"{fam}.ttf")))

MAC_EPOCH = datetime.datetime(1904, 1, 1)


def mac_date(v):
    try:
        return (MAC_EPOCH + datetime.timedelta(seconds=int(v))).date().isoformat()
    except Exception:
        return None


# the v3 README credits picks and repairs to the owner by first name; new files carry no personal names. The name
# is not written in this file: it is read from the environment (FONTQA_OWNER_NAME); without it nothing is replaced
OWNER_RE = (r"\b" + re.escape(os.environ["FONTQA_OWNER_NAME"]) + r"('s)?\b") if os.environ.get("FONTQA_OWNER_NAME") else r"(?!x)x"


def v3_sources():
    """glyph -> source text from the v3 README table."""
    out = {}
    t = (K.BASE / "results95/font_v3/README.md").read_text()
    for line in t.splitlines():
        m = re.match(r"\| (\S+) \| [^|]+ \| [^|]* \| [^|]* \| [^|]* \| ([^|]+) \|", line)
        if m:
            out[m.group(1)] = re.sub(OWNER_RE, lambda k: "the owner" + ("'s" if k.group(1) else ""), m.group(2).strip())  # no personal names in new files
    return out


def is_placeholder(polys):
    """numbered placeholder boxes are straight-line rectangles with an inner frame: few points, axis-aligned."""
    if not polys:
        return False
    pts = sum(len(p) for p in polys)
    import numpy as np
    allp = np.concatenate([np.asarray(p) for p in polys])
    dx = np.abs(np.diff(allp[:, 0]))
    dy = np.abs(np.diff(allp[:, 1]))
    axis = np.mean((dx < 1e-6) | (dy < 1e-6))
    return pts <= 120 and axis > 0.9


def live_font():
    """READ-ONLY GET of the workshop's current font record (local service from config); (sha256, version) or (None, None)."""
    import urllib.request
    url = K.voyconfig.get("workshop_url")
    tf = K.voyconfig.get_path("workshop_token_file")
    if not url or not tf or not pathlib.Path(tf).exists():
        return None, None
    try:
        req = urllib.request.Request(url.rstrip("/") + "/api/manuscripts/voynich/font/info",
                                     headers={"Authorization": "Bearer " + pathlib.Path(tf).read_text().strip()})
        d = json.loads(urllib.request.urlopen(req, timeout=10).read())
        return d["data"]["sha256"], d.get("version")
    except Exception:
        return None, None


def main():
    srcs = v3_sources()
    masters = json.loads((K.BASE / "results95/font_v3/masters.json").read_text())["glyphs"]
    live, live_ver = live_font()
    inv = []
    for label, relp in FONTS:
        p = pathlib.Path(relp) if pathlib.Path(relp).is_absolute() else ((K.BASE / relp) if (K.BASE / relp).exists() else (MAIN / relp))
        if not p.exists():
            inv.append(dict(label=label, path=relp, missing=True))
            continue
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        g, meta = K.font_glyphs(p)
        rev = {}
        for cp, n in meta["cmap"].items():
            rev.setdefault(n, []).append(cp)
        glyphs = []
        for n, polys in g.items():
            if n in (".notdef", "space", "nbspace", "narrow", "zero") or n.startswith("uni00") and not polys:
                continue
            src = srcs.get(n) if label.startswith("v3") else None
            v3src = srcs.get(n)
            ph = is_placeholder(polys) or bool(v3src and v3src.startswith("placeholder") and label.startswith(("v3", "v4")))
            m = masters.get(n, {})
            glyphs.append(dict(name=n, ink=bool(polys), placeholder=ph, codepoints=[f"U+{c:04X}" for c in sorted(rev.get(n, []))[:3]],
                               source=srcs.get(n) if label.startswith("v3") else None,
                               v3_master_crops=m.get("n_used"), v3_master_hands=m.get("hands_used"),
                               v3_iou_mean=m.get("iou_mean")))
        relp = K.rel(p) if not label.startswith("traced-set") else f"<traced_set_dir>/{p.parent.name}/{p.name}"
        inv.append(dict(label=label, path=relp, sha256=sha, live=(sha == live), family=meta["family"],
                        version=meta["version"], created=mac_date(meta["created"]), modified=mac_date(meta["modified"]),
                        license=(meta["license"] or "")[:80], n_glyphs=meta["n_glyphs"],
                        n_ink=sum(x["ink"] and not x["placeholder"] for x in glyphs),
                        n_placeholder=sum(x["placeholder"] for x in glyphs),
                        n_empty=sum(not x["ink"] for x in glyphs), glyphs=glyphs))
    K.dump(K.OUT / "inventory.json", dict(
        note="every project font; tracer: v3 masters are registered means of round-22 aligned crops (scripts95/951_masters.py, "
             "own-ink crops, completeness check) vectorised by scripts95/952_build_fonts.py (blur, 4x upsample, contours, "
             "Douglas-Peucker); round-114 alphabets are composites of the v3 unified TTF; traced-set = issue #506 build "
             "(off main). Stroke tracer for page ink: tools/stroketrace v2.x (REPORT96_STROKETRACE).",
        live_sha256=live, live_version=live_ver, fonts=inv))
    lines = ["# Font inventory (font QA)", "", f"Live workshop font: version {live_ver}, sha256 `{live}` (read-only query of the local workshop)", "",
             "| font | file | version | created | modified | glyphs | traced (ink) | placeholder | empty | live |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for f in inv:
        if f.get("missing"):
            lines.append(f"| {f['label']} | `{f['path']}` | missing | | | | | | | |")
            continue
        lines.append(f"| {f['label']} | `{f['path']}` | {f['version']} | {f['created']} | {f['modified']} | {f['n_glyphs']} | "
                     f"{f['n_ink']} | {f['n_placeholder']} | {f['n_empty']} | {'yes' if f['live'] else ''} |")
    (K.OUT / "inventory.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
