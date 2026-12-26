# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 56: merge the by-eye catalogue parts (data56/objects/raw/*.json) into data56/objects/catalogue_eye.json.

Run before 561_build.py.  What it does, and nothing else:
- renumbers ids uniformly as PAGE_NN (reading order as entered), PAGE_mNN for margin-column characters, and
  rewrites adjacent_to to the new ids;
- drops entries that are text, not drawn objects: folio numerals (later foliation) and a text-initial flourish;
- drops one Owner link that is not an object (note 3, an anatomical tag on a zodiac body; the builder still records any pin
  inside a box in owner_pins_inside);
- records the cataloguing part and how that part filled adjacent_to (adjacency_method);
- clamps boxes to [0, 1].
"""
import json, pathlib, collections

BASE = pathlib.Path(__file__).resolve().parent.parent
RAW = BASE / "data56" / "objects" / "raw"
OUT = BASE / "data56" / "objects" / "catalogue_eye.json"

PARTS = {  # part -> pages, cataloguing note, how adjacent_to was filled
    "bath1": ("f75r-f77r", "by eye: neighbouring figures"),
    "bath2": ("f77v-f79v", "proximity: held/worn objects of another holder within ~0.2 x and ~0.12 y"),
    "bath3": ("f80r-f82r", "by eye, partly by holder distance"),
    "bath4": ("f82v-f84v", "holder-box distance: two nearest neighbouring holders (crowns: same pool)"),
    "zod1": ("70v-part, 70v-part-2, f71r, 71v-and-72r", "ring order: neighbours by angle within a ring"),
    "zod2": ("72v-part, 72v-part-2, f73r, f73v", "ring order: neighbours by angle within a ring"),
    "pharma": ("pharmaceutical f88r-f102v", "by eye: neighbouring containers in a row/column (not figures)"),
    "rosettes": ("rosettes foldout", "none"),
    "misc": ("f1r, f57v, f116v, f49v, f66r, f75v, f76r margins", "by eye where given"),
}
DROP = {("bath1", "f77r_02"): "folio numeral '77' (later foliation), text",
        ("bath1", "f76r_01"): "text-initial flourish on line 1 (a gallows of the text), text",
        ("rosettes", "p86v_14"): "scratched numeral in lower margin (foliation), text"}
SOURCES = {
    "workshop_annotations": "var/workshop.db table annotations, opened read-only: 34 pinned notes by owner (f76v 14, f77r 13, "
        "f77v 4, f66r 2, 71v-and-72r 1). Every drawn object he pinned on the catalogued pages is an entry; the link is "
        "owner_annotation (cataloguer) and owner_pins_inside (any pin inside the box). Snapshot: owner_annotations.json.",
    "workshop_palette": "records collection 'preset', key 'palette' (tag groups Common/Figures/Items/Hair/Water/Plants and "
        "the Woman/Spout/Pool/Plant templates). Its object tags (crown, headscarf, ring, cross, cup, star, pipe, spout, "
        "instrument, 'items: wheat', 'items: lyre') set the object types catalogued; subtypes are kept shape-neutral.",
    "results26_f1r_red": "results26/f1r_red_marks.json: the four f1r red components (full-res px boxes) became the f1r "
        "red_mark entries. Its book-wide search found no other mark above IoU 0.40 with the f1r V templates, so no "
        "other page was given a 'V' entry from it.",
    "results26_f57v_symbols": "results26/f57v_symbols/positions.json: the 4 x 18 ring-3 glyph boxes give the four ring-repeat "
        "entries on f57v (hulls of the page_bbox values); the glyphs themselves stay in results26.",
    "results26_f76v_object": "results26/f76v_object: the red held object and its comparison sheet; catalogued here as the f76v "
        "held red object with the same shape-only description, plus the f80v and f82r tubes it was compared with.",
    "results35": "results35/locations.json boxes are text glyphs (odd @-codes) and are not drawn objects. Cross-references "
        "only: G6 (@252 = @253) is the f1r thick red two-armed mark (the f1r red_mark entries); G4 includes @192, the "
        "f49v margin mark (an f49v margin_sign entry).",
    "data24_paint_map": "scripts24/paintlib24.classify (the data24 paint classifier) gives paint_shares inside each box. "
        "data24/later_writings.json gave the f116v, f1r margin, f49v, f66r, f76r and f57v-corner targets.",
    "round29_openers": "Round 29 'opener marks' are paragraph-initial gallows, i.e. text glyphs; not catalogued as objects.",
    "round40_margins": "Round 40 margin sequences (results40/sequences.json; f49v, f66r, f76r, f75v): one margin_sign per mark, "
        "boxed by eye. f75v: the marks sit at the right end of its text lines, not the left margin.",
    "issue109": "No earlier data for the zodiac figures' held items; every held star on the zodiac pages is an entry here "
        "(colour by eye plus paint_shares).",
}
UNLINK = {("zod1", "71v-and-72r_60"): 3}


def main():
    entries, dropped, mapping = [], [], {}
    for part in PARTS:
        for e in json.load(open(RAW / f"{part}.json")):
            key = (part, e["id"])
            if key in DROP:
                dropped.append({"part": part, "old_id": e["id"], "page": e["page"], "why": DROP[key]})
                continue
            if UNLINK.get(key) == e.get("owner_annotation"):
                e["owner_annotation"] = None
            e["_part"] = part; e["_old"] = e["id"]
            entries.append(e)
    counter = collections.Counter()
    for e in entries:
        m = e["type"] == "margin_sign" and "_m" in e["_old"]
        counter[(e["page"], m)] += 1
        new = f"{e['page']}_{'m' if m else ''}{counter[(e['page'], m)]:02d}"
        mapping[(e["_part"], e["_old"])] = new
    out = []
    for e in entries:
        part = e.pop("_part"); old = e.pop("_old")
        adj = [mapping[(part, a)] for a in (e.get("adjacent_to") or []) if (part, a) in mapping]
        e = {**e, "id": mapping[(part, old)], "adjacent_to": adj, "catalogued_by": f"round56/{part}",
             "cataloguer_id": old, "adjacency_method": PARTS[part][1]}
        e["bbox"] = [round(min(1.0, max(0.0, v)), 4) for v in e["bbox"]]
        if e.get("holder_bbox"):
            e["holder_bbox"] = [round(min(1.0, max(0.0, v)), 4) for v in e["holder_bbox"]]
        out.append(e)
    json.dump({"note": "By-eye catalogue, round 56. Merged from data56/objects/raw by scripts56/563_merge_eye.py.",
               "parts": {k: {"pages": v[0], "adjacency_method": v[1]} for k, v in PARTS.items()},
               "dropped": dropped, "sources": SOURCES, "entries": out},
              open(OUT, "w"), indent=1, ensure_ascii=False)
    print(len(out), "entries;", len(dropped), "dropped")


if __name__ == "__main__":
    main()
