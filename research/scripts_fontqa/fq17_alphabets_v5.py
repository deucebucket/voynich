#!/usr/bin/env python3
"""Font v5 step 7: rebuild the round-114 researcher-alphabet fonts on font v5 (the published round-114 files stay); FQ_VERSION=6 builds on v6.

Round 114's fonts are composites of the unified v3 TTF (scripts114/1142_fonts.py).  This runs the same builder
unchanged, with the unified v5 TTF as its base and results_fontqa/fonts_v5/alphabets/ as its output; the
description string is updated to name font v5 (from v3 or v4).  No alphabet mapping is changed.
"""
import importlib.util
import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402

sys.path.insert(0, str(K.BASE / "scripts114"))
spec = importlib.util.spec_from_file_location("b1142", K.BASE / "scripts114" / "1142_fonts.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

V = os.environ.get("FQ_VERSION", "5")
OUTD = K.OUT / f"fonts_v{V}" / "alphabets"


def main():
    M.BASE_TTF = K.OUT / f"fonts_v{V}" / "VoynichWorkshop" / "VoynichWorkshop.ttf"
    M.FDIR = OUTD
    al = json.loads((M.K.OUT / "alphabets.json").read_text())["alphabets"]
    fontmap = {}
    for alpha in ("currier", "fsg", "bennett", "v101"):
        inv = al.get(alpha, {}).get("inventory", {})
        m = M.code_map(alpha, inv)
        nd = M.dots_for(m, inv) if alpha == "v101" else {}
        codes = {c: (eva, src, nd.get(c, 0)) for c, (eva, src) in m.items()}
        fontmap[alpha] = M.build_char_font(alpha, codes, f"VoynichWorkshopAlphabet-{alpha}")
    for alpha in ("eva", "takahashi", "rf1b"):
        M.build_eva_font(alpha)
    M.build_eva_font("stolfi", extra_sep=True)
    K.dump(OUTD / "fontmap.json", fontmap)
    from fontTools.ttLib import TTFont
    for f in sorted(OUTD.glob("*.ttf")):
        t = TTFont(str(f))
        for rec in t["name"].names:
            s = str(rec)
            if "font v3" in s or "font v4" in s:
                rec.string = s.replace("font v3", f"font v{V}").replace("font v4", f"font v{V}")
        t.save(str(f))
        t.flavor = "woff2"
        t.save(str(f.with_suffix(".woff2")))
        print(f.name)


if __name__ == "__main__":
    main()
