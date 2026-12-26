> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Part B: text statistics and encodings (rounds 49, 74, 75, 76, 77)

Read-only on origin/main (detached worktree `rev6979`).
Spot reruns: 1 thread, `nice -n 10`.
No published report, script or results file was edited.
Check scripts: `review/checks69/B/check49.py`, `check74.py`, `check75.py`, `check76.py`, `check77.py`.
check74 and check77 copy `lm44.py`, `common74.py` and `common77.py` into a scratchpad sandbox.
That way their caches never land under `results*/`.
I confirmed `results44/` and `results74/` gained no `cache/` directory.

Gitignored inputs symlinked from the main tree (read-only):
- `data15/manifest15.json`
- `data15/corpora`
- `ledger/sources/voynich_nu_transliterations`

No decipherment is claimed or implied. Everything below is a number against a control.

## 1. Verdict table

| Round | Grade | One-line reason | Spot check: reported vs reproduced |
|---|---|---|---|
| 49 | sound with caveats | The negative holds. A weak-regime positive control (added here) also recovers keys. The z of -10 to -24 against shuffled nulls is a regime mismatch, not evidence. | nwce ratio 0.9714 / best E 0.9959 vs 0.97140 / 0.99594 |
| 74 | sound with caveats | A and C hold. C is four independent transcribers, not five, and the carvings barely touch final units. One sentence of B's exploratory reading is wrong. | Voynich F1 0.855 (fold 0 0.856), Bede 0.249, FSG 0.857; h2_cat 2.604 to 2.880, h2_in 2.282 to 2.100: all identical |
| 75 | verdict overstated (label) | The numbers are exact. "Separate vocabularies favored" names a positive hypothesis, but the evidence is that one edge-rewrite family fails. Delta-rho does not discriminate: unrelated English vs Italian gains +0.22. | G 0.0947, Delta-rho -0.0111, C_nb 0.0159 (z 2.50), C_pos z 1.56, 53 pairs: identical |
| 76 | verdict overstated (registry, item 2) | The positive control failed, but the registry enters G4 "rejected". The F1 "negative" is an artefact of testing only 0% and 100% last-letter fixes: a partial fix reaches 0.855. The word-length yardstick is tighter than the gap between two halves of one Latin text. | Voynich EVAL wl 4.244, Dante 3.995, z -6.2: identical; Italian K=7 plain F1 0.000, d_last 1.000: identical |
| 77 | sound with caveats | The verdict is honest ("undecided, method fails its positive control"). Two sentences read a powerless null as a finding. The N=5000 hits rest on a heavily conditioned null. | N=2000 cell means (hapax, h2, wlen, f1, mg) of biological_B and herbal_A: identical to 4 decimals |

Prereg before results, from `git log`:
- 49: prereg `bb1990f` 09:21, results `4928c14` 15:52.
- 74: `31deb1c` 16:11, then `51d3041` 16:27.
- 75: `e1c4924` 16:15, then `2898029` 16:25.
- 76: `d72ec2f` 16:18, then `0e53582` 16:42.
- 77: `4f8977d` 16:33, then `a059581` 17:33.

In every round the prereg commit comes first. The run times in the logs fit the gaps:
- 74 Part A: 418 s.
- 75: 181 s.
- 76: 81 sweep jobs at about 35 s each on 3 processes.

So I find no sign that a statistic was computed before its prereg. I cannot prove none was, especially for 75 (10 minutes apart).

Checked against the first review's five problem types:

| Problem type | 49 | 74 | 75 | 76 | 77 |
|---|---|---|---|---|---|
| (1) "N of 23" or tau as a gate | no (D_gain sign only) | no | no | no (explicitly avoided) | no |
| (2) wrong-unit null | no; shuffled-Voynich gain null is the wrong regime (see below) | AUC over setting x seed values is pseudo-replicated | no (bifolium labels) | page-halving yardstick is the wrong scale for between-text comparisons | right unit; N=5000 null over-conditioned |
| (3) void or wrong-regime positive control | PC stronger than Voynich's regime, but holds when rerun in regime | Part B PC failed by design (Bede shorter than Voynich) | PC-V cleaner than Voynich's regime; partly holds in regime | PC "matched F1" is void (analytically 0 for both) | PC failed (power), reported |
| (4) same-model blind readers | none | none | none | none | none |
| (5) claim vs board | 49 not entered in K17 or the registry (stale, not contradictory) | consistent | round not on the board; README carries the overstated label | registry G4 "rejected" despite the failed PC | not on the board (fine: undecided) |

## 2. Round 49: keyed reading orders / transposition (#144)

### Does the code do what the prereg says?

Yes.
- Orders: `common49.py:172-233`.
- Columnar decryption: `common49.py:236-252`. Exhaustive to length 6 (`:300-305`), hill climb at 7-8 (`:259-289`).
- Identical search on 30 shuffled, 30 Timm and 5 languages: `491_search.py:131-150`.
- Holm over 6 families: `493_verdict.py:84`.

Minor points:
- The family-B "best" chooses only between glyph_rev and mirror (`common49.py:390-395`). The prereg's {as is, glyph_rev, mirror} applies only to the PC (`490_pc.py:57-59`). So B's gain is negative by construction. This changes nothing.
- PC-E enciphers at the page unit only (`490_pc.py:31`). Voynich's best E cell is the paragraph unit, which had no PC of its own.

### Controls and regime

The PCs use Bede and Dante. Their next-word structure is 2-3 times Voynich's:
- nwce ratio of the correct order: Bede 0.939, Dante 0.909, Voynich 0.971 (`results49/search.jsonl`).

So the question is whether the search still finds a key when the plaintext is as weakly structured as Voynich.

Added test (`check49.py`): encipher Voynich itself with a page-columnar key, then run the round-49 search.
- Keys recovered exactly in 6 of 6 cases (length 5 and 7, 3 seeds each).
- Cipher-order ratio 0.996-0.998, back to 0.9714 after decryption.

So the instrument works in Voynich's regime. The negative is stronger than the report claims.

### Is the 0.971 structure line position?

Added test: a within-page shuffle that keeps line-first, line-last and interior slots separate.
- Null mean 4.5294 vs the plain within-page shuffle 4.5300. Voynich 4.4004, z -33.5.
- Share of the gap explained by line position: 0.00.

So "the transcribed order has next-word structure" is word-to-word, not a line-edge artefact.

### Nulls

The gain null (best gain on shuffled Voynich and Timm) starts from a text with no structure (ratio 1.00 or 0.99). Voynich starts at 0.971. Any transposition of a structured text loses structure; any search on an unstructured text finds a small positive maximum. So z -10 to -24 (`REPORT49_READ_ORDER.md:9`, `:73-75`) measures only that the original order is structured.

The correct comparators are the five correctly ordered languages. They also lose: -0.05 to -0.21 for C, D and E, against Voynich -0.024. The report says this.

The quotable evidence is:
- ratio 0.971, z -30;
- the weak-regime PC above.

The z values against the gain null should not be quoted as a test statistic.

### Verdict

"No tested keyed reading order makes the Voynich text more language-like" follows.

"Voynich looks like a text that is already in its reading order" (`REPORT49_READ_ORDER.md:9`) is supported for page and paragraph transpositions of the tested families. A columnar-enciphered text of Voynich-like structure would show a ratio of about 0.997, not 0.971.

Direction is untested, correctly flagged (A and G fail their PCs, `:11`).

### README / CHANGELOG

`README.md:57` and `CHANGELOG.md:18` match the report.

The registry (`hypotheses/registry/keyed-read-order-transposition.yaml`) and K17 still cite only round 21. That is stale but not contradictory.

**Grade: sound with caveats.**

Minimal fix:
- Drop "z -10 to -24" as evidence, or label it "against an unstructured null (regime mismatch)".
- Add the weak-regime PC and the position-preserving null (`check49.py`).
- Add round 49 to K17.

## 3. Round 74: boundary F1, cores, carving / transliteration (#291, #34, #36)

### Code vs prereg

Matches.
- The fast KN-2 is checked against `lm44.KN` (`common74.py:115-129`; `partA.json: fast_check`).
- The fold slicing is checked against `lm44.fold_split` (`common74.py:92-94`).
- I reproduced F1 0.8547 (fold 0 0.8559) and Bede 0.2485.

### Part A

The instrument check passes, and the PC is in the right regime: a planted terminal class at p 0.85 gives 0.919.

The report itself says the high F1 is inherited by every simulator built from Voynich chunks (`REPORT74:9`, `:126`). That is the right reading: reaching Voynich is necessary for these families, not evidence for them.

Two caveats:
- The "separates (AUC >= 0.9)" values (`744_verdict.py:33-83`) pool setting x seed values. The 3 seeds of one setting are not independent, so the AUC overstates separation. Families are the project's own simulator sets, not the families as such.
- Vietnamese (0.847) and pinyin (0.984) reach Voynich. The isolating-language contender is the only *natural-language* family the F1 does not exclude. The registry entry notes F1 only (`isolating-syllabic-language.yaml:29`).

### Part B

The preregistered verdict, "inconclusive", is honoured (`REPORT74:10`, `:89`). The PC failed by design: Bede (24k words) is shorter than Voynich, so planted rare markers fall under the n >= 100 floor.

One exploratory sentence is wrong: "Inside the core the text is more ordered than at the edges" (`REPORT74:10`; also implied at `:102`).

`check74.py` splits within-word transitions:
- edge-involving pairs: H(next|prev) = 1.076 bits (n 39,725);
- interior pairs: 2.100 bits (n 74,883).

The edges are the most ordered part of the word. h2_in falls from 2.282 to 2.100 when edges are stripped because pooling the two pair populations under shared first units inflates conditional entropy. It is a context-mixing effect, not more order inside the core. The core h2_in (2.100) equals the interior-pair value exactly.

"Cores far below their own shuffle (z -328)" stands.

### Part C

Transliterations (pages, tokens from the parser in `743_carving.py`):

| Transliteration | Pages | Tokens |
|---|---|---|
| ZL3b | 206 | 35,036 |
| RF1b | 206 | 34,620 |
| GC2a (v101) | 206 | 36,663 |
| FG2a (FSG) | 202 | 33,233 |
| CD2a (Currier) | 131 | 16,237 |

- GC2a, FG2a and CD2a are in their own alphabets, with spacing set by their own transcribers. They are genuinely independent of ZL for word breaks (file headers checked).
- RF1b is a ZL-family reference file: same spacing source, and its paragraph starts are taken from ZL3b (`743_carving.py:92-93`). So the independent count is 4, not 5. Currier covers 131 pages.

C2 holds in all four: F1 0.853-0.864; FSG reproduced at 0.8566. That is real robustness to transcriber judgement on spaces.

The six "EVA carvings" add almost nothing for C2. Share of words whose final unit is identical to E0:

| Carving | Final unit identical to E0 |
|---|---|
| E1 | 0.997 |
| E2 | 0.998 |
| E3 | 0.999 |
| E4 | 1.000 |
| E5 | 0.836 (the only one that re-carves `iin` / `aiin` finals) |

A one-glyph boundary F1 driven by the final unit cannot move when the final unit does not change. For C2, "robust in six carvings" is close to tautological. For C1 the carvings are a fair test.

### README / registry

`README.md:87` and `CHANGELOG.md:12` match the report and do not repeat the wrong sentence.

`carving-transcription-robustness.yaml:33` says "five transliterations ... six EVA carvings". That should read "four independent transcriptions; carvings test C1, and C2 only through E5".

K42 and K43 entries are scoped correctly.

**Grade: sound with caveats.**

Minimal fix (wording only):
- B: replace the sentence with "Edge transitions are the most predictable (1.08 bits vs 2.10 for interior pairs). Stripping lowers pooled h2_in because it removes the mixing of two pair populations; the cores remain far below their own shuffle."
- C: "four independent transcriptions (RF1b is ZL-derived); for C2 the carvings are informative only where they change the final unit (E5)."

## 4. Round 75: Currier A/B rewrite mapping (#43, #188)

### Code vs prereg

Matches.
- Rules: `common75.py:116-228`.
- Held-out statistics: `:344-416`.
- Deviation 1 (prefix/suffix overlap) is disclosed.

Every number I reran reproduced: G 0.0947, R_closed 0.142, Delta-rho -0.0111, 53 pairs, C_nb 0.0159 (z 2.50), C_pos 0.0431 (z 1.56). The same 8 rules came out in the same order.

### Nulls

- The bifolium label permutation is the right unit (49 blocks, none mixed).
- The partner null holds frequency and edge glyphs fixed.
- The added within-page shuffle condition is what stopped a false pass at P3 pooled. That is good design, and the report explains it (`REPORT75:14`, `:44`).

### Controls and regime

PC-V plants 4 rules that the rule family can express fully (R_closed 0.377). Voynich's rules close only 0.142 of the A/B gap.

The context test maps neighbours through f. When most of the A/B difference is not captured by f, neighbours are mismapped, and power should drop. No control tested that regime.

Added test (`check75.py`): PC-V plus a type-consistent internal respelling of a fraction phi of A2 types. These are the same items in the same contexts, but edge rules cannot express the respelling.

| phi | R_closed | Pairs | C_nb partner z | C_nb obs vs 5-seed shuffle max |
|---|---|---|---|---|
| 0.5 | 0.19-0.22 | 18-19 | 3.1-3.2 | 0.056 vs 0.041-0.048 (pass) |
| 0.7 | 0.14-0.16 | 13-14 | 5.6 / 2.4 | 0.095 vs 0.052 (pass) / 0.037 vs 0.051 (fail) |

So in Voynich's regime the test keeps partial power, about 50% with this few pairs. The planted C_nb (0.04-0.09) is 2-6 times Voynich's 0.016. The negative for "context-preserving edge rewrite" is therefore reasonably supported.

### Delta-rho (P2) is not a valid discriminator

NC-U (unrelated English vs Italian) gains Delta-rho +0.222 (`results75/ab_mapping.json` controls). That is more than PC-L (+0.106). Delta-rho depends on the identity baseline: near-zero overlap texts gain from any map, while Voynich (identity overlap 0.33) can lose.

`REPORT75:13` cites the PC gains (+0.11 to +0.41) and omits NC-U's +0.22. P2 should be dropped from the evidence, or reported beside NC-U.

### Verdict label

"SEPARATE VOCABULARIES FAVORED" is the preregistered label (`PREREG75:86`, `750_run.py:330`), so the report follows its rule. But the label asserts a positive alternative that was not tested. No control shows a signature that separate vocabularies have and a rewrite lacks. The evidence is the failure of one mapping family (<= 8 edge rules), plus a descriptive comparison: R_closed 0.142 vs NC-U 0.121.

The report's own limit (`REPORT75:116`) says as much. The headline and `README.md:88` do not.

Hand is confounded too: A is hand 1, and the only hand-fixed cell gives 3 pairs.

### README / board

`README.md:88` and `CHANGELOG.md:14` print the label as the verdict. No registry entry exists.

**Grade: verdict overstated (label; numbers sound).**

Minimal fix (wording) for the README, CHANGELOG and any registry entry:

> "No context-preserving edge rewrite found: up to 8 prefix/suffix rules move frequency mass from A to B (held-out coverage 0.332 to 0.427), but mapped pairs do not keep neighbours beyond page co-location, line position or rank. The rules close 14% of the gap, against 12% for unrelated English vs Italian. Not tested: internal or lexically diffuse rewrites, a shared generator with different tables."

Also:
- Drop Delta-rho as evidence, or quote it beside NC-U's +0.22.
- Add the in-regime PC (`check75.py` design) to any rerun, into `results75b/`.

## 5. Round 76: many-to-one (T9) squeeze (#155)

### Code vs prereg

Matches. The vectorised F1 was checked exactly. The overfitting guard ran and passed. The same sweep was run on the Voynich target and on the PC target, so search freedom is equal.

### The positive control failed, and the report mostly says so

The top-line verdict (`REPORT76:7`) reads "inconclusive as a positive test", which is correct.

Two readings of negatives go beyond what the control licenses.

**1. F1 (`REPORT76:10`, "The positive control matched F1, so this negative can be read").**

The match is void. Plain squeezes give F1 0 analytically, for squeezed Caesar and for any Bede squeeze alike. The last-letter variant gives 1 by construction. Matching 0 to 0 says nothing about whether the method can find 0.855.

The variant set tested only the two extremes of the project owner's ending-letter fix: always or never a separate final sign. `check76.py`, reported Italian K=7 partition, final letter from a separate alphabet with probability p:

| p | F1 |
|---|---|
| 0 | 0.000 |
| 0.25 | 0.407 |
| 0.50 | 0.670 |
| 0.60 | 0.751 |
| 0.70 | 0.825 |
| 0.80 | 0.888 |
| 1 | 1.000 |

Voynich's 0.855 sits at p of about 0.75. So the F1 result rejects only the pure extremes, not the ending-letter fix.

**2. Word length and type/token.**

The tolerance s_m comes from page halvings of one Voynich half (wl s_m 0.040, `results76/calibration.json` sd). Between-text variation inside one language is far larger:
- Caesar first vs second half: 6.05 vs 6.27 letters, 5.4 s_m.
- Bede: 6.08 vs 6.00.
- Dante: 3.92 vs 4.01.
- Caesar vs Bede: z -5.4 (`REPORT76:55`).

That is why the PC failed. It also means "fails the triangle" for Bede and Dante amounts to "these two texts do not have 4.24 letters per word". That filters source texts; it does not test the mechanism.

The report's limits (`:145-146`) half-say this.

### Doubling instrument check

The check used one shuffle (`761_calibrate.py:123`, seed 7640: 7.82). The same file's 10-shuffle mean is 7.23 (EVAL ratio 1.25; `calibration.json: voynich_extras`). That ratio is consistent with K06 (ratio 1.29, z +4.4 against the shuffle sd).

The check fails because it measures against s_m (between-half spread 0.96), not against the shuffle sd. So "doubling is mostly a frequency effect" is right about the level, but it does not contradict K06's order excess. `REPORT76:11` should quote the 10-seed mean and say so.

### Registry inconsistent with the failed PC

`hypotheses/registry/many-to-one-t9-squeeze.yaml:30-32,36` sets G4 "rejected", with F1 and word length as the reasons. Under the house rule, a round whose PC failed cannot reject. And both reasons are either an artefact (F1 extremes) or a source-text filter (word length).

**Grade: verdict overstated (registry G4 and report item 2; top line fine).**

Minimal fix:
- Registry G4: "partial (blind for the mechanism)". Text: "Bede and Dante are excluded as T9 sources by word length (analytical). Pure 0% / 100% last-letter variants miss F1; partial variants were not tested. PC failed: K not identifiable."
- `REPORT76:10` wording: "F1 0 or 1 by construction in the tested variants; a partial final-sign rate reaches 0.855 (review check)."
- Rerun spec, into `results76b/`:
  - add a partial d_last with rate p (fit on FIT, read on EVAL);
  - use a word-length-matched source slice (mean 4.1-4.4 letters, e.g. a Dante or Italian prose subset chosen by a rule fixed before scoring);
  - widen the yardstick to s_m plus the within-source half-to-half spread of the source text.
  - The PC is Caesar with a known p of 0.75 and K=9. Pass if p is recovered within ±0.1 and wl/ttr match under the widened yardstick.

## 6. Round 77: token-matched section comparison vs bifolium-block null (#293)

### Code vs prereg

Matches. Every N=2000 cell mean I reproduced matched to 4 decimals.

Deviations:
- **Deviation 1** (`REPORT77:226`): the null replicate rule was changed after a first run. Permutations are now redrawn until every pseudo-cell reaches N. The change is disclosed, and was made after the first run. At N=5000 it rejects 19,705 permutations for 1,000 kept, so the conditioned null is narrow. The 2 Holm hits at N=5000 vanish at b=4 (`:111`). They are fragile.
- **Deviation 4**: the shift profile was added post hoc. It is labelled descriptive.

### Why the PC failed

The report's diagnosis is correct (`REPORT77:7`). Stars B is 6 bifolia, so 3 blocks at b=2, and Holm over 27-155 tests needs z of about 3.1-3.5.

I checked one alternative explanation: the null uses 10 draws per pseudo-cell against 200 for the observed (`analysis77.py:227`). That adds only 0-3% of the null variance for prefix and m/g (`check77.py`). Matched draws would move z from -2.56 to -2.59 and from -2.29 to -2.30. So the failure is unit count, not draw noise.

The planted shift (4-fold in line-edge rates) is larger than Voynich's real spread (m/g 0.12-0.29). So the Voynich block-null results are uninformative, not negative.

### Mildly overstated sentences

- `REPORT77:8`: "most section differences ... are not distinguishable from drift along the writing order at this sample". Given the failed PC, this should read "the block null has no power at this number of units; no conclusion about drift". The caveat is there; the main clause still reads as a finding.
- `REPORT77:10`: "the false-positive side of the method is clean". A method with no power trivially returns "none" on halves. The 10 of 10 is uninformative about specificity.
- The README row (`README.md:90`) is accurate ("undecided ... classes exploratory").

### Relation to the review's test 6

The review's test 6 specified a 30% unit-swap plant on pharma. Round 77 used a planted line-grammar change on stars B instead. The review expected 2-4 of 23 units to survive a fair null; round 77 found 0-2. That is consistent, but the PC failed, so not certified.

**Grade: sound with caveats.**

Minimal fix (wording):
- `:8`: "no power at this number of bifolia (planted 4-fold shift z -2.6); not evidence of drift".
- `:10`: "halves give none, as expected for a test without power".

Rerun spec for power, into `results77b/`:
- one preregistered omnibus statistic per pair (Mahalanobis distance of the 9-metric vector, null covariance from the block null), so Holm runs over pairs only (10 or 3);
- b=1 primary and b=2 as the drift check;
- the same plant plus a 2-fold plant.

## 7. What these rounds jointly establish

### Word-break predictability (K43)

The most robust fact in this set. The one-glyph boundary F1:
- is 0.855 (10-fold), reproduced;
- is the same in Currier A and B (0.857 / 0.852) and in both halves of the book;
- is the same under four independent transcribers (0.853-0.864, Currier on 131 pages);
- is not an artefact of transcriber spacing;
- is a function of the final unit: carvings that keep it keep F1.

Round 74 B adds that the edge transitions are the most ordered part of the word (1.08 bits vs 2.10 interior). Word-end marking survives partly on stripped cores (0.585; A 0.33, B 0.61), so it is not only the derived edge class.

This agrees with 44 (order-5 0.877-0.906) and 58 (AUC 0.987).

### Word order

- 49 shows real word-to-word structure inside the page (ratio 0.971, z -30). It is not line-positional (0% explained by slot class).
- Together with K42 (W at the break null, 74 C), it must come from within-line pairs.
- 76's doubling level is about 80% frequency; the about 25% excess matches K06.

### Currier A vs B

- Same word-end machinery (74: F1 and edge class identical).
- Different glyph-sequence entropy (h2_cat A 2.72 vs B 2.42; 74 B).
- Different frequent vocabulary that no context-preserving edge rewrite links (75).
- Every bifolium is pure A or pure B (75 prereg, 49 blocks; consistent with 42).
- A is hand 1 throughout, so "language" and "hand" are not separable. The one hand-fixed cell is too small.

### Section effects

- 77 cannot separate a section effect from writing-order drift; its PC shows the block null has no power at 3-12 units per section.
- This neither confirms nor refutes 38 (page-exchangeable p 0.004, which the first review already called liberal) or 42.
- Post hoc and descriptive: at matched N, the frequency profiles of herbal A/B, pharmaceutical and stars are flat while form and line-edge measures move. Biological B differs in both.

### Encoding families: what is constrained and what is left open

| Family | Constrained by | Left untested |
|---|---|---|
| Transposition (word-order keys within page/paragraph) | 49: strongly. A page/paragraph columnar, every-nth or column-wise cipher of a text as structured as Voynich would show ratio about 0.997, not 0.971 (weak-regime PC recovers keys) | Reading direction; keys > 8; per-page keys; cross-page transposition; glyph-level transposition inside words |
| Many-to-one squeeze (T9) | 76: Bede and Dante excluded as sources by word length; pure 0/100% last-letter variants miss F1 | Partial final-sign rates (reach F1 0.855); word-length-matched sources; letter-group keys. K not identifiable |
| Verbose cipher | 74: 3 of 29 project simulators reach F1 (positional one-group-per-letter or tight classes only) | Any scheme with a dedicated word-final group (reaches by construction, like the planted control) |
| Slot / table generator | 74: reaches F1 (inherited); nothing here discriminates against it | The F1 test cannot fail for generators built from Voynich chunks |
| Natural isolating language | 74: pinyin 0.984, Vietnamese 0.847 reach F1; the only natural-language family not excluded by K43 | h2, word length and closed lines for these corpora under the same carving tests |
| Abbreviation (project simulators) | 74: 0 of 12 reach (best 0.776) | Real scribal abbreviation with a closed final-sign class |
| A/B as respelling | 75: no context-preserving edge rewrite with <= 8 rules | Internal or diffuse respelling; a shared generator with different tables |

### Robust, fragile, artefact

- **Robust:**
  - K43 across transcribers;
  - K42 across transcribers;
  - 49's ordered-text fact;
  - A/B share word-end machinery.
- **Fragile:**
  - 77's two N=5000 hits;
  - 75's P3 pooled partner-null pass (killed by the shuffle condition, correctly);
  - the AUC "separations" in 74 A.
- **Artefact:**
  - 76's F1 "never reached" (two variant extremes);
  - 74 B's "cores more ordered than edges" (pair-mixing);
  - 49's z -10 to -24 (null regime).

### Contradictions with earlier rounds

- 76 "doubling mostly frequency" vs K06 (ratio 1.29, z +4.4): no contradiction once the 10-seed shuffle mean (ratio 1.25) is used; the instrument check used the wrong yardstick.
- 77 vs 38/42: 77 is powerless, so it does not overturn 38's section effect. It supports the first review's view that 38's page null was liberal only weakly.
- 74 C vs round 8 Part B (carving): 74 supersedes it for C1 and C2; h2 does move with the carving (2.33-2.91), as round 8's critics said.
- 49 vs 21 (K17): consistent; 49 extends it to columnar keys.

## 8. New discriminating tests (existing data)

**T1. A/B: do edges or cores carry the A/B difference?**
- Data: 74's edge rule plus 75's split.
- Statistic: Jensen-Shannon divergence A vs B of edge units (first and last) and of stripped cores, each against the bifolium label permutation (100 seeds).
- Prediction:
  - edge respelling (dialect): edge JS high, core JS at null;
  - separate tables or vocabularies: core JS high as well.
- Positive control: PC-V (edge rules on A1/A2), where edges must differ and cores must not. Negative control: A halves.
- Expected: PC-V edge/core JS ratio > 3. Voynich: ratio about 1 if the vocabularies are separate.
- Discriminates dialect respelling from separate tables, which 75 could not do.

**T2. Partial final-sign squeeze with a word-length-matched source.**
- Fit K, partition and final-sign rate p on FIT; read h2, wl, ttr, F1 and edge on EVAL.
- The yardstick includes within-source half-to-half spread.
- Positive control: Caesar with known K=9 and p=0.75; pass if p is recovered within ±0.1.
- Negative control: shuffled Voynich.
- Prediction if the T9 family is viable: one p (about 0.75) matches F1 and edge lock-in together, and h2 stays within the widened tolerance. If F1 and edge need different p, the family fails on its own terms.
- Effect: F1 moves about 0.08 per 0.1 of p (check76), so p is identifiable to about ±0.05.

**T3. Omnibus section contrast with power.**
- One Mahalanobis statistic per pair (9 metrics, block-null covariance), b=1 primary and b=2 as the drift check.
- Holm over pairs only.
- Positive controls: the round-77 4-fold plant and a 2-fold plant (must reach z >= 3). Negative control: within-cell halves.
- Prediction:
  - content-bearing sections: herbal A vs stars B and biological B vs herbal A exceed the null at b=1 and b=2;
  - drift: they pass at b=1 and fail at b=2.
- Expected: the 4-fold plant gains about 1.5-2 in z from removing a 27-test Holm burden and pooling 2 line metrics.
