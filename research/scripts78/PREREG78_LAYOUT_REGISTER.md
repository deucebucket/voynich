# Round 78 preregistration: is curved, labelled or isolated layout the o-rich register? (issue #292)

Written 2026-11-21 and merged before any round-78 statistic is computed on the Voynich text. Refs #292 (review proposal 5, `review/REVIEW_37_68.md` section 5 test 5; longer specs `review/parts/PART_C_section_scribe_picture_38_40_42_43_48_59.md` section 5 item 1 and `review/parts/PART_E_pictures_39_56_60_64_65_66_67_68.md` section 5 item 3) and #121. Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

Three observations point at one "o-rich register" in non-paragraph text:

- Rosette rings are o-initial-rich (0.62 of words vs 0.36 on other rings); with pages as the unit (the review's correction of round 65) the rank p is 0.148.
- Zodiac ring openers (the first word of each ring in ZL transcription order) are `ot`/`ok`-rich: 27 of 36, and 47 of 79 rings in all against 24.3 expected from each ring's own word mix, while ordinary paragraph lines avoid `ot`/`ok` starts (191 vs 402.7 expected; review, unpreregistered).
- Labels drop `qo` and use plain `o` (K03, rounds 48/60/64).

Hypothesis (owner's direction, issue #292): the register is tied to **layout** (curved, ring, radial, label, isolated text) rather than to page, section or scribe. If so, a page that carries both paragraph text and non-paragraph text shows the difference **within the page**, and a ring's opener excess survives when the ring's start is chosen from the image by a rotation-invariant rule. If the register is a page/section/scribe property, the within-page difference is about 0; if the opener excess is a transcriber artefact (ZL starts each ring at an `ot`/`ok` word), it falls to the expected count under the image rule.

Known before this file (disclosure): the review's numbers above; round 71's zodiac result (no step at Taurus/Gemini); the count of ZL locus types per page in corpus 10b (which pages carry paragraph, circle, radius and label loci, and how many tokens of each); the first and last words of every ZL circle line in corpus 10b (printed while mapping ZL lines to drawn rings); one polar unroll of f71r made to check that round 39's wheel centres unroll the rings flat (it shows small drawn markers in two rings). No o-initial, `ot`/`ok`, `qo` or ending rate by layout type, no within-page difference and no opener count has been computed by the author of this round.

## Data

- **Voynich**: corpus 10b `voynich_all` (`scripts10/lib10.py`, `L.load_corpus("voynich_all", version="10b")`), all loci, lib10 10b units. Tokens with an `@` unit in the scored position are kept but cannot match a feature that needs that unit.
- **Text unit** = one ZL locus line (`ln`). Each unit has one layout type from its ZL locus code (`loc`, the letter after the position mark):
  - **PARA**: paragraph loci `P0`, `P1` (body text).
  - **PISO**: paragraph loci `Pb`, `Pc`, `Pr`, `Pt` (free-floating block, centred, right-justified, title line: isolated short text set apart from the body).
  - **RING**: circle loci `C*` (text on a circle).
  - **RAD**: radius loci `R*` (text along a radius).
  - **LABEL**: label loci `L*`.
- **Blocks**: page (`pg`; `fRos` is one page); bifolium = ZL `$Q` + `$B` page header (`ledger/sources/voynich_nu_transliterations/ZL3b-n.txt`, as round 42; fRos and any page without a header are assigned by quire from the header of the nearest page in the same quire and listed in the report); scribe cell = hand `hd` x Currier `cu` (None kept as its own level); section `se`.

## Features (per token unless stated; first and second units from lib10 10b tokenization)

- **F_o**: first unit is `o`.
- **F_otok**: first unit `o` and second unit `t` or `k`.
- **F_qo**: first unit is `qo`.
- **F_end**: final-unit class, one of {y, n, l, r, s, m, o, other}.

Two positions: **TOK** (every token of the unit; the register) and **START** (the first token of the unit; for RING the ZL first word; for single-word labels TOK = START).

## Tests

### A. Within-page paired layout contrast (primary)

For layout X in {RING, LABEL} (primary) and {RAD, PISO} (secondary) against PARA. Eligible page: at least 3 X tokens and at least 10 PARA tokens (START: at least 2 X units and 5 PARA units).

- Per page p: d_p = rate_X,p - rate_PARA,p for F_o, F_otok, F_qo. For F_end: d_p = TVD_p - mean TVD_p under the within-page locus permutation (200 permutations per page), where TVD is the total-variation distance between the X and PARA final-unit class distributions.
- Statistic: D = sum_p w_p d_p / sum_p w_p, w_p = n_X n_PARA / (n_X + n_PARA) (tokens; START uses unit counts).
- **Null 1, pages as units (the review's correction)**: sign-flip of the d_p over pages (exact if at most 16 pages, else 20,000 random flips).
- **Null 2, loci within page (#292)**: layout labels of whole loci (all X and PARA units of the page) permuted within page, D recomputed; 5,000 permutations.
- A test's p is the larger of the two (both must hold). One-sided by prediction: F_o up, F_otok up, F_qo down; F_end up (excess TVD > 0).
- **Primary family (Holm, 11 tests)**: {RING, LABEL} x {F_o, F_otok, F_qo, F_end} at TOK (8); F_o at START for RING and LABEL (2); test B below (1).
- Secondary (reported, Holm within its own family): RAD and PISO contrasts; START versions of the other features; the same paired statistic with **bifolium** blocks and with **hand x Currier** blocks in place of pages (Null 1 = sign-flip over blocks, Null 2 = locus permutation within block); RING vs LABEL within page (pages with both, mainly zodiac).
- Effect sizes reported: D, the unweighted mean of d_p, the number of pages with d_p > 0, and the pooled (unblocked) rates per layout type for context. Pooled rates are never tested.

### B. Ring openers with image-locked start points (primary)

Rings: circle units with at least 5 words, minus f57v:3 and f57v:5 (single-glyph sequences; excluded as the review did).

**Image rule (rotation-invariant)**. For every ring on a diagram with a known centre (round 39 `results39/wheels.json`; rosettes from round 65 `scripts65/lib65.py` CENTRE refined by eye; f85r2 and f86v4 by eye; centres are written to `data78/ring_bands.json` before any opener count):

1. Unroll the page image (`library/manuscripts/voynich/source/`) to polar coordinates about the centre (0.25 degree columns, angle clockwise from 12 o'clock). From the unroll, read by eye the radial band (r_in, r_out) of each text ring and assign it to its ZL circle line (outer to inner in ZL order, checked against word counts and the visible words), and record any drawn start marker (a small drawn sign inside the text band) with its angle. Written to `data78/ring_bands.json` before any opener count.
2. Ink per column = share of band pixels darker than the band threshold (band median minus 0.45 x (band median - band 2nd percentile)); a column is empty if its ink share is below 0.02 after a 3-column running mean. Gaps are maximal runs of empty columns (cyclic); gap size = arc length in pixels at the band's mid radius.
3. **Gap-rule start** = the first word clockwise after the largest gap (anticlockwise for `Ca` loci).
4. **Mapping the gap to a word**. n = number of ZL words in the ring. The n largest gaps cut the ring into n ink clusters; the cluster after the largest gap is c_0. Cluster arc widths are compared with the ZL word lengths (EVA characters) under every cyclic shift k (word k at c_0), Pearson r. The ring is **locked** if at least n gaps exist, the best r is at least 0.5, the best r exceeds the 95th percentile of the best-over-shifts r for 200 random permutations of the word lengths, and the best r beats the second-best shift by at least 0.05. The gap-rule start word is then word k. Unlocked rings are not scored under the image rule.
5. **Marker rule** (secondary): where a drawn marker was recorded, the first word clockwise after the marker, mapped with the same shift.

Statistic: O = number of locked rings whose start word is F_otok; E = sum over those rings of the ring's own F_otok share. Null: one word drawn at random from each ring (equivalent to a random rotation), 20,000 draws; one-sided p for O above the null. Page-level check: sign-flip over pages of (O_p - E_p), exact. B's p is the larger of the two. Reported alongside: the same statistic in ZL order on all eligible rings (replicating 47/79) and on the locked rings only; the share of locked rings where the gap-rule start equals the ZL start (k = 0); zodiac and non-zodiac separately; F_o at the gap-rule start.

Sensitivity (reported, not in the verdict): uncertain spaces merged (`lib10.merge_uncertain_spaces`) before mapping; empty threshold 0.01 and 0.04.

## Controls

All controls use the real Voynich unit skeleton: the same pages, units, layout types and words per unit.

- **Positive, planted register (every primary feature of test A)**: base = Voynich with words shuffled within page (seeded; layout link destroyed), then in X units only: F_o, each word not starting with `o` gets `o` prepended with probability 0.20; F_otok, each word gets `ot` or `ok` prepended with probability 0.10; F_qo, each `qo`-initial word loses `qo` with probability 0.5; F_end, each `y`-final word has the final `y` replaced by `l` with probability 0.3. One planted feature per run, 30 seeds (78100-78129), scored exactly as the Voynich text. Also the #292 control: Latin Bede and Italian Dante filled into the skeleton in reading order from a seeded random start, with the 0.20 `o`-prefix plant on X units (30 seeds each, 78130-78189). A test is **powered** if its planted effect is detected (its p < 0.05, both nulls) in at least 80% of seeds.
- **Positive, opener (test B)**: words shuffled within each ring; at the gap-rule start of each locked ring, with probability 0.5, the start word is replaced by a random F_otok word of the same ring (or page if the ring has none). 30 seeds (78200-78229). Powered if detected in at least 80% of seeds.
- **Negative, shuffled layout labels within page**: layout labels of whole loci permuted within page (seeded), full test A run as if observed. 30 seeds (78300-78329). Pass: each test significant (p < 0.05) in at most 10% of seeds.
- **Negative, paragraph-vs-paragraph split**: on each page, a random half of the PARA units is relabelled as pseudo-X, the rest PARA; test A run. 30 seeds (78400-78429). Pass as above.
- **Negative, random ring rotation (test B)**: each ring's start rotated to a random word, test B on the ZL and on the gap-rule statistic. 30 seeds (78500-78529). Pass as above.
- **Language and generator controls on the skeleton, unplanted**: Bede, Dante, substitution-encrypted Bede (`lib10.substitution_encrypt`, seed 1), the Timm-style fake (`scripts23/sf23/nulls.py::timm_tokens`, generated on the Voynich skeleton) and token-shuffled Voynich (within page), 30 seeds each (78600-78749). Pass as above. Letter features for the language texts: same definitions on letters (`o`, `ot`/`ok`, `qo` never occurs, final letter class).
- If a primary test's positive control is not powered, that test can only be "not detectable at this size", never "absent".

## Decision rule

- **Layout register supported**: at least one of {RING, LABEL} x F_o (TOK or START) passes Holm in the primary family with D > 0, the controls pass, and the bifolium and hand x Currier block versions agree in sign. "Strong" if D >= +0.15 (the review's predicted +0.15 to +0.25 within page), otherwise "smaller than predicted".
- **Not layout (page/section/scribe)**: every powered F_o contrast is not significant and its D is below +0.05 within page, while the pooled (unblocked) layout difference is at least +0.10.
- Otherwise **inconclusive** for that layout type.
- F_otok, F_qo and F_end are reported per layout type with the same rule ("tied to layout within page" / "not within page" / "inconclusive").
- **Ring openers**: "real start" if B passes Holm; "transcriber artefact" if B is not significant, its control is powered, O is at most E + 2 sd of the null, and the ZL-order count on the same rings is significant; "unresolved" if fewer than 15 rings lock or the opener control is not powered.

## Outputs

`scripts78/780_units.py` (unit table and blocks), `scripts78/781_ring_geometry.py` (unrolls and `data78/ring_bands.json` use), `scripts78/782_ring_starts.py` (gap rule, mapping), `scripts78/783_tests.py` (test A, B), `scripts78/784_controls.py`, `scripts78/785_verdict.py`; results in `results78/` (new files only). CPU only, at most 2 processes, `nice -n 10`. No network calls. Report `scripts78/REPORT78_LAYOUT_REGISTER.md`.
