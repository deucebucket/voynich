#!/usr/bin/env python3
"""Round 24 / issue #160 part 1: inventory of writing in MS 408 that is not by scribes 1-5 (later additions).
Entries are transcribed from published sources (cited per entry) and cross-checked against data/eva_words.jsonl.
No text statistics.  Output: data24/later_writings.json"""
import json, pathlib, collections
BASE = pathlib.Path(__file__).resolve().parent.parent
S_NU = "https://voynich.nu/writing.html"        # R. Zandbergen, 'Writing in the MS' (fetched 2026-11-21)
S_WIKI = "https://en.wikipedia.org/wiki/Voynich_manuscript"   # f1r margin (L. Fagin Davis), folio numbers
S_TILT = "https://apps.dtic.mil/sti/pdfs/ADA070618.pdf"       # J. Tiltman 1967: 'a small number of later additions (not in the unknown script)'
S_STOLFI = "https://ic.unicamp.br/~stolfi/voynich/Notes/040/html/f116v.htm"  # J. Stolfi, f116v
S_NINJA = "https://www.voynich.ninja/printthread.php?tid=5123"  # forum, speculation only

E = []
def add(id, type, page, position, script, readings, source, date_hand, in_eva, confidence, notes="", eva_tokens=None):
    E.append(dict(id=id, type=type, page=page, position=position, script=script, published_readings=readings,
                  sources=source if isinstance(source, list) else [source], suggested_date_or_hand=date_hand,
                  in_eva_transcription=in_eva, confidence=confidence, notes=notes))

# --- zodiac month names (voynich.nu table; language 'certainly a Romance dialect', argued Northern French)
months = [("f70v2", "Pisces", "mars"), ("f70v1", "Aries", "aberil"), ("f71r", "Aries", "aberil"), ("f71v", "Taurus", "may"),
          ("f72r1", "Taurus", "may"), ("f72r2", "Gemini", "jong"), ("f72r3", "Cancer", "iollet"), ("f72v3", "Leo", "augst"),
          ("f72v2", "Virgo", "septe(m)b(r)"), ("f72v1", "Libra", "octe(m)bre"), ("f73r", "Scorpius", "nove(m)bre"), ("f73v", "Sagittarius", "decebre")]
for pg, sign, rd in months:
    add(f"month_{pg}", "zodiac_month_name", pg, f"central drawing of the {sign} diagram", "Latin script (Romance-language month name)",
        [dict(reading=rd, source=S_NU)], S_NU, "later hand; no date or writer given by the source (language argued Northern French)", False, "high (existence), medium (reading)",
        "Not in the EVA transcription of the zodiac pages (their Voynich-script labels are the transcribed ones). voynich.nu's overview table gives 'decembre' for f73v, its section table 'decebre'. f71r and f70v1 both Aries, f72r1 and f71v both Taurus: as listed by the source.")

add("f116v_main", "marginalia_paragraph", "f116v", "short paragraph near the bottom of the page", "mixed: pseudo-Latin and German letters, plus two Voynich-script words",
    [dict(reading="'michiton oladabas' (the opening of line 2 is the traditional tentative reading; uncertain)", source=[S_NU, S_STOLFI])], [S_NU, S_STOLFI],
    "not dated in the sources used; Stolfi proposes the page was originally Voynichese, mostly erased by a water spill and re-written", True, "low (readings), high (existence)",
    "voynich.nu: 'perhaps the most debated text in the entire MS'. Only the two Voynich-script words are in EVA (f116v:1 'oror sheey', hand 3, locus @Lx). The Latin/German letters are not transcribed. Forum note: the three 'michiton oladabas' lines sit inside the normal text frame (speculation).")
add("f116v_top", "marginalia_line", "f116v", "extra line in the top margin, slightly offset above the paragraph", "mixed / unclear",
    [dict(reading="not given", source=S_NU)], S_NU, "unknown", False, "medium", "")
add("f116v_drawings", "marginal_drawings", "f116v", "left margin", "drawings (not script)", [], [S_NU, S_NINJA], "unknown", False, "medium", "Doodles; included because they sit with the later writing.")
add("f1r_ex_libris", "ownership_mark", "f1r", "bottom margin", "Latin script, faded or erased",
    [dict(reading="ex libris of Jacobus de Tepenec, followed by a number '19 (TBC)'", source=S_NU)], S_NU, "Jacobus (Jakub) Horcicky de Tepenec; period of his ownership (early 17th c.) per standard provenance, date not stated by this source", False, "medium", "Visible only under enhancement per the source's 'faded or erased'.")
add("f1r_margin_columns", "margin_letters", "f1r", "right margin, vertical", "Latin letters (two columns) and Voynich characters (one column)",
    [dict(reading="three faded or erased vertical character sequences; not read", source=[S_NU, S_WIKI])], [S_NU, S_WIKI],
    "tentatively Johannes Marcus Marci (1660s); L. Fagin Davis identified two Roman-letter columns and one Voynich column and suggested a decryption attempt (hypothesis)", False, "medium (existence), low (attribution)",
    "EVA f1r has 215 tokens, all hand 1; margin columns are not separated as their own loci in the file.")
add("f1r_character_tables", "character_table", "f1r", "right margin", "mixed (cipher-like tables)", [dict(reading="not read", source=S_NU)], S_NU, "'presumably a decryption attempt by a later owner'", False, "medium", "")
add("f17r_top", "marginalia_line", "f17r", "top margin", "Latin script, largely unreadable; one or two Voynich-script words visible under UV (N. Pelling)",
    [dict(reading="no reading published in the source; second word unclear", source=S_NU)], S_NU, "unknown", False, "medium (existence), low (content)",
    "EVA f17r has 80 tokens (hand 1) incl. 2 label tokens (@Lx); which of them, if any, are the UV words was not checked.")
add("f49v_left_marks", "margin_marks", "f49v", "left margin, one per text line", "single Voynich-script characters (vertical sequence); numbers 1 to 5 left of the top five",
    [dict(reading="characters not read; numerals 1-5", source=S_NU)], S_NU, "'may have been added after the main text'", False, "medium", "Whether the characters are in the EVA file as label tokens (25 '*L0' label tokens, hand 1) is not established here.")
add("f66r_left_margin", "margin_words", "f66r", "left margin", "Voynich-script characters and short words", [dict(reading="not read", source=S_NU)], S_NU, "unknown (author notes later-looking)", True, "medium",
    "EVA f66r: 47 '+L0', 5 '@Lx', 2 '@L0' label tokens, all hand 5. The margin column is probably among them but the file does not mark which.")
add("f66r_bottom_german", "marginalia_words", "f66r", "near the bottom, beside a reclining figure and small objects", "apparently German, partly amended",
    [dict(reading="'der Mussdel' (R. Salomon)", source=S_NU), dict(reading="'Musmel' (voynich.nu author's proposal)", source=S_NU)], S_NU, "later hand; undated", False, "low (reading: 'neither reading is generally accepted')", "")
add("f66v_scratches", "scribble", "f66v", "unspecified", "unintelligible 'chicken scratches'", [], S_NU, "unknown", False, "low", "")
add("f86v3_scratches", "scribble", "f86v3", "unspecified", "unintelligible 'chicken scratches'", [], S_NU, "unknown", False, "low", "")
add("f57v_symbol", "symbol", "f57v", "lower right corner", "symbol / numeral-like", [dict(reading="tentatively '17 (-mus)'", source=S_NU)], S_NU, "unknown", False, "low", "")
add("f105r_added_line", "added_line_other_ink", "f105r", "partial line above the last paragraph, darker ink (ink change)", "Voynich script", [dict(reading="Voynichese", source=S_NU)], S_NU, "possibly a later or corrected insertion; source reports ink change only", True, "medium", "Probably inside the EVA text (hand 3 page).")
add("f76r_left_marks", "margin_marks", "f76r", "left margin, vertical", "sequence of Voynich characters", [dict(reading="not read", source=S_NU)], S_NU, "unknown", False, "medium", "Cf. f49v.")
add("f11v_nr88", "note", "f11v", "near the page edge", "Latin script / numerals", [dict(reading="'nr. 88'", source=S_NU)], S_NU, "unknown", False, "low", "")
add("f39v_letter_B", "single_letter", "f39v", "unspecified", "Latin capital", [dict(reading="'B'", source=S_NU)], S_NU, "unknown", False, "low", "")
add("f4r_letter_F", "single_letter", "f4r", "unspecified", "Latin capital", [dict(reading="'F'", source=S_NU)], S_NU, "unknown", False, "low", "")
for pg, pos, rd in [("f67r2", "upper right corner", "b"), ("f68r1", "upper left corner", "a"), ("f68r2", "upper left corner", "b"), ("f68r3", "upper left corner", "c"),
                    ("f70r1", "upper left corner", "a"), ("f70r2", "upper left corner", "b")]:
    add(f"pencil_{pg}", "pencilled_letter", pg, pos, "Latin letter in pencil", [dict(reading=rd, source=S_NU)], [S_NU, S_NINJA],
        "writer unidentified; source suggests 'as late as the Jesuits of the Collegium Romanum, or even Wilfrid Voynich'", False, "medium", "")
colour = [("f1v", "g"), ("f9v", "g; also 'por', 'p', 'r'"), ("f4r", "'rot' (German: red); also capital 'F'"), ("f7r", "'rot'"), ("f20r", "p"), ("f32r", "p"), ("f29r", "r"), ("f2v", "'fo' or 'fa'"), ("f99v", "a letter (only one found in the pharmaceutical section)")]
for pg, rd in colour:
    add(f"colour_note_{pg}", "colour_annotation", pg, "on or beside a painted plant part (sometimes partly under the paint)", "Latin script letter(s)", [dict(reading=rd, source=S_NU)], S_NU,
        "later than the drawing; the source says 'sometimes partly hidden under paint'. All known cases are on language A / hand 1 pages except f99v", False, "medium",
        "Relevant to the paint question (issue #160 part 2): annotations pre-date or post-date the paint inconsistently.")
add("voynich_under_paint_f2r", "text_under_paint", "f2r", "under green paint", "Voynich script", [dict(reading="not read", source=S_NU)], S_NU, "original or early layer", False, "medium", "Paint over text, as stated by the source.")
add("foliation", "foliation_numbers", "recto of each leaf", "upper right corner", "numerals 1-116", [dict(reading="sequential leaf numbers (e.g. '88' on f88r)", source=[S_NU, S_WIKI])], [S_NU, S_WIKI],
    "added when the pages were folded in / after the MS was completed; numeral style from a later date", False, "high", "Not in EVA. One entry for the whole series; not enumerated per page.")
add("quire_marks", "quire_marks", "verso of the last folio of each quire", "lower right corner", "Latin-script numerals", [dict(reading="not given by the source", source=S_NU)], S_NU, "after the MS was completed", False, "medium",
    "Per-folio list not published in the sources used; not enumerated.")
add("tiltman_general", "statement", "whole MS", "n/a", "n/a", [dict(reading="'with the exception of a small number of later additions (not in the unknown script)'", source=S_TILT)], S_TILT, "1967", None, "context", "Context only.")

# --- cross-check with the EVA file
rows = [json.loads(l) for l in open(BASE / "data" / "eva_words.jsonl")]
none = [r for r in rows if r.get("hand") is None]
by = collections.defaultdict(lambda: collections.Counter())
for r in none:
    by[r["page_id"]][(r["line_type"], r["locus_type"])] += 1
hand_none = dict(
    n_tokens=len(none),
    pages={p: dict(n_tokens=sum(c.values()), line_ids=sorted({r["line_id"] for r in none if r["page_id"] == p}, key=lambda s: int(s.split(":")[1])),
                   line_type_locus_counts={f"{a}/{b}": n for (a, b), n in c.items()}) for p, c in by.items()},
    interpretation="All hand=None tokens are on one page (f115r), every one of its lines, as ordinary paragraph text in the main Voynichese. This is an unassigned scribal hand in the source metadata, NOT a later writing; treat f115r as a metadata gap and do not group it with the later additions.")
pages_checked = {}
for pg in sorted({e["page"] for e in E if e["page"].startswith("f")}):
    t = [r for r in rows if r["page_id"] == pg]
    pages_checked[pg] = dict(n_tokens=len(t), hands=dict(collections.Counter(r["hand"] for r in t)),
                             label_tokens=sum(1 for r in t if r["line_type"] == "label"))
out = dict(
    issue=160, built_by="scripts24/240_later_writings.py", fetched="2026-11-21",
    note="Data only. Entries come from the cited sources, not from re-reading the images. 'in_eva_transcription' = the writing itself is known to be (partly) in data/eva_words.jsonl; False = not transcribed or not separable.",
    sources={"voynich_nu_writing": S_NU, "wikipedia": S_WIKI, "tiltman_1967": S_TILT, "stolfi_f116v": S_STOLFI, "voynich_ninja_forum_speculation": S_NINJA},
    counts_by_type=dict(collections.Counter(e["type"] for e in E)), n_entries=len(E),
    entries=E, eva_tokens_with_hand_none=hand_none, eva_page_summary_for_pages_in_inventory=pages_checked,
    gaps=["Lisa Fagin Davis's own scribe publications were not fetched: hand assignments come from the EVA file's 'hand' field and voynich.nu mentions only",
          "quire marks and per-leaf foliation are not enumerated per page",
          "ownership marks beyond the f1r ex libris (e.g. Marci letter, Voynich/Kraus stamps, other flyleaf notes) are not listed by the source used; flyleaf and cover images (orders 1-2, 207-213) not examined",
          "UV/multispectral findings (Pelling, Yale 2024 imaging) only as reported by voynich.nu / press"])
json.dump(out, open(BASE / "data24" / "later_writings.json", "w"), indent=1, ensure_ascii=False)
print(out["n_entries"], out["counts_by_type"], hand_none["n_tokens"], list(hand_none["pages"]))
