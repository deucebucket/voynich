> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# PREREG 162: Proposal U (Wave 5g), real run-on verse repair (R80 / R106 T3) and real line-and-gap layout controls (R82 / R86 / R106 T1)

Written and merged **before any round-162 Voynich number and before any round-162 control metric** was computed. Before this file only data were fetched and parsed; the build log `results162/build_log162.json` holds counts (records, breaks, word-split rate at breaks, paragraph starts, gap counts) and no metric.

Source: Gemini Proposal U, [removed] lines 105-124, grounded in deep research DR-05 (run-on verse), DR-06_07, Prompt22 (Menota audit) and Prompt23 (run-on verse corpora). No decipherment, no meanings: numbers against controls only.

## 1. Questions

- **Arm 1 (R80 / R106 T3 blind spot).** R106 T3 showed R80's verse detector goes blind when verse is poured across Voynich-like lines. Against **genuine medieval verse copied run-on across manuscript lines, with the original line breaks**, does Voynich stay separated from run-on verse on line-break continuity and line-edge metrics?
- **Arm 2 (R82 / R86 / R106 T1).** Using real medieval TEI with manuscript `<lb/>`, `<p>` and `<space/>`, do the R82 paragraph-reset detector and the R86 line-break / gap-closure engine detect real structure at Voynich's sample sizes, so that Voynich's "no reset" (R82) and C1 closure can be stated against authentic manuscripts rather than synthetic proxies?

## 2. Data (external, fetched by script)

| set | source | licence | content (build log) |
|---|---|---|---|
| **RV** run-on verse | Menota main corpus, `scripts162/1620_fetch_menota.py` (`https://clarino.uib.no/korpuskel-api/download-zip?corpus=menota`, fetched 2026-11-26) | CC BY-SA 4.0 (checked per file header) | stanza (`<lg>`) tokens on their manuscript lines (`<lb ed="ms"/>`), diplomatic level, 19 medieval texts (header year <= 1450): Codex Regius GKS 2365 4to and Hauksbók AM 544 4to *Völuspá*, Codex Wormianus AM 242 fol, Möðruvallabók AM 132 fol sagas, Wolfenbüttel Aug. 9 10 4to, fragments. 25,053 tokens, 1,977 manuscript line breaks inside stanzas; 33.9% of these breaks fall inside a word; only 17-25% coincide with a verse-line (`<l>`) boundary (spot check of four texts), i.e. the verse is genuinely run-on |
| **LV** lineated verse | same stanzas | same | one `<l>` verse line per line, whole words |
| **PR** prose | verse-free manuscript lines of the same 17 manuscripts that carry RV | same | 365,186 tokens, 31,064 breaks (29.4% word-split) |
| **PRA** prose pool (Arm 2) | verse-free manuscript lines of all 72 medieval Menota texts | same | 1,653,757 tokens; 1,325 paragraph (`<p>`) starts that coincide with a line start; 5 horizontal in-line `<space/>` junctions |
| **ABD** Latin prose | Aberdeen Bestiary, Aberdeen UL MS 24 (England c. 1200), `scripts162/1621_fetch_aberdeen.py`, `https://www.abdn.ac.uk/bestiary/ms24/<folio>` (206 folio pages, backslash = manuscript line end) | (c) University of Aberdeen, public web transcription; raw HTML git-ignored and not redistributed, aggregate statistics only | 45,499 tokens, 5,418 breaks (22.8% word-split); no paragraph or picture-gap markup |

Units: lowercase letters after Unicode decomposition (þ ð æ ø kept; ſ, ı, r rotunda, insular f etc. to base letters; abbreviation expansions `<ex>` kept; punctuation dropped). Tokens are `<w>` elements; a `<w>` broken by a manuscript `<lb/>` becomes two tokens, exactly as a line-by-line transcription of Voynich would record it.

**Not obtainable, preregistered DEFERRED:** Old English run-on verse with machine-readable manuscript lines (Digital Vercelli Book TEI not downloadable, OEPF / Electronic Beowulf no export, ASPR/OTA verse-lines only: Prompt23); Reading MS 5650/20 breviary hymn (one leaf, JS-only page, < 1 block); Codex Amiatinus *per cola et commata* (images only); Piers Plowman Electronic Archive (lineated, no open licence); CATMuS (no run-on flag, line order not preserved for some manuscripts: Prompt23); Burns-style inter-word spacing (no spacing measurements in any obtainable run-on transcription). Data gate to reopen: a downloadable transcription of a run-on verse witness that marks manuscript line breaks (TEI `<lb/>` or equivalent) with >= 30 blocks of 60 breaks, or ink spacing measurements for one.

Voynich: `voynich_running`, corpus 10b (`scripts10/lib10.py`), Currier A and Currier B separately. Required reference rows (descriptive): Bede Latin and substitution-encrypted Bede (`lib10.substitution_encrypt`, seed 1) on the Voynich pseudo skeleton, Dante on its own verse lines (natural segmentation), the round-53/82 Timm-style copy generator `gsc3` (`common82.make_gsc3rp(0.70, seed=0)`), and token-shuffled Voynich (within page, seed 20261126).

## 3. Arm 1 instrument (fixed)

Records are written lines (for RV: the stanza's tokens on one manuscript line). A **break pair** joins the last token of one record and the first token of the next when the two are physically consecutive lines of the same column/page and the same stanza / paragraph (Voynich: same page and paragraph). Corpora are cut in document order into **blocks of 60 break pairs** (RV gives 32 blocks; if a re-parse ever gave < 30, B = 40). Corpora with > 60 blocks use 60 evenly spaced blocks. Every statistic is **leave-block-out**: the model is trained on all other blocks of the same corpus (Voynich: same Currier stratum).

Primary metrics (per block):
- **CONT** (cross-line glyph continuity): gain(f, g) = log2 P(g | f) - log2 P(g), f = last unit of a word, g = first unit of the next, P(g | f) Dirichlet-smoothed (alpha = 2) toward P(g), both trained on within-line adjacent pairs. CONT = mean gain over the block's break pairs / mean gain over its within-line pairs (block dropped if the denominator <= 0).
- **JOIN** (split-word signature): rate at which last-token + first-token of a break pair, concatenated, is a word type attested line-internally (not first or last on its line) in the training blocks, minus the mean of 30 within-block partner permutations. JOIN_z uses the permutation sd (floor 1 / n_breaks).
- **EDGE** (line-edge distinctiveness): mean log2 P_start(u) / P_mid(u) of the first unit of line-initial tokens (lines that continue a paragraph / stanza) plus mean log2 P_end(u) / P_mid(u) of the last unit of line-final tokens (lines followed by a continuation line), P_mid from line-internal tokens, add-0.5 smoothing.

PC metric (verse cadence, layout-free): **CAD** = rate of identical first units at token lags 1-4 along the text stream (inside lines and across break pairs) / mean of 30 within-block token shuffles.

## 4. Arm 1 controls (all must pass before Voynich is evaluated; otherwise Arm 1 = INSTRUMENT_BLIND)

- **PC-RUNON-VERSE.** (a) Group tests over all blocks, two-sided permutation (10,000), Holm over the two: RV vs LV on JOIN (RV higher) and RV vs PR on CAD (RV higher), both p_holm < 0.01 in the stated direction. (b) Block classifier: a block is called run-on verse iff JOIN_z >= 2.326 and CAD >= tau, tau = midpoint of the median CAD of RV and PR on FIT blocks (odd block index). On EVAL blocks (even index): power on RV >= 0.80, and LV and PR blocks called run-on verse <= 0.20 each.
- **NC-SHUF.** RV token-shuffled within page (30 seeds) and RV line-shuffled within page (30 seeds), metrics recomputed leave-block-out on the shuffled corpus: fraction of (seed x EVAL block) called run-on verse <= 0.05 for each.
- **PC-CLOSED** (power of the Voynich comparison test): RV line-shuffled within page (30 seeds) vs RV with the section-5 test: called "diverges on >= 2 metrics" (p_holm < 0.01, Holm over the 3 metrics, 2,000 permutations) in >= 0.80 of seeds.
- **NC-SPLIT** (false-positive rate of the comparison test): RV blocks split at random into two halves (30 seeds), same test: called "diverges on >= 2 metrics" in <= 0.05 of seeds.
- Own-shuffle nulls: for RV and for each Voynich stratum, the corpus mean of each primary metric against 30 within-page token shuffles (mean, sd, z, ratio).

## 5. Arm 1 Voynich evaluation and verdicts (fixed names)

For Currier A and Currier B separately: Voynich blocks (B = 60, leave-block-out within stratum) vs RV blocks on CONT, JOIN, EDGE; two-sided permutation p (10,000), z = (mean_Voynich - mean_RV) / sd_RV(blocks); Holm over the 6 tests.

- **RUNON_VERSE_FALSIFIED**: controls pass; in **both** A and B, >= 2 of the 3 primary metrics have p_holm < 0.01.
- **RUNON_VERSE_COMPATIBLE**: controls pass; all 3 metrics within +-3 SD (|z| <= 3) in both A and B, and not FALSIFIED.
- **RUNON_VERSE_MIXED**: controls pass, neither of the above.
- **INSTRUMENT_BLIND**: any section-4 gate fails (Voynich not evaluated for Arm 1).
- **DEFERRED**: Old English / breviary / Amiatinus / spacing arms (section 2).

## 6. Arm 2 instruments, controls and verdicts (fixed)

**Leg PAR (R82 paragraph reset).** R82's own code (`common82.prepare`, `perms`, `block_sums`, 200 position-stratified within-page permutations) run per page group on real Menota prose lines; pages are manuscript columns, split wherever lines are not physically consecutive. Pool: the medieval Menota texts with >= 30 paragraph starts at a line start. A block is a bootstrap draw of page groups until >= 535 across-paragraph pairs (R82's Voynich count). PARDROP z for LEX and ED1 exactly as `common82.measure`; **reset detected** iff max(z_LEX, z_ED1) >= 1.96.
- PC-PAR: 30 blocks (seed 16220), detection power >= 0.80. NC-PAR: in the same 30 blocks, paragraph-boundary labels moved at random among the contiguous line pairs of each page group (same count): detection rate <= 0.05.
- Voynich (eval): same machinery on `voynich_running` 10b lines (all pages). Sub-labels: **PAR_NO_RESET_CERTIFIED** (PC and NC pass, Voynich max z < 1.645), **PAR_RESET_PRESENT** (Voynich max z >= 1.96), **PAR_UNDECIDED** otherwise; also Voynich's within/across excess ratio against the real-block distribution (descriptive).

**Leg BRK (C1 line-break coupling, R86 engine).** `common86.Engine` (G = last-unit x first-unit MI, P = penultimate x second MI, W = within-line pair attestation in another page; within-page permutation null, 200 permutations) on real within-line junctions and same-paragraph line breaks of the PAR pool plus ABD. A block is a bootstrap draw of page groups until >= 500 break junctions; **continuity detected** iff z_G >= 1.96 or z_W >= 1.96 on the break set.
- PC-BRK: 30 blocks (seed 16221), power >= 0.80. NC-BRK: the same blocks with each break's following word taken from a break on a different page group (cross-page re-pairing): detection rate <= 0.05.
- Voynich (eval): `common86.records` breaks (R51 definition) on `voynich_running` 10b, same test. Sub-labels: **C1_CLOSURE_CERTIFIED_VS_REAL** (PC and NC pass, Voynich z_G < 1.645 and z_W < 1.645), **C1_CONTINUITY_PRESENT** (Voynich z_G or z_W >= 1.96), **C1_UNDECIDED** otherwise.

**Leg GAP (R86 C1b).** Needs >= 30 real line-internal blank-space junctions; the build found 5 (Menota) and 0 (Aberdeen, no markup). **DEFERRED** with data gate: >= 100 line-internal blank-space or picture-interruption junctions in a line-preserving real manuscript transcription.

Arm 2 verdict: **REAL_LAYOUT_CERTIFIED** (PC and NC pass for both PAR and BRK), **REAL_LAYOUT_PARTIAL** (exactly one leg passes), **INSTRUMENT_BLIND** (neither passes; Voynich legs not interpreted). GAP is reported DEFERRED in every case.

## 7. Order and files

`1620_fetch_menota.py`, `1621_fetch_aberdeen.py`, `1622_build.py` (done before this prereg), `1623_run.py controls` -> `results162/controls_162.json` (Arm 1 and Arm 2 controls; prints gate status), then `1623_run.py eval` refuses to run an arm whose gates failed and writes `results162/eval_162.json`. Fixed seeds: Arm 1 16200+, shuffles 16210+, PAR 16220, BRK 16221. Instrument fixes after a controls-only smoke test go into an addendum merged before `eval`.

## 8. What a result would and would not rule out

FALSIFIED would remove "Voynich lines are run-on verse copied across manuscript lines the way medieval Norse scribes did it" (text continuing across the line break, words split at line ends) for the metrics tested; it would not remove verse whose verse lines are the written lines (R80's domain), nor verse composed line by line with closed lines. COMPATIBLE would reopen run-on verse within C1's constraints. Arm 2 certifies (or not) that R82 and R86 detect real paragraph and line-break structure at Voynich's sample sizes on authentic manuscripts; it does not test drawing gaps (GAP deferred). All real controls are Old Norse (plus one Latin prose manuscript); Old English, Latin hymn and Romance run-on verse remain untested.
