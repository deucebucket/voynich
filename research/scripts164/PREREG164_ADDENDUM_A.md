# Round 164 preregistration, Addendum A (data-access fixes and a within-language separation gate; written before any Voynich evaluation)

Written 2026-11-26. A1 was written before any control was run, and A2 after the controls-only run of `1641_proposal_w.py controls`. Both come **before** any Voynich value of this round was computed: `eval` has not been run. The main prereg (`PREREG164_PROPOSAL_W_GENRE_SIGNATURE_BATTERY.md`, PR #600) is unchanged. Everything below is disclosed here and in the report.

## A1. Wikisource access (corpus construction; before any control ran)

1. **Rate limit and transclusion.** it.wikisource answered the per-page `action=parse` requests of the locked fetch script with "You are making too many requests". Its chapter pages also only transclude scan pages (`<pages index=… from=… to=… section=…/>`). The fetch therefore now reads the wikitext of the chapter pages and of the transcluded `Pagina:` scan pages in batches of 50 titles (`prop=revisions`), one request every 2 s, with `maxlag=5` and a User-Agent that gives a contact. `common164.py` rebuilds each chapter from the named sections. Chapter titles and rubrics are template headings (`{{Centrato|…}}`), so they are removed with their templates. `{{Pt|a|b}}` page-break joins keep `a`, and editor notes (`<ref>`) are dropped. Cennini's glossary page (*Tavola delle voci*) and front matter are excluded, so only the 189 `Capitolo` pages are used.
2. **Milione edition.** Only 30 of the chapters of the Pagani 1827 *Testo della Crusca* are transcribed on Wikisource (a 30-page `allpages` listing; quality 25%). `MILIONE` therefore uses **Il milione, ed. Dante Olivieri (Laterza, Scrittori d'Italia, 1912)**, the Tuscan version, which is fully transcribed on it.wikisource (184 chapters with text, 51,044 tokens). Disclosed: its prologue reads in a northern (Venetian-type) spelling.

## A2. PC-GENRE-SEPARATION: within-language gate (after the controls-only run)

**What happened.** The preregistered PC-GENRE-SEPARATION failed on two of its five tests (controls only, `results164/controls_164.json`):

| Test (FULL features) | CV accuracy | p_holm | Gate |
|---|---|---|---|
| T_ALL (4 classes) | 0.667 | 0.005 | **FAIL** (< 0.80) |
| T_GENRES (3 genres) | 0.567 | 0.005 | **FAIL** |
| T_INSTRUCTION vs GENERIC | 1.000 | 0.005 | pass |
| T_TRAVEL vs GENERIC | 1.000 | 0.005 | pass |
| T_WOMENS_MED vs GENERIC | 0.950 | 0.005 | pass |

**Diagnosis.** The INSTRUCTION and TRAVEL classes each mix English and Italian texts. On FULL features, which include h2, wl and ttr, an English recipe book resembles English Mandeville more than Italian Cennini. Pooling languages inside a genre class means T_ALL and T_GENRES ask "is genre stronger than language?", and the answer is no. The three genre-vs-GENERIC passes are partly language too (GENERIC is Latin). Only WOMENS_MED vs GENERIC is a same-language contrast (Latin vs Latin).

**Under the main prereg this is a gate failure.** The preregistered verdict for every genre is therefore **`INSTRUMENT_BLIND`**, and the report states that as the round's verdict.

**Addendum gate (reported alongside, not replacing the preregistered verdict).** PC-GENRE-SEPARATION-WL (within language) is computed by `scripts164/1642_addendum_a_within_language.py` from the same cached S-blocks (`results164/work/sblocks_texts.json`; controls only) and written to `results164/addendum_a_within_language.json`:
- **WL_EN**: INSTRUCTION-EN (`FORME_OF_CURY` + `MASTER_OF_GAME`, all 17 S-blocks) against TRAVEL-EN (17 `MANDEVILLE` S-blocks, sampled with seed 164801).
- **WL_IT**: INSTRUCTION-IT (`CENNINI`, all 15 S-blocks) against TRAVEL-IT (15 `MILIONE` S-blocks, seed 164802).
- **WL_LA**: WOMENS_MED (30 `HILDEGARD_CC` S-blocks, the main-prereg class sample) against GENERIC (30 Bede/Caesar S-blocks, the class sample). Both are Latin.

Each test uses the same classifier as the main prereg: nearest centroid on FULL features, stratified 5-fold CV (seed 164500 + test index), and 1,000 label permutations. Holm is taken over the 3 tests. **Gate:** CV accuracy ≥ 0.80 **and** p_holm < 0.01 for each of the 3. The block counts for EN and IT (17 and 15 per class) are below the 30 the proposal asks for, because that is all the text there is. This is disclosed. The STRUCT-only accuracies of the same 3 tests are reported, not gated.

**Effect.** If PC-GENRE-SEPARATION-WL and every other gate pass, `eval` runs. Its verdicts are reported as the **addendum verdicts**, next to the preregistered `INSTRUMENT_BLIND`. `eval_164.json` records both (`verdicts_prereg` and `verdicts_addendum`). If the addendum gate also fails, Voynich is not evaluated.

Nothing else changes: block definitions, axes, thresholds, Holm families and the verdict rules are as preregistered.
