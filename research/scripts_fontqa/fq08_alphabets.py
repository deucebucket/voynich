#!/usr/bin/env python3
"""Font QA step 8: rebuild the round-114 researcher-alphabet fonts on font v4 (the published round-114 files stay).

Round 114's fonts are composites of the unified v3 TTF (scripts114/1142_fonts.py).  This runs the same builder
unchanged, with the unified v4 TTF as its base and results_fontqa/fonts_v4/alphabets/ as its output; the
description string is updated to name font v4.  No alphabet mapping is changed.
"""
import importlib.util
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402

sys.path.insert(0, str(K.BASE / "scripts114"))
spec = importlib.util.spec_from_file_location("b1142", K.BASE / "scripts114" / "1142_fonts.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

OUTD = K.OUT / "fonts_v4" / "alphabets"


def main():
    M.BASE_TTF = K.OUT / "fonts_v4" / "VoynichWorkshop" / "VoynichWorkshop.ttf"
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
            if "font v3" in s:
                rec.string = s.replace("font v3", "font v4")
        t.save(str(f))
        t.flavor = "woff2"
        t.save(str(f.with_suffix(".woff2")))
        print(f.name)


if __name__ == "__main__":
    main()
