> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 95b: font v3 votes, hand repairs, local-model controls

Follow-up to `scripts95/REPORT95_FONT_V3.md` (PR #398, tag `font-v3.0-rc1`), which is left unchanged.

The project owner (verbatim): [project hypothesis, see Research Questions in the ledger]
the project owner (verbatim, relayed): [project hypothesis, see Research Questions in the ledger]

## Votes (`scripts95/955_vote_pack.py collect`, `results95/font_v3/votes.json`)

18 votes from the project owner so far. All are +1, and 12 of them are "best" picks.

- **Rule.** A +1 locks a master. A -1 sends it back for a rebuild: an up-voted alternate if there is one, else the v2 shape, else a re-cut from the next-best crops, republished as version + 1.
- **Picks resolve the group.** A best pick among the candidates of one glyph resolves the whole group. The unified font then draws the picked shape, and the other candidates of that glyph need no vote. Each hand family keeps its own master, because that is the scribe's form.
- **Unified glyphs that now use a hand master** (the project owner's picks):
  - e, k and ch: Hand 1. c and h follow, since they are halves of ch, and so does @150 (an alias of ch).
  - the f57v composite: drawn with Hand 5's d.
- **Picks of the unified master itself**: a, d, i, l and ckh.
- **Tally:** 18 candidates locked (6 by +1, 12 by best pick) and 41 resolved by a pick. 119 are unrated, 17 of them core unified glyphs: f g cfh cph cth sh m n o p q r s t v x y.
- **No -1 yet**, so nothing has been rebuilt.
- **Not frozen.** v3 stays unfrozen until the core glyphs are rated, unless the project owner says otherwise.
- The fonts were rebuilt with the picks (`build_report.json` `votes_applied`), and the vote pack was republished with each candidate's status (178 records).

## Hand repairs (`scripts95/956_repairs.py`)

Repairs come from the Rate glyphs Repair mode: collection `font_repair`, read from `GET /api/manuscripts/voynich/font-repairs`. That route was not deployed when this ran (404), so 0 repairs have been applied. The pipeline:

1. **Apply.** Added vector paths are stroked at the font's pen width (filled when closed and filled). Erased paths are subtracted. Raw pixel edits on the glyph's working raster (data:image/png over the glyph's SVG frame) are applied as pixels. The UI's smoothed preview is not used.
2. **Blend.** A morphological close with a disk of the pen width, only around the new ink, so it joins the stroke.
3. **Check against the crops.** Added ink where fewer than 20% of the glyph's registered best crops have ink is flagged "adds ink the crops do not show". Erasing a stroke that 70% of the crops share is flagged the same way. Both are applied anyway: his eye wins. Glyphs without a crop set (v2 single-crop shapes) are flagged "not checkable".
4. **Seam check.** `952_build_fonts.py` re-traces the whole outline with the font's own smoothing, so a repaired glyph matches its neighbours and its Catmull-Rom joins are tangent-continuous by construction. The check compares the outline's turning angles inside the edited zone with the glyph's own 95th percentile, and flags a kink or notch above max(60 deg, 1.5x). A synthetic test passed: a gap was cut into 'o' and refilled from a raster edit, giving IoU 0.966 with the original and a seam turn of 38 deg against the glyph's own 36 deg.
5. **Image.** A before | after | diff image (green = added, red = erased) goes in `results95/font_v3/repairs/` and is attached to the republished candidate's provenance for the re-rating card.
6. **Republish.** The candidate goes out as version + 1, with provenance "repaired by hand (the project owner)".

Order: `956 apply` -> `952 build` -> `953` -> `956 publish`.

## Local vision model: controls fail

The model is bonsai-9b-ternary on a local CPU server, which needs no GPU. Each answer took 2 to 11 minutes on the shared machine (load average about 90). The controls ran first: 34 answers over 6 glyphs, 3 prompt wordings each.

| control | result | gate |
|---|---|---|
| damaged master (about 30% of the ink erased): flagged "missing" in >= 2 of 3 runs | 6 / 6 | >= 70%: pass |
| wrong glyph's crops: mean rating <= 2.5 | 2 / 6 | >= 70%: **fail** |
| wrong glyph's crops: "not the same symbol" in the majority of runs | 0 / 6 | |
| mean rating | damaged 2.56, wrong 2.67 | |

The answers depend on the wording.
- Wording 1 rejects every wrong pair (rating 1).
- Wordings 2 and 3 call them the same symbol (ratings 3 to 5).
- The "missing" text is boilerplate ("top horizontal bar") whether or not anything was erased, so the damaged-control pass is not informative either.

So the local model cannot tell a master from a different glyph, and its flags on the real masters are **not evidence either way**. Per the preregistered gate in `954_local_review.py`, they are listed for completeness only.

The 69 unified-master answers (23 masters x 3 runs) are being finished so the record is complete. The 213 hand-master answers are dropped (`MAX_LEVEL = 1`): about 15 hours of shared CPU for an instrument that failed its controls. Results: `results95/font_v3/local_model_review.json`, with raw answers in `local_model_review_raw.jsonl`.

Note: the unified masters of e, k and ch were reviewed as they stood before the project owner's picks.
