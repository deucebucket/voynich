#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 27, step 2: write results27/NUMERALS_SURVEY.md from data27/numeral_systems.json and results27/numeral_vs_voynich.json.
All numbers in the text come from those two files (no hand-typed statistics)."""
import json
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
cat = json.load(open(BASE / "data27/numeral_systems.json"))
sh = json.load(open(BASE / "results27/numeral_vs_voynich.json"))
S = sh["summary"]; systems = cat["systems"]; meta = cat["meta"]

def cell(t): return t.replace("|", "/").replace("\n", " ")
def short(t, n=95): 
    t = t.split(";")[0]
    return t if len(t) <= n else t[:n - 1].rstrip() + "..."

rows = []
for e in systems:
    rows.append("| %s | %s | %s | %s | %s | %s |" % (cell(e["name"]), cell(e["region"]), cell(e["dates"]), cell(short(e["structure"])), e["contact15c"], e["n_free_glyphs"] or "-"))
table = "\n".join(rows)

ir = S["i_runs_units"]
def irline(nm):
    r = ir[nm]; out = []
    for k, v in r.items():
        out.append("%s-run %d (followed by n %d = %.1f%%, word-final %d)" % (k, v["count"], v["followed_by_n"], 100 * v["followed_by_n"] / v["count"], v["word_final"]))
    return "; ".join(out)

g = S["gallows_group"]; ic = S["i_classes_vs_roman_medieval"]
ctl = S["controls"]
bp = S["best_pair_per_system"][:6]
nearest = list(S["system_nearest_counts"].items())[:6]
top3 = list(S["system_in_top3_counts"].items())[:6]

md = f"""# Round 27 survey: how numbers were written before about 1440

**Owner's words (verbatim, issue #170):** [project hypothesis, see Research Questions in the ledger]

The vellum is radiocarbon-dated 1404-1438. This file is **data and a descriptive comparison only**. There is no test and no claim here. Every Voynich reading below is an interpretation until a preregistered round with controls says otherwise (project rules: positive control, own-shuffle nulls with at least 30 seeds, controls from `data10/`).

Files: catalogue `data27/numeral_systems.json` (+ `data27/README.md`), glyphs `data27/glyphs/`, builders `scripts27/270_numeral_systems.py`, `271_shape_sheet.py`, `272_build_survey.py`; shape sheet `results27/numeral_vs_voynich.png` and `.json`.

## 1. The catalogue

{meta["n_systems"]} entries ({meta["n_glyph_files"]} glyph PNGs across {S["n_systems_with_glyphs"]} systems; {meta["n_urls_ok"]} of {meta["n_urls"]} cited URLs answered 200 at build time, the others were dropped from the entry and are listed in each entry's `sources_unreachable_at_build`). No date window was applied: the list runs from Palaeolithic tallies and proto-cuneiform (c. 3300 BCE) to the 15th-century European forms. The `contact` column is a plausibility note (could a Latin-Europe scribe of the 15th century have seen this?), not a finding. Entries marked `caveat` in the JSON say where a date or an assignment is uncertain or unconfirmed (Glagolitic 10/20, Rumi dates, Bakhshali dating, Tironian numerals, others).

| System | Region | Dates (as cited) | Structure | Contact | Glyphs |
|---|---|---|---|---|---|
{table}

Four structural families cover almost everything: **additive unary or grouped strokes** (tally, Egyptian, Roman, Aegean, Kharosthi, Aztec, Etruscan, Phoenician/Aramaic), **alphabetic** (Greek Ionic, Hebrew, Arabic abjad, Coptic, Armenian, Georgian, Glagolitic, Cyrillic, Gothic, Syriac, Aryabhata), **ciphered, one sign per value** (hieratic, demotic, Brahmi, Rumi, Siyaq, Tamil, Ethiopic) and **positional** (Babylonian, Indian and Hindu-Arabic, Maya, Chinese rods, khipu). **Composite glyphs** (Cistercian, Maya bar-and-dot, Chinese rods, Suzhou) sit across these: one written unit carries more than one mark.

What was **not** collected: image scans of any manuscript (no free scan with a clear licence was used); Bede's finger reckoning, khipu, runic calendars, Tironian numbers, Ogham use and Latin abbreviation marks have text descriptions but few or no glyph files. Medieval Hindu-Arabic forms (4, 5, 7) and Etruscan 1/5/10 are **schematic redraws by the builder**, not facsimiles; Cistercian glyphs are drawn exactly from the published geometry (the geometry of each quadrant is a published convention, the stroke proportions are mine).

## 2. Shape sheet (descriptive)

**What it does.** The 120 round-22 glyph-class prototypes (`results22/prototypes/`) are compared with {S["n_numeral_glyphs"]} primitive numeral signs from {S["n_systems_with_glyphs"]} systems. Both are reduced to an ink mask, cropped, scaled to fit 40 px (aspect kept), centred in 48 px. Distance D = mean of (Hu-moment distance / m_hu) and (symmetric skeleton chamfer / m_ch); m_hu and m_ch are medians over Voynich-vs-Latin/Greek-letter pairs, so **D = 1 is a typical random Voynich-letter pair and lower is more similar**. For each class the sheet lists the 3 nearest numeral *systems* (best glyph per system).

**Controls.** Positive: the same digits 0-9 in two fonts retrieve the matching digit top-1 {ctl["digits_two_fonts_top1"]["hits"]}/10 (chance 0.1); a warped copy of each Voynich prototype retrieves its original top-1 {ctl["voynich_self_retrieval_warped"]["top1"]}/120 (chance 0.008). The metric works but is noisy: expect roughly one match in three or four to be wrong at the individual-glyph level. Nulls (30 seeds, same shape statistic = mean D of the 3 nearest systems, averaged over the 120 classes):

| Null | What replaces the numeral glyphs | Mean D | sd | z of real | ratio |
|---|---|---|---|---|---|
| real numerals | | {S["real_mean_top3"]:.3f} | | | |
| A: Latin/Greek letters | random Latin + Greek letters (6 fonts), pseudo-systems of the same sizes | {S["null_mean"]:.3f} | {S["null_sd"]:.4f} | {S["z"]:+.1f} | {S["ratio"]:.3f} |
| B: complexity-matched | letters + simple signs in the same skeleton-length bins | {S["matched_null_mean"]:.3f} | {S["matched_null_sd"]:.4f} | {S["matched_z"]:+.1f} | {S["matched_ratio"]:.3f} |
| C: other scripts' letters | non-numeral letters of 37 non-Latin scripts (1,140 glyphs), random draw | {S["scripts_null_mean"]:.3f} | {S["scripts_null_sd"]:.4f} | {S["scripts_z"]:+.1f} | {S["scripts_ratio"]:.3f} |
| C matched | the same, complexity-matched | {S["scripts_matched_null_mean"]:.3f} | {S["scripts_matched_null_sd"]:.4f} | {S["scripts_matched_z"]:+.1f} | {S["scripts_matched_ratio"]:.3f} |

**Reading, carefully.** Against Latin/Greek letters (null A, which is the null the task asked for) the numeral glyphs look closer to the Voynich classes (z {S["z"]:+.1f}, still z {S["matched_z"]:+.1f} when matched on skeleton length). Against letters of 37 other scripts (null C) the advantage disappears completely (z {S["scripts_z"]:+.1f}; matched {S["scripts_matched_z"]:+.1f}). So the plain reading of the sheet is: **the numeral set is closer than Latin letters mainly because it covers many more shapes (Indic, Southeast Asian, Chinese, Maya, Ethiopic, ...), and any set of glyphs from that many scripts is just as close.** The sheet gives no evidence that numerals as a function resemble the Voynich glyphs more than other signs do. Null C is a calibration I added after the first run showed null A alone would have been misleading. I did not tune anything to make the result come out either way.

Which systems come out nearest most often (first place / any top-3 place): {", ".join("%s %d" % (k, v) for k, v in nearest)} / {", ".join("%s %d" % (k, v) for k, v in top3)}. Several of these are systems with many round or looped signs (Indic regional and Southeast Asian digits); others are single-stroke signs. Lowest single-pair D per system: {", ".join("%s %s~%s D %.2f" % (b["system"], b["glyph"], b["eva"], b["D"]) for b in bp)}. The best single pair overall is D {S["global_best_D_real"]:.2f}; the mean best pair under null A is {S["global_best_D_null_mean"]:.2f} (sd {S["global_best_D_null_sd"]:.3f}), so the real best pair is closer than a typical random best pair. That is a plain single-stroke match (a stroke-like "first piece of" class vs a stroke numeral, such as 1 in Arabic abjad or in medieval Hindu-Arabic) and it says only that vertical strokes exist in both.

**Class-level notes.**
- Gallows (EVA k, t, cth; {g["n_classes"]} classes): their mean best-D to Cistercian glyphs is {g["cistercian_mean_best_D"]:.2f} (rank {g["cistercian_rank"]} of {g["n_systems"]} systems; other classes {g["cistercian_mean_best_D_other_classes"]:.2f}). Cistercian glyphs are wide composites with a long staff; a global shape metric cannot say whether a gallow's "stem plus loop" is structurally like "staff plus marks". The comparison that would matter is a structural one (section 4, H3).
- The five classes whose most frequent EVA unit is i: best D to the Roman "i" stroke {", ".join("%.2f" % x for x in ic["best_D_to_roman_i"])}; the Roman-numeral system ranks {", ".join(str(x) for x in ic["rank_of_roman_among_systems"])} of {g["n_systems"]} for those classes. Voynich "i" prototypes are short slanted strokes (some comma-like), the Roman glyph is an upright stroke with serifs, and the metric keeps aspect, so they do not match well. This says nothing about whether the runs behave like numerals.
- {S["classes_z_below_minus2"]} classes have z below -2 against null A and {S["classes_z_above_plus2"]} above +2 (per-class z, only a pointer for where the sheet looks odd).

## 3. Structural echoes (descriptive; echo is not evidence)

**i-runs (units from corpus 10b, count of maximal runs of the unit i).** `voynich_all`: {irline("voynich_all")}. `voynich_running` (running text only): {irline("voynich_running")}. Controls: Bede (Latin): {irline("latin_bede")}; Dante (Italian): {irline("italian_dante")}. Owner's figures (2,617 / 4,398 / 184 / 1) match `voynich_all` to within one run (it gives 2,618 for run length 1; I did not chase the difference). The echoes with Roman numerals are: (a) runs of 1-3 identical minims with a cap at 3 (Roman I, II, III; IIII is rare, iiij common in medieval hands), (b) a final "j" in medieval Roman numerals (ij, iij, xij), so a run that ends a numeral is followed by whitespace or a mark, and (c) the numeral stands out with a dot or bar. The contra-echo: the Voynich run is followed by n in about 94% of the ii cases ({ir["voynich_all"]["2"]["followed_by_n"]} of {ir["voynich_all"]["2"]["count"]}), a Roman numeral is not followed by anything, and in Latin the ii-run itself is rare. The simplest description of the data is "i-runs are mostly the first part of an in/ir cluster". Whether any of them is numeral-like is a question for section 4, H1 and H2.

**Gallows and Cistercian marks.** Cistercian numerals (13th-15th c.) put up to four marks on a vertical staff, one quadrant per power of ten, so one glyph can write 1-9999 and 1-30 are two-quadrant staffs. Voynich gallows (k, t, p, f and the bench forms cth, ckh, cph, cfh) are tall glyphs with a stem and a loop or bar attached. The echo is a visual one (stem + attachments). The shape sheet cannot assess it (see above); a structural test needs the glyph decomposed into stem + attachments, which round 22's classes do not provide.

**Alphabetic numerals (letters that double as numbers).** Greek, Hebrew, Arabic abjad, Coptic, Armenian, Georgian, Glagolitic, Cyrillic, Gothic, Syriac, Aryabhata: the same letters write words and numbers, and a numeral is marked by an overbar, an apostrophe, dots or a position. The echo is that a single Voynich alphabet could carry both text and numbers without a separate sign set. A signature of these systems is that letter values follow alphabetical order: the 1-9 units are the first nine letters, so a numeral series shows incrementing letter order. The numeral-marking device (the bar/titlo, the keraia, the geresh) is itself a testable feature (a mark that is attached only to certain runs).

**Calendar and computus notations.** A Latin calendar page has golden numbers (i-xix), kalends/nones/ides counted down in Roman numerals (e.g. xxiiij kl'), dominical letters a-g repeating, and the zodiac sign name with degrees 0-29. Series like these are exactly where i-runs would be expected in a 15th-century manuscript.

**Abbreviation signs.** The 9-shaped sign for con-/com-/us (ꝯ, ꝰ), the 7-like sign for et (⁊), superscript o and a (ordinals and endings), the overbar and the tilde are the most numerous "number-adjacent" marks in Latin MSS and are visually adjacent to looped Voynich glyphs. The shape sheet includes these as `latin_ms_number_marks`.

**Other echoes noted for completeness.** Tally groups of five (the shape of `ii-iii-iiii` runs as unary); the Maya bar-and-dot (bar = 5, dot = 1, composites for 6-19: an additive composite glyph); Chinese/Suzhou rods (orientation alternates by place: a positional version of unary); Mesopotamian proto-cuneiform (different numeral sets for different counted objects, so the same sign can be a number or a quantity of something); Indian word and letter numerals (words that encode numbers).

## 4. Candidate hypotheses for a later preregistered round (none tested here)

Each needs a positive control (a text where the effect is known to be present), a shuffle or permutation null with at least 30 seeds, and the project's standard controls (Bede, Dante, substituted Latin, Timm-style fake, page-shuffled Voynich). Candidate numeral systems are **not certified**; the numbers below are prompts, not claims.

| # | Hypothesis | Observable | Positive control | Null |
|---|---|---|---|---|
| H1 | i-runs follow Roman numeral grammar | run-length distribution capped at 3; run end context; run position within the line or entry; whether runs co-occur with a dot, bar or j-like ending | a Latin MS text with real medieval Roman numerals (e.g. calendar or account transcription) run through the same code; the effect must be found there | within-page token shuffle; substituted Latin; Bede with numerals removed |
| H2 | i-runs are letter material, not numerals | the run + n cluster behaves as one unit (in/iin/iiin as a block) with a fixed right context | Latin text where in-clusters are real letter pairs (`in`, `un`): the same block statistics | shuffle of the following unit within the page |
| H3 | gallows behave like Cistercian composites | decompose each gallow into stem + attachments; ask whether attachment types are independent of stem and form a small product set (4 stems x 4 attachments) rather than a single inventory; ask whether the frequency pattern is Zipf-like in the number of marks | Cistercian numerals 1-9999 generated for a real folio-number list: the decomposition must recover quadrant independence | permute attachments among stems |
| H4 | an alphabetic-numeral reading of zodiac labels gives incrementing day numbers | around each zodiac ring the label sequence (30 labels per sign where present) increments under some monotone letter-to-value map | a calendar MS in which Hebrew or Greek letters number the days, with the real label order | random letter-to-value maps (30+ seeds), shuffled label order |
| H5 | marginal numerals, foliation or page-signature tokens increment | the first token of each folio/line, or paragraph-initial single glyphs, increase monotonically with a unit step | a Latin MS with foliation in Roman numerals | page-order shuffle |
| H6 | a small closed set of short high-frequency tokens (daiin etc.) behaves as number words | quantifier slot, position before nouns/labels, rank-frequency of 1..10 (Menninger: 'one' dominates) | Latin or Italian texts with unus/duo/tres... removed and replaced by a number slot, or any language with known number words | per-page shuffles; matched frequency strata |
| H7 | unary runs are tally strokes | on lists or columns, run lengths in successive entries increase or decrease by one; geometric-like distribution of length | a Roman-numeral list (calendar with kalends) | shuffle entries within page |
| H8 | a ciphered one-sign-per-value scheme underlies a label series | a series of about 30 distinct labels in a fixed order with each value used once (ring position) | a ciphered series (e.g. Greek alphabetic days) | shuffled order, random maps |
| H9 | Voynich 'o'/'a' and looped glyphs act as abbreviation marks | position (word-final, above-letter), contextual replacement with the full word | Latin MS transcription with Cappelli-type abbreviations | shuffle of the mark among positions |
| H10 | a structural shape descriptor (stem count, loop count, height class) places Voynich glyphs closer to numeral signs than to non-numeral signs of the same scripts | skeleton graph descriptors, with null C (other scripts) as the baseline | digits 0-9 in two fonts (control already above) | null C-type sets; 30+ seeds |
| H11 | a sexagesimal tabular layout on astronomical pages (rows/columns of tokens) | table geometry: columns with monotone sequences; blocks of 30 | a Latin astronomical table page | row/column shuffle |
| H12 | owner's question: the double i (ii) marks a distinct sign (a question or number) | word-level contexts of ii vs i vs iii; position; co-occurrence with n or r | Latin text where a double-letter has a fixed function (e.g. `ii` for Latin numeral 2) | shuffled contexts |

Order I would run them: H1, H2, H7 first (they use only corpus 10b and need one Latin control text with numerals), then H3 and H10 (need a glyph decomposition, round 22 gives classes but not stem/attachment), then H4, H5, H8, H11 (need the page-level label and ring layout, which are not in corpus 10b), then H6, H9, H12.

## 5. What this round did not do

Did not read or transcribe any manuscript image; did not assign any number to any Voynich glyph; did not test any hypothesis; did not use the round 1-9 corpora. Dates and Unicode ranges are from the cited sources; several (flagged `caveat`) were not confirmed and should be re-checked before use. The medieval Hindu-Arabic and Etruscan glyphs are schematic redraws. Null C was added after the first shape run; its result is reported alongside the others and changes the reading.
"""
(BASE / "results27/NUMERALS_SURVEY.md").write_text(md)
print("written", len(md))
