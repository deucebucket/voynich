# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 56: write data56/objects/README.md from index.json and adjacency.json (counts are never typed by hand)."""
import json, pathlib, collections

BASE = pathlib.Path(__file__).resolve().parent.parent
OBJ = BASE / "data56" / "objects"


def table(rows, head):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    idx = json.load(open(OBJ / "index.json"))
    adj = json.load(open(OBJ / "adjacency.json"))["pairs"]
    cat = json.load(open(OBJ / "catalogue_eye.json"))
    E = idx["entries"]; c = idx["counts"]
    byid = {e["id"]: e for e in E}
    types = sorted(c["by_type"])
    secs = sorted(c["by_section"])
    st = [[s] + [c["by_section_type"][s].get(t, 0) for t in types] + [c["by_section"][s]] for s in secs]
    st.append(["**all**"] + [c["by_type"][t] for t in types] + [c["n"]])
    pages = collections.OrderedDict()
    for e in E:
        pages.setdefault(e["page"], collections.Counter())[e["type"]] += 1
    prow = [[p, e_sec, sum(cn.values()), ", ".join(f"{t} {n}" for t, n in cn.most_common())]
            for p, cn in pages.items() for e_sec in [next(x["section"] for x in E if x["page"] == p)]]
    parts = c["mark_parts"]
    r41 = idx["round41_codes"]
    part_rows = [[p, r41.get(p, p), n, ", ".join(sorted({byid[e['id']]['section'] for e in E if p in e['mark_parts']}))]
                 for p, n in parts.items()]
    sub = collections.Counter((e["section"], e.get("subtype", "")) for e in E)
    held_nonstar = [p for p in adj if not p["both_star"] and "held_object" in (p["a_type"].split("/")[0], p["b_type"].split("/")[0])]
    worn_worn = collections.Counter(p["page"] for p in adj if p["a_type"].startswith("worn_item") and p["b_type"].startswith("worn_item"))
    star_pairs = collections.Counter(p["page"] for p in adj if p["both_star"])
    pair_rows = [[p["page"], f"{p['a']} ({p['a_type']}; {', '.join(p['a_parts'])})",
                  f"{p['b']} ({p['b_type']}; {', '.join(p['b_parts'])})", "+".join(p["source"]),
                  ", ".join(p["parts_shared"]) or "-"] for p in held_nonstar]
    owner = [e for e in E if e.get("owner_annotation") or e.get("owner_pins_inside")]
    L = []
    L.append("# data56/objects: drawn objects and odd marks (round 56, issues #181 #109 #165)\n")
    L.append("Descriptive catalogue only. No meanings are assigned, no statistic is computed. Every description is "
             "shape only. The mark-part tags say that a part of the drawing has the stroke shape of a round-41 "
             "merchant-mark part; they do not say the drawing is a mark.\n")
    L.append("**Owner (verbatim):** [project hypothesis, see Research Questions in the ledger]\n")
    L.append("Context: he matched Hudd merchant mark 93 (a B with a feathered arrow, Bristol 1375; "
             "`data31/merchant_marks/marks/93.png`) turned sideways, which he compared to a lyre with a sprig; on f76v one woman holds a "
             "red lyre-like object and the woman next to her holds a sprig (his workshop notes 20-24). The idea to test "
             "later: do held objects and odd marks decompose into merchant-mark parts, with matching pairs drawn near "
             "each other? This folder is the input for that test, not the test.\n")
    L.append("## Files\n")
    L.append("- `index.json`: every entry with its box, holder, hand, colour, description, mark-part tags, paint shares, "
             "crop/trace paths and Owner links; plus counts and the list of sources harvested.\n"
             "- `catalogue_eye.json`: the by-eye input (merged by `scripts56/563_merge_eye.py` from `raw/*.json`, one "
             "file per cataloguing part). `raw/` keeps the parts exactly as made.\n"
             "- `crops/<id>.png`: the box cut from the page image (longest side at most 480 px, 128-colour PNG).\n"
             f"- `svg/<id>.svg`: ink/paint outline traces, only where the trace is clean ({c['clean_svg']} of {c['n']}: "
             "small box, confident entry, 2-40% ink, at most 25 parts). `lab/<id>.svg`: the Symbol Lab item (the trace "
             "if clean, else the crop embedded as an image).\n"
             "- `adjacency.json`: pairs of objects held or worn by neighbouring figures (rules below).\n"
             "- `owner_annotations.json`: snapshot of the workshop's pinned notes (read-only copy).\n"
             "- `workshop_notes.json`: workshop note id per object (one pinned note per object, author agent:workshop-sync).\n"
             "- Contact sheets: `results56/objects_<section>.png`.\n"
             "- Symbol Lab: set `voynich_drawn_objects` in `data32/symbollab_sets.json`.\n")
    L.append("Build: `python3 scripts56/563_merge_eye.py && python3 scripts56/561_build.py && python3 scripts56/564_readme.py`; "
             "`scripts56/562_push_notes.py` pins the notes (idempotent). Viewing aid used for the boxes: "
             "`scripts56/560_view.py`.\n")
    L.append("## Method\n")
    L.append("- Pages: bath/biological f75r-f84v; zodiac 70v-part to f73v; rosettes foldout (85r/86v parts and 85v-86r); "
             "pharmaceutical containers f88r-102v; f1r; f57v; f116v; margin columns of f49v, f66r, f75v, f76r.\n"
             "- Boxes by eye on gridded page images (normalised coordinates, fractions of the full-resolution image "
             "in `library/manuscripts/voynich/source/`, the same images the workshop serves), checked on box-overlay "
             "sheets. Nine cataloguing parts; each entry keeps `catalogued_by` and its part's `cataloguer_id`.\n"
             "- `hand` is the side as seen by the viewer (`viewer-left`/`viewer-right`), not the figure's anatomical hand.\n"
             "- `colour` is the cataloguer's reading; `paint_shares` is the data24 paint classifier over the whole box "
             "(object plus background).\n"
             "- Mark-part vocabulary: round 41 (`scripts41/PREREG41_MARK_PARTS.md`), long names; `free_cross` = round-41 "
             "`xf`, `crescent` = `cres`. Conservative: a part is tagged only where a stroke plausibly has that shape in "
             "some rotation; `none` otherwise.\n")
    L.append("## Counts by section and type\n")
    L.append(table(st, ["section"] + types + ["total"]) + "\n")
    L.append("## Counts by page\n")
    L.append(table(prow, ["page", "section", "n", "types"]) + "\n")
    L.append("## Most frequent subtypes (shape nouns) by section\n")
    for s in secs:
        top = [(k[1], n) for k, n in sub.most_common() if k[0] == s][:12]
        L.append(f"- **{s}**: " + ", ".join(f"{k} {n}" for k, n in top))
    L.append("")
    L.append("## Mark-part tags\n")
    L.append(f"{c['entries_with_any_part']} of {c['n']} entries carry at least one part tag other than `none`. Counts are "
             "entries carrying the tag (an entry may carry several). Note: `star` is mostly the zodiac held stars; "
             "stars are a round-41 part in their own right.\n")
    L.append(table(part_rows, ["tag", "round-41 code", "entries", "sections"]) + "\n")
    L.append("## Adjacency pairs (input for a future preregistered pairing test; no statistics here)\n")
    L.append("A pair is two objects held or worn by neighbouring figures on one page. `eye` = listed by the cataloguer "
             "(methods differ by part, see `catalogue_eye.json` `parts`: by eye on f75r-f77r; proximity rules on "
             "f77v-f84v; ring order on the zodiac); `geom` = mutual-nearest holders whose boxes are within 0.02 "
             "(normalised), at least one item held. Before any test these rules must be fixed in a preregistration, with "
             "a shuffle null over holders; nothing below is evidence of pairing.\n")
    L.append(f"Total pairs: {len(adj)}; both items held: {c['adjacency_pairs_both_held']}; star-star pairs (zodiac "
             f"neighbours both holding stars): {sum(star_pairs.values())} "
             f"({', '.join(f'{p} {n}' for p, n in star_pairs.items())}).\n")
    L.append(f"Worn-worn pairs (neighbouring crowns/headcloths, no held item): {sum(worn_worn.values())} "
             f"({', '.join(f'{p} {n}' for p, n in worn_worn.items())}); listed in `adjacency.json`.\n")
    L.append(f"Pairs with at least one held item that are not star-star ({len(held_nonstar)}), with each item's part tags "
             "and the tags they share:\n")
    L.append(table(pair_rows, ["page", "a", "b", "source", "shared parts"]) + "\n")
    L.append("## Owner's pinned notes\n")
    L.append(f"{len(owner)} entries are linked to one of his notes (cataloguer link or a pin inside the box): "
             + ", ".join(f"{e['id']} ({'/'.join(str(x) for x in sorted(set(e.get('owner_pins_inside') or []) | ({e['owner_annotation']} if e.get('owner_annotation') else set())))})"
                         for e in owner) + ".\n")
    L.append("## Sources harvested\n")
    for k, v in cat["sources"].items():
        L.append(f"- **{k}**: {v}")
    L.append("")
    if cat.get("dropped"):
        L.append("Dropped as text, not drawn objects: " + "; ".join(f"{d['page']} {d['old_id']} ({d['why']})" for d in cat["dropped"]) + ".\n")
    L.append("## Limits\n")
    L.append("- One pass by eye per page, nine cataloguers, no second blind pass; boxes on long thin pipes include text; "
             "zodiac holder boxes are mostly estimated from the star position (low confidence), so `geom` pairs there "
             "rest on ring order more than on drawn bodies.\n"
             "- Coverage is uneven: dense crowns/headbands are complete on f84r/f84v and f80r-f82r, partial on the zodiac "
             "wheels; plain pipe segments and large pools are left out by rule.\n"
             "- Part tags were assigned by cataloguers who knew the merchant-mark idea; they are a candidate list, "
             "not measurements, and must be re-labelled blind before any test.\n")
    (OBJ / "README.md").write_text("\n".join(L))
    print("README written", len(L))


if __name__ == "__main__":
    main()
