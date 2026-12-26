#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 101 part A: structured dating and provenance for every Symbol Lab reference sign (issues #183, #181).

Owner: [project hypothesis, see Research Questions in the ledger]

For each item of the Symbol Lab set files this adds flat fields (contract: data101/provenance/SCHEMA.md):
citation, url, date_start, date_end, date_basis, date_confidence, date_source, pre1450, licence, produced,
verified, verified_note, meaning, meaning_source, flags.

Rules (no guessing): a date is only entered when a cited source gives it, or (flagged, confidence "low") when
the source gives a named period that is mapped to a conventional range. pre1450:
  * "yes"  if the dated range lies wholly before 1450, or the range is a documented USE SPAN (a sign system in use
           throughout) starting before 1450 with confidence high/medium;
  * "no"   if the range starts in or after 1450;
  * else "unknown" (undated, or an uncertainty window that straddles 1450, or a low-confidence span).
Verification of tracings comes from data101/verification/*.json (visual checks against the source scans); a
font rendering is verified by construction (it is the font's outline), flagged "modern_font_form" where the font
is a modern design of a historic sign.

Writes, in place: data32/symbollab_sets.json, data31/merchant_marks/symbollab_set.json (fields added per item,
names relabelled where the audit requires); and data101/provenance/provenance_index.json (all records keyed
set_id -> item id, plus set-level defaults for the Voynich glyph sets that have no set file), and
data32/SYMBOL_PROVENANCE_AUDIT.md.
"""
import json
import pathlib
import re
from collections import Counter, defaultdict

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = BASE / "data101" / "provenance"
VER_DIR = BASE / "data101" / "verification"

FIELDS = ["citation", "url", "date_start", "date_end", "date_basis", "date_confidence", "date_source", "pre1450",
          "licence", "produced", "verified", "verified_note", "meaning", "meaning_source", "flags"]


def jload(rel):
    return json.loads((BASE / rel).read_text())


def items_of(d):
    if isinstance(d, list):
        return d
    for k in ("items", "signs", "marks", "entries"):
        if isinstance(d.get(k), list):
            return d[k]
    raise ValueError("no item list")


def pre1450(start, end, conf, span):
    if start is None and end is None:
        return "unknown"
    s = start if start is not None else end
    e = end if end is not None else start
    if s >= 1450:
        return "no"
    if e < 1450:
        return "yes"
    if span and conf in ("high", "medium"):
        return "yes"
    return "unknown"


def rec(citation, url, start, end, basis, conf, licence, produced, verified, vnote, meaning=None, msource=None,
        dsource=None, flags=(), span=False, p1450=None):
    if start is None and end is None:
        conf = "none"
    return {"citation": citation, "url": url, "date_start": start, "date_end": end, "date_basis": basis,
            "date_confidence": conf, "date_source": dsource,
            "pre1450": p1450 or pre1450(start, end, conf, span), "licence": licence, "produced": produced,
            "verified": bool(verified), "verified_note": vnote, "meaning": meaning, "meaning_source": msource,
            "flags": sorted(set(flags))}


FONT_VER = "rendered directly from the font outline, so it matches the font by construction; not compared with a period source"
WIKI = "https://en.wikipedia.org/wiki/"


_IX_CACHE = {}


def ucode(item_id):
    """Code point from the per-sign glyph_source ('font X.ttf, U+0292'); ids drop leading zeros."""
    for d in _IX_CACHE.values():
        x = d.get(item_id)
        if x and "U+" in (x.get("glyph_source") or ""):
            return x["glyph_source"].rsplit("U+", 1)[1].strip()[:6]
    m = re.search(r"\.u([0-9A-F]{3,5})$", item_id)
    return m.group(1).zfill(4) if m else None


def by_id(rel):
    d = {x["id"]: x for x in items_of(jload(rel))}
    _IX_CACHE[rel] = d
    return d


def load_verify(name):
    p = VER_DIR / name
    return json.loads(p.read_text()) if p.exists() else None


# ---------------------------------------------------------------- per-set rules

def r_alchemical(it, ix):
    x = ix[it["id"]]
    cp = ucode(it["id"])
    return rec(f"The Unicode Standard, Alchemical Symbols block, code chart U+1F700-U+1F77F, character U+{cp}; glyph: Noto Sans Symbols",
               "https://www.unicode.org/charts/PDF/U1F700.pdf", 1620, 1720,
               "source-table date: the block's core repertoire was taken from tables of symbols in European alchemical "
               "textbooks c. 1620-1720 (Newman et al. 2009, p. 2); first attestation of this sign not checked, earlier use possible",
               "medium", x["licence"], f"rendered from font: Noto Sans Symbols U+{cp}", True, FONT_VER,
               meaning=it.get("meaning") or None,
               msource="Unicode character name (repertoire and names from Newman et al. 2009, L2/09-037R2 = WG2 N3584)",
               dsource="W. R. Newman, J. A. Walsh et al., 'Proposal for Alchemical Symbols in Unicode', Unicode L2/09-037R2 = "
                       "ISO/IEC JTC1/SC2/WG2 N3584, 6 March 2009, p. 2, https://www.unicode.org/L2/L2009/09037r2-alchemy.pdf",
               flags=["modern_font_form", "earlier_use_not_checked"], p1450="unknown")


def r_planetary(it, ix):
    x = ix[it["id"]]
    cp = ucode(it["id"])
    if it["id"].endswith("jupiter_4form"):
        return rec("Builder's schematic drawing of a 4-like Jupiter sign from the verbal description in Wikipedia 'Astronomical symbols' "
                   "(secondary); NOT a tracing of any manuscript", WIKI + "Astronomical_symbols", None, None,
                   "no date: the drawing is not taken from a dated source; for traced 15th-c. planet forms use the period set "
                   "astro_planetary_forms_15c", "none", x["licence"], "drawn by builder (schematic)", False,
                   "schematic, no source image to check against", meaning=None, msource=None,
                   flags=["schematic_not_facsimile", "relabelled", "meaning_removed_unsourced"])
    planet = it["name"] in ("Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Ascending node", "Descending node")
    d = x["date"]
    return rec(f"The Unicode Standard, Miscellaneous Symbols, code chart U+2600-U+26FF, character U+{cp}; glyph: Noto Sans Symbols",
               "https://www.unicode.org/charts/PDF/U2600.pdf", d["start"], d["end"],
               ("sign class attested in Byzantine Greek codices from c. 10th c. (Maunder 1934 as cited by Wikipedia; not read)" if planet else
                "zodiac sign class in Greek horoscopes and medieval Latin astronomical MSS (Wikipedia, secondary)")
               + "; the drawn shape is the modern Unicode form, the period form is not documented here",
               "low", x["licence"], f"rendered from font: Noto Sans Symbols U+{cp}", True, FONT_VER,
               meaning=it["name"], msource="Unicode character name",
               dsource="Wikipedia 'Astronomical symbols' (secondary), citing A. S. D. Maunder, 'The origin of the symbols of the planets', "
                       "The Observatory 57 (1934) 238-247 (not read)",
               flags=["modern_font_form", "period_form_not_documented", "date_secondary_source"], span=True)


def r_apothecary(it, ix):
    x = ix[it["id"]]
    cp = ucode(it["id"])
    return rec(f"The Unicode Standard, Letterlike Symbols / Latin, character U+{cp}; glyph: Junicode 2.100",
               f"https://www.unicode.org/charts/PDF/U{cp[:2]}00.pdf" if cp.startswith("21") else "https://www.unicode.org/charts/PDF/U0250.pdf",
               None, None,
               "no date: first attestation of this printed form was not checked (dated manuscript forms are in the set apothecary_handwritten)",
               "none", x["licence"], f"rendered from font: Junicode U+{cp}", True, FONT_VER,
               meaning=it.get("meaning") or None, msource="Wikipedia 'Apothecaries' system' (secondary)",
               flags=["modern_font_form", "date_unsourced", "meaning_unverifiable", "meaning_secondary_source"])


def r_scribal(it, ix):
    x = ix[it["id"]]
    cp = ucode(it["id"])
    return rec(f"The Unicode Standard (Latin Extended-D / General Punctuation), character U+{cp}; glyph: Junicode 2.100 (MUFI)",
               "https://www.unicode.org/charts/PDF/UA720.pdf" if cp and cp.startswith("A7") else "https://www.unicode.org/charts/PDF/U2000.pdf",
               x["date"]["start"], x["date"]["end"],
               "abbreviation class of medieval Latin manuscripts; range is the builder's summary, Cappelli's dated examples were NOT read for this sign",
               "low", x["licence"], f"rendered from font: Junicode U+{cp}", True, FONT_VER,
               meaning=x.get("meaning") or None,
               msource="Unicode/MUFI character description and Wikipedia 'Scribal abbreviation' (secondary); Cappelli 1899 not checked",
               dsource="A. Cappelli, Lexicon abbreviaturarum (1899), https://archive.org/details/lexiconabbreviat00capp (cited, not read for this sign)",
               flags=["modern_font_form", "date_range_builder_summary", "meaning_secondary_source"], span=True)


def r_tironian(it, ix):
    x = ix[it["id"]]
    return rec("The Unicode Standard, General Punctuation, U+204A TIRONIAN SIGN ET; glyph: Junicode 2.100",
               "https://www.unicode.org/charts/PDF/U2000.pdf", x["date"]["start"], x["date"]["end"],
               "use span of the Tironian et (1st c. BCE origin; in medieval MSS to the 15th c.) per Wikipedia (secondary)", "low",
               x["licence"], "rendered from font: Junicode U+204A", True, FONT_VER, meaning="et (and)",
               msource="Wikipedia 'Tironian notes' (secondary)", dsource="Wikipedia 'Tironian notes' (secondary)",
               flags=["modern_font_form", "date_secondary_source"], span=True)


def r_cistercian(it, ix):
    x = ix[it["id"]]
    return rec("Cistercian numeral drawn from the quadrant geometry summarised in data27/numeral_systems.json (after Wikipedia "
               "'Cistercian numerals', which follows D. A. King, The Ciphers of the Monks, 2001; King not read)",
               WIKI + "Cistercian_numerals", 1200, 1500,
               "use span of the system, c. 13th-15th c., per Wikipedia (secondary)", "low", x["licence"],
               "drawn from published geometry", False, "geometry not compared with a dated manuscript example",
               meaning=x.get("meaning"), msource="Wikipedia 'Cistercian numerals' (secondary)",
               dsource="Wikipedia 'Cistercian numerals' (secondary, citing King 2001)",
               flags=["date_secondary_source", "not_a_facsimile"], span=True)


def r_runes(it, ix):
    x = ix[it["id"]]
    d = x["date"]
    row = it["id"].split(".")[1].split("_")[0]
    page = {"elder": "Elder_Futhark", "younger": "Younger_Futhark", "futhorc": "Anglo-Saxon_runes", "medieval": "Medieval_runes"}.get(row, "Runes")
    cp = (x.get("glyph_source") or "").rsplit("U+", 1)[-1] if "U+" in (x.get("glyph_source") or "") else None
    return rec(f"The Unicode Standard, Runic block U+16A0-U+16FF{', character U+' + cp if cp else ''}; glyph: Noto Sans Runic",
               "https://www.unicode.org/charts/PDF/U16A0.pdf", d["start"], d["end"],
               f"use span of the row ({d['text']}) per Wikipedia (secondary); standardised Unicode shape, inscriptions vary",
               "low", x["licence"], f"rendered from font: Noto Sans Runic{' U+' + cp if cp else ''}", True, FONT_VER,
               meaning=x.get("meaning") or None, msource=f"Wikipedia '{page.replace('_', ' ')}' (secondary)",
               dsource=f"Wikipedia '{page.replace('_', ' ')}' (secondary)",
               flags=["modern_font_form", "date_secondary_source"]
               + (["latin_letter_equivalent"] if it["id"].endswith(("_q", "_x")) else []), span=True)


STYLE = {  # Rziha's printed style headings -> conventional Central-European ranges (flagged, low)
    "Roemisch": (-50, 450), "Byzantinisch": (500, 1453), "Romanisch": (1000, 1250), "Gothisch": (1200, 1550),
    "Renaissance": (1500, 1600), "Spaet-Renaissance": (1550, 1650),
}
STYLE_SRC = ("conventional period ranges for Central-European architecture (builder's mapping after standard art-historical usage, "
             "e.g. Wikipedia 'Romanesque architecture', 'Gothic architecture', 'German Renaissance'); NOT a date of the mark")


def _rziha_groups(heading):
    """Heading groups '... (1396). (Nr 242-245)' -> [(lo, hi, year|None, style|None, text)]."""
    out = []
    for g in heading.split(";"):
        m = re.search(r"\(Nr\.? ?(\d+)(?:\s*-\s*(\d+))?\)", g)
        if not m:
            continue
        lo = int(m.group(1)); hi = int(m.group(2) or lo)
        y = re.search(r"\((1[0-9]{3})\)", g)
        st = "Spaet-Renaissance" if ("Spät" in g or "Spaet" in g) else "Romanisch" if "Romani" in g else "Gothisch" if "Goth" in g else "Renaissance" if "Renaissance" in g else None
        out.append((lo, hi, int(y.group(1)) if y else None, st, " ".join(g.split())))
    return out


def r_masons(it, ix, ver):
    x = ix[it["id"]]
    style = x["date"]["text"].split(" (")[0]
    pl = x["rziha_plate"]
    vol = x["source_volume"]
    nr = x.get("rziha_printed_nr_ocr")
    pver = (ver or {}).get("plates", {}).get(str(pl), {})
    v = (ver or {}).get("items", {}).get(it["id"], {})
    flags = ["style_period_convention"]
    group = None
    dup = nr is not None and sum(1 for y in ix.values() if y["rziha_plate"] == pl and y.get("rziha_printed_nr_ocr") == nr) > 1
    if dup:
        flags.append("printed_number_ocr_duplicate")
    if nr is not None:
        flags.append("printed_number_ocr")
    if nr is not None and not dup:
        group = next((g for g in _rziha_groups(pver.get("heading_text") or "") if g[0] <= nr <= g[1]), None)
    if group and group[3] and group[3] != style:
        flags.append("style_corrected_from_plate_heading")
        style = group[3]
    start, end = STYLE.get(style, (None, None))
    basis = f"style heading '{style}' printed on Rziha's plate {pl} (no calendar date for the mark); range = convention"
    conf, dsrc = "low", STYLE_SRC
    if group and group[2]:
        start = end = group[2]
        conf = "medium"
        flags = [f for f in flags if f != "style_period_convention"] + ["building_date_from_heading"]
        basis = (f"year {group[2]} printed by Rziha in the plate {pl} heading for this building group ('{group[4][:160]}'); "
                 "the date of the building part, assigned to the mark by its printed Nr (OCR)")
        dsrc = f"Rziha, plate {pl} heading (checked against the scan, data101/verification/rziha_verify.json)"
    ok = v.get("trace_ok")
    place = x.get("place") or "not stated"
    return rec(f"F. Rziha, 'Studien über Steinmetz-Zeichen', {vol}, Taf. {pl}, mark {x['rziha_index_on_plate']}"
               + (f" (printed Nr. {nr}, OCR)" if nr is not None else "") + f"; place: {place}"
               + (f"; plate heading: {pver['heading_text'][:300]}" if pver.get("heading_text") else ""),
               f"{x['source_url']}/page/n{x['source_page_pdf'] - 1}" if x.get("source_page_pdf") else x["source_url"],
               start, end, basis, conf, x["licence"], "traced by agent from scan: auto-segmented contour trace of the plate",
               ok is True, (v.get("trace_note") or "checked against the plate scan (plate page and trace sheet viewed)") if ok is not None
               else "not checked against the plate", meaning=None, msource=None, dsource=dsrc,
               flags=flags + ([] if ok is True else ["trace_unverified"] if ok is None else ["trace_defect"]))


def r_grids(it, ix):
    x = ix[it["id"]]
    return rec(f"F. Rziha, 'Studien über Steinmetz-Zeichen', {x['source_volume']}, Taf. {x['rziha_plate']}, General-Schlüssel {x['grid_key']}",
               f"{x['source_url']}/page/n{x['source_page_pdf'] - 1}" if x.get("source_page_pdf") else x["source_url"],
               1881, 1883, "date of Rziha's drawing (publication 1881/1883): a 19th-c. reconstruction of lodge geometry, not a dated medieval drawing",
               "high", x["licence"], "traced by agent from scan", False, "not re-checked against the plate in this audit",
               meaning=(f"Rziha's label: {x['meaning']}" if x.get("meaning") else None),
               msource=f"Rziha 1883, Taf. {x['rziha_plate']}", flags=["nineteenth_century_reconstruction"])


def r_textura(it, ix):
    x = ix[it["id"].split(".", 0)[0]] if False else ix[it["id"]]
    font = x["font"]
    if font == "UnifrakturMaguntia":
        s, e, basis, conf, dsrc = (1454, 1455, "model of the typeface: the Gutenberg 42-line Bible textura type, Mainz c. 1454-55 (per the font's "
                                   "own description); the outline is a 21st-c. digital design", "medium",
                                   "UnifrakturMaguntia font description (github.com/google/fonts/tree/main/ofl/unifrakturmaguntia)")
    else:
        s, e, basis, conf, dsrc = (None, None, f"no date: {font} is a 21st-c. textura-style display/text face with no named historical model",
                                   "none", None)
    return rec(f"{font} (SIL OFL 1.1), Google Fonts repository, glyph '{x.get('meaning')}'", x["source"].split(" ")[0], s, e, basis, conf,
               x["licence"], f"rendered from font: {font}", True, FONT_VER, meaning=None, msource=None, dsource=dsrc,
               flags=["modern_font_form", "modern_typeface_not_period_letterform"])


def r_fraktur(it, ix):
    x = ix[it["id"]]
    font = x["font"]
    return rec(f"{font} (SIL OFL 1.1), Google Fonts repository, glyph '{x.get('meaning')}'", x["source"].split(" ")[0], None, None,
               f"no date: {font} is a 21st-c. design in the Fraktur/blackletter tradition; Fraktur type itself is 16th c. and later "
               "(not before 1450)", "none", x["licence"], f"rendered from font: {font}", True, FONT_VER, meaning=None, msource=None,
               flags=["modern_font_form", "modern_typeface_not_period_letterform", "tradition_post1450"], p1450="no")


CAP_URL = "https://archive.org/details/lexiconabbreviat00capp"


def r_cappelli(it, ix, ver=None):
    x = ix[it["id"]]
    m = re.search(r"page image n(\d+), intro p\. ([IVXL]+)", x["source"])
    n, p = (m.group(1), m.group(2)) if m else (None, None)
    gloss = (x.get("meaning") or "").replace("OCR gloss: ", "")
    v = (ver or {}).get(it["id"], {})
    flags = ["drawing_1901_after_medieval_forms", "date_scope_only"]
    if v.get("gloss_verified") and v.get("printed_gloss"):
        where = f"p. {v.get('page_roman') or p}" + (f", {v['column']}" if v.get("column") else "") + (f", {v['position']}" if v.get("position") else "")
        meaning, msource = v["printed_gloss"], f"Cappelli 1901, {where} (read from the page image)"
        flags.append("meaning_proofread")
        if v.get("ocr_gloss_was_correct") is not True:
            flags.append("meaning_corrected_from_scan")
    elif v:
        meaning = f"Cappelli's gloss could not be read unambiguously (OCR said: {gloss})" if gloss else None
        msource = f"Cappelli 1901, p. {p}; " + (v.get("note") or "gloss not verifiable on the page image")
        flags.append("meaning_unverifiable")
    else:
        meaning = f"Cappelli's gloss (OCR, not proofread): {gloss}" if gloss else None
        msource = f"Cappelli 1901, p. {p} (OCR of the printed gloss)"
        flags.append("meaning_ocr_unchecked")
    ok = v.get("trace_ok") if v else None
    basis = ("scope of Cappelli's lexicon (abbreviations of medieval charters and codices); the introduction does not date the "
             "individual sign")
    if v.get("date_printed"):
        basis += f"; Cappelli prints '{v['date_printed']}' with this sign"
    return rec(f"A. Cappelli, Lexicon abbreviaturarum (Leipzig: J. J. Weber, 1901), introduction p. {p}, drawn sign; Internet Archive "
               f"lexiconabbreviat00capp page n{n}", f"{CAP_URL}/page/n{n}" if n else CAP_URL, 500, 1500, basis, "low", x["licence"],
               "traced by agent from scan: crop of Cappelli's 1901 drawing, outline trace", ok is True,
               (v.get("trace_note") or "trace checked against the page image") if ok is not None else "not checked against the page image",
               meaning=meaning, msource=msource, flags=flags + ([] if ok is True else ["trace_unverified"] if ok is None else ["trace_defect"]),
               span=True)


def r_square_neumes(it, ix):
    x = ix[it["id"]]
    return rec(f"Gregorio 6.2.0, font greciliae.ttf, glyph '{it['name']}' (SIL OFL 1.1), https://github.com/gregorio-project/gregorio",
               "https://github.com/gregorio-project/gregorio", 1150, 1500,
               "use span of square notation (12th-15th c. and later) as a sign class; the outline is a 20th/21st-c. font design", "low",
               x["licence"], "rendered from font: Gregorio greciliae", True, FONT_VER, meaning=None, msource=None,
               dsource="general musicological usage (Wikipedia 'Neume', secondary)",
               flags=["modern_font_form", "date_secondary_source"], span=True)


def r_adiastematic(it, ix):
    x = ix[it["id"]]
    laon = ".grelaon." in it["id"]
    return rec(f"Gregorio 6.2.0, font {'grelaon' if laon else 'gregall'}.ttf, glyph '{it['id'].rsplit('.', 1)[-1]}' (SIL OFL 1.1); the font "
               f"is drawn after {'Laon, Bibliothèque municipale, MS 239' if laon else 'St. Gallen and Einsiedeln manuscripts (e-codices)'} "
               "per Gregorio fonts_README.md", "https://github.com/gregorio-project/gregorio/blob/master/fonts/README.md",
               930 if laon else 900, 950 if laon else 1100,
               "manuscript date of the model codex " + ("(Laon 239, c. 930-950)" if laon else "(St. Gallen / Einsiedeln neumed codices, 10th-11th c.)"),
               "medium", x["licence"], f"rendered from font: Gregorio {'grelaon' if laon else 'gregall'}", True,
               "rendered from the font outline (matches the font by construction); the font is drawn after the named manuscripts; "
               "not re-compared with them here", meaning=None, msource=None,
               dsource="Gregorio fonts_README.md (font model); manuscript dates from the holding libraries' descriptions as quoted there",
               flags=["font_drawn_after_manuscript"])


def r_freemasonic(it, ix):
    x = ix[it["id"]]
    sq = "square" in it["id"].lower() or "compass" in it["name"].lower()
    return rec(("Square and compasses, builder's schematic after Wikipedia 'Square and Compasses' (secondary)" if sq else
                "Pigpen (Freemasons') cipher letter, standard grid geometry after Wikipedia 'Pigpen cipher' (secondary)"),
               WIKI + ("Square_and_Compasses" if sq else "Pigpen_cipher"), None, None,
               "no dated source checked; documented in print from the 18th c. (Wikipedia, secondary) - LATER than 1450", "none",
               x["licence"], "drawn by builder (schematic)", False, "schematic, no source image",
               meaning=(None if sq else f"letter {x.get('meaning')}"), msource=(None if sq else "Wikipedia 'Pigpen cipher' (secondary)"),
               flags=["later_set", "date_secondary_source"], p1450="no")


VMS_URL = "https://collections.library.yale.edu/catalog/2002046"
VMS_LIC = "Beinecke Rare Book & Manuscript Library, Yale University: public domain (Yale open-access policy for PD collection images)"
VMS_DATE = ("manuscript date: vellum radiocarbon-dated 1404-1438 (University of Arizona, 2009); the writing/drawing date is not "
            "fixed by this (could be later)")


def r_drawn_objects(it, ix):
    x = ix[it["svg_path"].rsplit("/", 1)[-1].rsplit(".", 1)[0]]
    clean = bool(x.get("svg")) and "image crop (no clean trace)" not in it.get("tags", [])
    return rec(f"Yale, Beinecke MS 408 (Voynich MS), {x['page']}, box {x['bbox']} (round 56 catalogue entry {x['id']})", VMS_URL,
               1404, 1438, VMS_DATE, "medium", VMS_LIC,
               "traced by agent from scan" if clean else "cropped from scan",
               not clean,
               ("image crop of the folio scan itself (faithful by construction); " if not clean else
                "outline trace NOT checked against the folio in this audit; ")
               + f"box and description by eye (round 56, cataloguer {x.get('catalogued_by')}, confidence {x.get('confidence')})",
               meaning=None, msource=None, dsource="Hodgins, G. (2011), radiocarbon results on four samples, Univ. of Arizona (reported 2009)",
               flags=["vellum_date_not_ink_date"] + ([] if not clean else ["trace_unverified"]))


def r_apoth_hand(it, ix):
    x = ix[it["id"].split(".", 1)[1]]
    dt = x["date_text"]
    if dt.startswith("mid 15th"):
        s, e, conf = 1425, 1475, "medium"
    elif dt.startswith("early 15th"):
        s, e, conf = 1400, 1433, "medium"
    elif dt.startswith("XV f"):
        s, e, conf = 1450, 1500, "low"
    elif dt.startswith("XV"):
        s, e, conf = 1400, 1500, "low"
    elif dt.startswith("VIII"):
        s, e, conf = 700, 800, "low"
    else:
        s = e = None
        conf = "none"
    cap = x["id"].startswith("cap")
    return rec(f"{x['manuscript']}, {x['folio']}", x["page_url"], s, e,
               (f"Cappelli's century label '{dt.split(' (')[0]}' on his 1901 drawing (century -> years by convention)" if cap else
                f"holding library's catalogue date: '{dt.split(' (')[0]}' (century fraction -> years by convention: mid = 1425-1475, early = 1400-1433)"),
               conf, x["licence"], "cropped from scan, thresholded, outline traced" + (" (from Cappelli's drawing)" if cap else ""),
               True, "source crop (image_url) and trace viewed side by side in this audit: data101/verification/apothecary_hand_check.jpg"
               + APOTH_NOTES.get(x["id"], ""),
               meaning=None if x["sign"] in ("other",) else (x["name"] if cap else f"{x['sign']} (shape identification by builder; context reading)"),
               msource=("Cappelli 1901 gloss" if cap else "builder's identification from recipe context (round 61), not stated by the catalogue"),
               dsource=x["page_url"], flags=(["drawing_1901_after_medieval_forms"] if cap else ["century_fraction_convention"]))


APOTH_NOTES = {
    "w683_36r_libra_b": "; trace heavier than the ink (thresholding blots), shape matches",
    "w683_36r_libra_d": "; trace heavier than the ink (thresholding blots), shape matches",
    "w542_84r_zform_a": "; heavy head blob, shape matches",
    "w542_84r_zform_b": "; heavy head blob, shape matches",
    "cap419_dramma_xvf": "; the small dot Cappelli prints left of the sign is not in the trace",
}

def r_alch_unicode(it, alch_ix, plan_ix):
    """Round 99's Unicode comparison set: the data32 alchemical signs plus the seven planet signs, re-posted under its own ids."""
    code = it["id"].split(".", 1)[1]
    if f"alchemical.{code}" in alch_ix:
        return r_alchemical({**it, "id": f"alchemical.{code}"}, alch_ix)
    return r_planetary({**it, "id": f"planetary_zodiac.{code}", "name": it["name"]}, plan_ix)


def r_alch_dated(it, ix):
    """Round 99 dated alchemical signs (Berthelot 1887 plates of Marc. gr. 299, BnF gr. 2325 and 2327)."""
    x = ix[it["svg_path"].rsplit("/", 1)[-1].rsplit(".", 1)[0]]
    apparatus = x.get("category") == "apparatus" or "fig." in x["folio_or_plate_or_page"] and "Planche" not in x["folio_or_plate_or_page"]
    return rec(f"M. Berthelot, {x['source_title']}, {x['folio_or_plate_or_page']}; manuscript: {x['manuscript_or_print']}", x["page_url"],
               x["date_start"], x["date_end"],
               f"manuscript date as given by Berthelot: {x['date_text']}; the image is his 1887 facsimile, not the manuscript", "medium",
               x["licence"], "cropped from scan, thresholded, outline traced (from Berthelot's 1887 facsimile plate)", True,
               "row-by-row check by eye on data99/alchemical_dated/sheet.png (round 99 README)" + (f"; {x['note']}" if x.get("note") else ""),
               meaning=(f"label as written: {x['label_as_written']}" if x.get("label_as_written") else None),
               msource="Berthelot 1887, facing translation of the manuscript's own labels",
               flags=["facsimile_1887_not_manuscript"] + (["apparatus_drawing"] if apparatus else []))


HUDD_CIT = "A. E. Hudd, 'Bristol Merchant Marks', Proceedings of the Clifton Antiquarian Club 7(2) (1911), pp. 97-194"
HUDD_URL = "https://catalog.hathitrust.org/Record/008568066"


def r_hudd(it, hx, ver):
    no = it["id"].split(".", 1)[1]
    x = hx[no]
    s = x["source"]
    v = (ver or {}).get("items", {}).get(str(no), {})
    flags = []
    year = x.get("year")
    conf = "medium"
    basis = f"deed/seal date given in Hudd's entry (matched text: '{x.get('date_text')}'); date of the document, not the origin of the mark"
    if v.get("text_checked"):
        if v.get("year_checked") is not None:
            if year != v["year_checked"]:
                flags.append("year_corrected_from_text")
            year = v["year_checked"]
            conf = "high"
            basis = f"deed/seal date as printed in Hudd's entry (checked against the scan, printed p. {v.get('printed_page') or s.get('text_printed_page')})"
        else:
            if year is not None:
                flags.append("year_removed_not_in_entry")
            year = None
            basis = "no deed/seal year in Hudd's entry (checked against the scan)" + (f": {v['date_note']}" if v.get("date_note") else "")
    elif x.get("abbots_leigh_key") and year is not None and str(year) in x["abbots_leigh_key"].get("text", ""):
        conf = "high"
        basis += "; year agrees with the Abbots Leigh transcription of Hudd's entry"
    elif year is not None:
        flags.append("year_from_ocr_regex_unchecked")
    if year is None and not v.get("text_checked"):
        basis = "no year found in Hudd's entry (OCR text layer; entry not proofread)" if x.get("text") else "no text entry found for this mark"
    name = it["name"]
    if v.get("text_checked"):
        own = v.get("owner_checked")
        ins = v.get("inscription_checked")
        own = None if not own or own.lower().startswith("none") else own
        ins = None if not ins or ins.lower() == "none" else ins
        name = f"Hudd {no}: " + (own or (f"seal legend {ins}" if ins else "owner not named by Hudd"))
        if v.get("index_owner_ok") is False:
            flags.append("owner_corrected_from_text")
    elif x.get("owner") or x.get("inscription"):
        flags.append("name_from_ocr_unchecked")
    ok = v.get("trace_ok")
    flags += [] if ok is True else (["trace_unverified"] if ok is None else ["trace_defect"])
    r = rec(f"{HUDD_CIT}, plate (PDF p. {s.get('plate_pdf_page')}), no. {no}"
            + (f"; entry printed p. {v.get('printed_page') or s.get('text_printed_page')} (PDF p. {s.get('text_pdf_page')})" if s.get("text_pdf_page") else "; no text entry"),
            HUDD_URL + " ; Google Books kshBAQAAMAAJ", year, year, basis, conf, "public domain (Hudd d. 1920; published 1911); tracing adds no claim",
            "traced by agent from scan: OpenCV contour trace of a 600 dpi plate crop", ok is True,
            (v.get("trace_note") or ("checked against the plate scan" if ok else "")) if ok is not None else "not checked against the plate",
            meaning=None, msource=None, flags=flags)
    return r, name


def badge(r):
    a, b = r["date_start"], r["date_end"]
    if a is None and b is None:
        return "undated"
    t = str(a) if a == b or b is None else (str(b) if a is None else f"{a}-{b}")
    return ("c." + t + "?") if r["date_confidence"] == "low" else t


def legacy_date(r):
    """The free-text 'date' kept for older readers (and the sync tool's 'date:' tag), rewritten to agree with the fields."""
    return f"{badge(r)}: {r['date_basis']} [confidence: {r['date_confidence']}; pre1450: {r['pre1450']}]"[:400]


# ---------------------------------------------------------------- main

SETS32 = {
    "alchemical": ("data32/alchemical/index.json", r_alchemical),
    "planetary_zodiac": ("data32/planetary_zodiac/index.json", r_planetary),
    "apothecary": ("data32/apothecary/index.json", r_apothecary),
    "scribal_abbreviation": ("data32/scribal_abbreviation/index.json", r_scribal),
    "tironian": ("data32/tironian/index.json", r_tironian),
    "cistercian": ("data32/cistercian/index.json", r_cistercian),
    "runes": ("data32/runes/index.json", r_runes),
    "masons_grids": ("data32/masons_grids/index.json", r_grids),
    "gothic_textura_fonts": ("data45/gothic_textura_fonts/index.json", r_textura),
    "gothic_fraktur_fonts": ("data45/gothic_fraktur_fonts/index.json", r_fraktur),
    "neumes_square_greciliae": ("data45/neumes_square_greciliae/index.json", r_square_neumes),
    "neumes_adiastematic": ("data45/neumes_adiastematic/index.json", r_adiastematic),
    "freemasonic_later": ("data45/freemasonic_later/index.json", r_freemasonic),
}

# Sets with no set file (posted by the sync tool from results30/): set-level defaults.
VOYNICH_GLYPH_SETS = {
    "voynich-glyphs": "traced by agent from scan: canonical master built from aligned main-text crops (results30/v2, tools/glyphs/eva_canon.py)",
    "voynich-parts": "traced by agent from scan: parts cut from the canonical traced glyphs by region rules",
    "voynich-glyphs-v1": "traced by agent from scan: round 30 v1 glyph traces",
    "voynich-parts-v1": "traced by agent from scan: round 30 v1 parts",
    # round 95 font v3 (results95/font_v3): glyphs rendered from fonts built from the traced masters, one per scribal hand
    "voynich-glyphs-v3": "rendered from font: VoynichWorkshop v3 (round 95), built from traced glyph masters",
    **{f"voynich-glyphs-v3-hand{h}": f"rendered from font: VoynichWorkshop-Hand{h} v3 (round 95), built from traced glyph masters of hand {h}"
       for h in range(1, 6)},
}


NO_RULE = []


def main():
    ver_r = load_verify("rziha_verify.json")
    ver_h = load_verify("hudd_verify.json")
    out = {}
    names_changed = []
    sets = jload("data32/symbollab_sets.json")
    for s in sets:
        sid = s["set_id"]
        recs = {}
        if sid in SETS32:
            rel, fn = SETS32[sid]
            ix = by_id(rel)
            for it in s["items"]:
                recs[it["id"]] = fn(it, ix)
        elif sid == "cappelli_abbrev_signs":
            ix = by_id("data45/cappelli_abbrev_signs/index.json")
            vc = load_verify("cappelli_verify.json")
            vc = {v["id"]: v for v in vc["items"]} if vc else {}
            man = load_verify("cappelli_manual.json")
            for v in (man or {}).get("items", []):
                vc[v["id"]] = {**vc.get(v["id"], {}), **v}  # read by hand: overrides
            vc = vc or None
            rt = BASE / "data101/cappelli_retrace/index.json"
            retraced = {r["id"]: r for r in json.loads(rt.read_text())["items"]} if rt.exists() else {}
            for it in s["items"]:
                r = r_cappelli(it, ix, vc)
                if it["id"] in retraced:
                    # re-traced with the superscript stroke (scripts101/1002_cappelli_retrace.py), checked on its sheet
                    it["svg_path"] = "../data101/cappelli_retrace/" + retraced[it["id"]]["svg"]
                    r["produced"] = ("traced by agent from scan: re-cut from the page image including the mark above the letter "
                                     "(scripts101/1002_cappelli_retrace.py)")
                    r["verified"] = True
                    r["verified_note"] = ("re-trace compared with the page image on data101/cappelli_retrace/sheet.png "
                                          "(page | old trace | new trace); the superscript stroke is now included")
                    r["flags"] = sorted((set(r["flags"]) - {"trace_defect"}) | {"retraced_superscript_restored"})
                recs[it["id"]] = r
        elif sid == "alchemical_unicode":
            a_ix, p_ix = by_id("data32/alchemical/index.json"), by_id("data32/planetary_zodiac/index.json")
            for it in s["items"]:
                recs[it["id"]] = r_alch_unicode(it, a_ix, p_ix)
        elif sid in ("alchemical_dated_pre1450", "alchemical_dated_later"):
            ix = {x["id"]: x for x in jload("data99/alchemical_dated/index.json")}
            for it in s["items"]:
                recs[it["id"]] = r_alch_dated(it, ix)
        elif sid == "masons_marks":
            ix = by_id("data32/masons_marks/index.json")
            for it in s["items"]:
                recs[it["id"]] = r_masons(it, ix, ver_r)
        elif sid == "voynich_drawn_objects":
            ix = {e["id"]: e for e in jload("data56/objects/index.json")["entries"]}
            for it in s["items"]:
                recs[it["id"]] = r_drawn_objects(it, ix)
        elif sid == "apothecary_handwritten":
            ix = by_id("data61/apothecary_hand/index.json")
            for it in s["items"]:
                recs[it["id"]] = r_apoth_hand(it, ix)
        else:
            print(f"no provenance rule for set {sid} ({len(s['items'])} items): left without fields")
            NO_RULE.append((sid, len(s["items"])))
            continue
        for it in s["items"]:
            r = recs[it["id"]]
            if sid == "planetary_zodiac" and it["id"].endswith("jupiter_4form"):
                new = "Jupiter, 4-like form (builder's schematic, not a facsimile)"
                if it["name"] != new:
                    names_changed.append((sid, it["id"], it["name"], new))
                    it["name"] = new
            it.update(r)
            it["date"] = legacy_date(r)
        out[sid] = recs
    (BASE / "data32/symbollab_sets.json").write_text(json.dumps(sets, ensure_ascii=False, indent=1) + "\n")

    # Hudd
    hrel = "data31/merchant_marks/symbollab_set.json"
    hraw = jload(hrel)
    hset = hraw[0] if isinstance(hraw, list) else hraw
    hx = {str(m["hudd_no"]): m for m in jload("data31/merchant_marks/index.json")["marks"]}
    recs = {}
    for it in hset["items"]:
        r, name = r_hudd(it, hx, ver_h)
        if name != it["name"]:
            names_changed.append((hset["set_id"], it["id"], it["name"], name[:120]))
            it["name"] = name[:120]
        it.update(r)
        it["date"] = legacy_date(r)
        recs[it["id"]] = r
    out[hset["set_id"]] = recs
    (BASE / hrel).write_text(json.dumps(hraw, ensure_ascii=False, indent=1) + "\n")

    set_defaults = {sid: rec("Yale, Beinecke MS 408 (Voynich MS), main-text glyphs (aligned crops of the Beinecke scans)", VMS_URL, 1404, 1438,
                             VMS_DATE, "medium", VMS_LIC, prod, False,
                             "glyph quality is graded in the round 30 manifest tags; no per-glyph check against the folio in this audit",
                             flags=["vellum_date_not_ink_date"]) for sid, prod in VOYNICH_GLYPH_SETS.items()}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "provenance_index.json").write_text(json.dumps(
        {"schema": "data101/provenance/SCHEMA.md", "built_by": "scripts101/1001_provenance.py", "fields": FIELDS,
         "set_defaults": set_defaults, "items": out}, ensure_ascii=False, indent=0) + "\n")
    write_audit(sets, hset, out, set_defaults, names_changed, ver_r, ver_h)


# ---------------------------------------------------------------- audit

BLOCKING = {"trace_unverified", "trace_defect", "name_from_ocr_unchecked", "year_from_ocr_regex_unchecked", "meaning_ocr_unchecked",
            "date_unsourced", "meaning_unverifiable", "period_form_not_documented", "schematic_not_facsimile", "date_range_builder_summary"}
FIXED = {"retraced_superscript_restored", "owner_corrected_from_text", "style_corrected_from_plate_heading", "meaning_corrected_from_scan", "relabelled", "year_corrected_from_text", "year_removed_not_in_entry", "meaning_removed_unsourced"}


def classify(r):
    f = set(r["flags"])
    if not r["citation"] or not r["licence"] or not r["produced"]:
        return "flagged"
    if f & BLOCKING or not r["verified"]:
        return "flagged"
    if f & FIXED:
        return "fixed"
    return "compliant"


def verified_first():
    man = load_verify("cappelli_manual.json")
    v = next((x for x in (man or {}).get("items", []) if x["id"].endswith("pXXXI_04")), None)
    if not v:
        return []
    return ["## Verified first: pXXXI_04", "",
            "`cappelli_abbrev_signs:pXXXI_04` (two hooked e-shaped letters side by side). Read from Cappelli, *Lexicon abbreviaturarum* "
            "(Leipzig 1901), Internet Archive `lexiconabbreviat00capp`, page image n36 = printed p. XXXI "
            "(https://archive.org/details/lexiconabbreviat00capp/page/n36).", "",
            "- **What Cappelli prints:** the sign `e e` with a small hooked stroke above each e, glossed **\"= esse. - Z. B.:\"**; "
            "the example on the next line is `d` + the same `e e` with the strokes, and a stroke over the final `t`, **= deessent**.",
            "- **Where:** p. XXXI, single list (sign left, reading right), 5th entry, after the d-entries (decernimus, derelicto, creditur) "
            "and before the f-entries (feriis, frequenter, fervet, firmum).",
            "- **Section of the introduction:** the 'third sign' (p. XXIX: *Das dritte Zeichen ist nichts andres als eine schraege Linie ...*). "
            "At p. XXX Cappelli turns to *ein Zeichen, das die Anfangs- oder mittleren Buchstaben der Woerter schneidet oder ueber ihnen steht* "
            "and gives *eine alphabetische Liste derselben* (pp. XXX-XXXI): b..., c..., d..., **e = esse**, f..., g....",
            "- **So the small strokes ABOVE the e's are the abbreviation sign itself.** Our first trace had only the two e's: the crop box "
            "(y 980-1027 on the page image) cut the strokes off, and the coarse polygon flattened the e's. Image of the fault: "
            "`data101/verification/cappelli_pXXXI_04_check.png` (top: old trace; middle: old crop; bottom: the printed sign).",
            "- **Re-traced (2026-11-22):** `scripts101/1002_cappelli_retrace.py` re-cut it from the page image with both hooked strokes "
            "(new file `data101/cappelli_retrace/svg/pXXXI_04.svg`, bounding box x 141-223, y 930-1022 on page image n36), together with the "
            "other seven Cappelli signs that had lost their superscript mark (pXXVI_15, pXXVII_01, pXXVII_03, pXXXIII_07, pXXXV_06, pXXXV_08, "
            "pXXXV_09). Checked on `data101/cappelli_retrace/sheet.png` (page | old trace | new trace); now verified.",
            "- The old meaning tag (`OCR gloss: \u20acSS6.2\u2014 \"1D.`) was OCR garbage; replaced by the printed reading.", ""]


def write_audit(sets, hset, out, set_defaults, names_changed, ver_r, ver_h):
    names = {s["set_id"]: s["name"] for s in sets}
    names[hset["set_id"]] = hset["name"]
    L = ["# Symbol Lab provenance audit (round 101, part A)", ""] + verified_first() + ["",
         "Built by `scripts101/1001_provenance.py` (do not edit by hand). Issues #183, #181.", "",
         "Standard (Owner): [project hypothesis, see Research Questions in the ledger] Every sign must carry a specific "
         "citation and stable URL, a date only where a source gives one (with basis and confidence; pre1450 yes/no/unknown), the licence of "
         "the image, how it was produced, whether it was checked against its source image, and a meaning only where a cited source states it.",
         "", "Field contract: `data101/provenance/SCHEMA.md`. Records: inline in `data32/symbollab_sets.json` and "
         "`data31/merchant_marks/symbollab_set.json`, and in `data101/provenance/provenance_index.json`.", "",
         "## How items are classed", "",
         "- **compliant**: all fields present, image verified against its source (or a font rendering), no open flag.",
         "- **fixed**: compliant after a correction in this audit (relabelled, year corrected from Hudd's printed text, unsourced meaning removed).",
         "- **flagged**: still short of the standard; the flags say why. Flagged items stay in the Lab with an `unverified` badge and are hidden "
         "by the `verified only` filter when `verified` is false.", "",
         "pre1450 rule: `yes` if the dated range lies wholly before 1450, or is a documented use span starting before 1450 with high/medium "
         "confidence; `no` if it starts in or after 1450; otherwise `unknown`. A font rendering counts as verified (it is the font's outline) but "
         "carries `modern_font_form` when the font is a modern design of a historic sign: it says nothing about the period shape.", "",
         "## Per set", "",
         "| Set | Items | Dated | pre1450 yes / no / unknown | Verified | Compliant | Fixed | Flagged |", "|---|---|---|---|---|---|---|---|"]
    detail = []
    tot = Counter()
    for sid, recs in out.items():
        c = Counter(classify(r) for r in recs.values())
        p = Counter(r["pre1450"] for r in recs.values())
        dated = sum(1 for r in recs.values() if r["date_start"] is not None)
        verified = sum(1 for r in recs.values() if r["verified"])
        n = len(recs)
        L.append(f"| {sid} | {n} | {dated} | {p['yes']} / {p['no']} / {p['unknown']} | {verified} | {c['compliant']} | {c['fixed']} | {c['flagged']} |")
        tot.update({"n": n, "dated": dated, "verified": verified, "yes": p["yes"], "no": p["no"], "unknown": p["unknown"], **c})
        fl = Counter(f for r in recs.values() for f in r["flags"])
        flagged = [k for k, r in recs.items() if classify(r) == "flagged"]
        detail += ["", f"### {sid}: {names.get(sid, '')}", "",
                   "Flags: " + (", ".join(f"`{f}` {k}" for f, k in fl.most_common()) or "none"), ""]
        if flagged:
            reasons = defaultdict(list)
            for k in flagged:
                r = recs[k]
                why = sorted(set(r["flags"]) & BLOCKING) or (["not verified"] if not r["verified"] else ["missing field"])
                reasons[", ".join(why)].append(k)
            for why, ks in sorted(reasons.items(), key=lambda kv: -len(kv[1])):
                shown = ", ".join(f"`{k}`" for k in ks[:60])
                detail.append(f"- {why} ({len(ks)}): {shown}{' ...' if len(ks) > 60 else ''}")
    L.append(f"| **total** | {tot['n']} | {tot['dated']} | {tot['yes']} / {tot['no']} / {tot['unknown']} | {tot['verified']} | "
             f"{tot['compliant']} | {tot['fixed']} | {tot['flagged']} |")
    L += ["", "Voynich glyph sets posted from `results30/` (no set file) get set-level records (`set_defaults` in the provenance index): "
          + ", ".join(f"`{k}`" for k in set_defaults) + ": date 1404-1438 (vellum radiocarbon, medium), produced = traced by agent, "
          "verified = false (no per-glyph check against the folio in this audit).", ""]
    if NO_RULE:
        L += ["**Sets without a provenance rule (no fields; shown undated and unverified in the Lab):** "
              + ", ".join(f"`{a}` ({n})" for a, n in NO_RULE), ""]
    L += ["## Specific findings", "",
          "- **Hudd (Bristol merchants' marks):** owner names and inscriptions in the index are regex extractions from Google Books OCR. "
          + (f"Visual check of {sum(1 for v in ver_h['items'].values() if v.get('text_checked'))} entries against the scan was used "
             "(data101/verification/hudd_verify.json); names and years were taken from the printed text where checked. " if ver_h else
             "No proofreading against the scan was available; all OCR names are flagged. ")
          + "Years not proofread but confirmed by the Abbots Leigh transcription (nos. 34-123) are high confidence; other OCR years are medium and flagged.",
          "- **Rziha masons' marks:** the plates print style headings only (Romanisch, Gothisch, ...); the year ranges are a flagged convention "
          "(confidence low), so most Gothic marks are pre1450 `unknown`. Romanesque and Roman marks fall wholly before 1450 and are `yes` on "
          "that convention. " + ("Plate-by-plate visual checks: data101/verification/rziha_verify.json." if ver_r else "Tracings not visually checked."),
          "- **Hudd, checked against the scan (data101/verification/hudd_verify.json):** all 488 traces viewed beside their plate crops "
          "(476 ok; 12 defective: 21 and 22 miss the star / box-and-cross above the mark, and the plate ring was not removed on 81, 169-172, 219, "
          "259, 445, 467, 468, 478, 483). Hudd's printed entry read for 288 marks (including every mark the index dated before 1450)"
          ": 103 index owners were wrong or missing and 35 index years wrong. Examples: 51 is Gilbert le Proute, not Roger; 57's seal "
          "date is 1346 (1373 is a later use); 131-133, 136 and 141 are 1392; 410-424 are bale marks of 1751 (the index had Roger Palmer, 1253); "
          "55, 67, 70, 118 and 458 carry mayoralty, will or biographical years, not seal dates, so their date is removed. Names now come from "
          "the printed entry ('Hudd N: owner'); marks 234-405, 432-438 and 463-483 (all 1450 or later) were not proofread and stay flagged.",
          "- **Rziha, checked against the plates (data101/verification/rziha_verify.json):** all 66 plates and all 1,136 traces viewed: "
          "1,072 ok, 64 defective (split or merged marks, shield outlines instead of the mark on plates 1, 6, 11, 28, 37, 45, lost dotted arcs, "
          "plate 65 Byzantine fragments). Some printed marks were never extracted (e.g. Nr 100, 198, 530, 712, 978, dotted marks on plate 58). "
          "Rziha prints only five years, all in building sub-headings: 1473 (Altmuenster portal) and 1498 (Aussee) and 1561 (Hofgastein) on "
          "plate 9, 1396 (Gruft des St. Adalbert, Prague) on plate 13, 1470 (Kaefermarkt) on plate 23; marks in those groups (matched by "
          "their OCR'd printed Nr, duplicates skipped) now carry that year (medium). Plate 57 Nr 977 is Romanesque (Gelnhausen), not Renaissance.",
          "- **Planetary/zodiac:** the shapes are modern Noto forms; period forms are not documented in this set (flag "
          "`period_form_not_documented`). Traced 15th-c. forms belong in the period set `astro_planetary_forms_15c`.",
          "- **Jupiter 4-form:** relabelled 'Jupiter, 4-like form (builder's schematic, not a facsimile)', date removed, meaning removed; "
          "it was drawn from a verbal description, not from a manuscript.",
          "- **Alchemical (Unicode):** dated by the source tables of the Unicode repertoire, 1620-1720 (Newman et al. 2009, N3584, p. 2); "
          "pre1450 `unknown` because individual signs may be older and were not checked.",
          "- **Gothic fonts:** modern typefaces; no period date except UnifrakturMaguntia (modelled on the Gutenberg B42 type, 1454-55, "
          "pre1450 `no`). Fraktur is a post-1450 tradition (`no`).",
          "- **Cappelli signs:** 1901 drawings; meaning glosses are OCR, flagged until proofread.",
          "- **Secondary dating:** cistercian, runes, tironian, scribal abbreviations and square neumes are dated from Wikipedia (secondary), "
          "confidence low and flagged `date_secondary_source`; this is honest but not 'heavy research'. Primary-source dating is the open work.", ""]
    if names_changed:
        L += ["## Names changed", ""] + [f"- `{sid}:{iid}`: '{a}' -> '{b}'" for sid, iid, a, b in names_changed[:300]]
        if len(names_changed) > 300:
            L.append(f"- ... and {len(names_changed) - 300} more (see git diff)")
        L.append("")
    L += ["## Flagged items by set"] + detail + [""]
    (BASE / "data32/SYMBOL_PROVENANCE_AUDIT.md").write_text("\n".join(L))
    print("\n".join(L[L.index("## Per set"):L.index("## Per set") + 4 + len(out)]))


if __name__ == "__main__":
    main()
