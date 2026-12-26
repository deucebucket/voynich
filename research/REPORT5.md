# Voynich Round 5: Boustrophedon Reading Orders

The one major historical direction system rounds 3–4 never tested.
Boustrophedon ("as the ox plows") writes line 1 left-to-right, line 2
right-to-left, alternating — standard in early Greek and other ancient
scripts. Round 3 reversed ALL lines (REV-WORD) and all glyphs
(GLYPH-REV, MIRROR-FULL). Boustrophedon reverses every OTHER line,
which is a different stream. Script: `scripts5/40_boustro.py`, full
numbers: `results5/boustro_streams.json`. Blocks, metrics, and sanity
checks are round 3's, unchanged; ROW reproduces round 3 exactly on all
five corpora, and every stream asserts each source token emitted
exactly once (H1 identical across streams, as required).

**Streams.** Per corpus (Voynich, Dante, Bede, generated fake,
shuffled Voynich): BOUSTRO-WORD-A (odd lines normal, even lines
word-reversed), BOUSTRO-WORD-B (other phase), BOUSTRO-FULL-A/B (same,
plus glyph order reversed inside words on the reversed lines — the
physical form, where the hand turns at each line end). Alternation
restarts at each block (page for Voynich/fake/shuffle, stanza for
Dante, artificial 10-sentence run for Bede, as in round 3).

**Verdict logic, stated before the numbers.** If boustrophedon were
Voynich's true order, a boustro stream should move Voynich toward
real-language ROW values: neighbor diversity down from 0.972 toward
0.81–0.90, repeated bigrams up, and (for FULL) glyph H2 *down*,
because un-flipping backwards glyph runs restores their forward
predictability. The same transforms applied to Dante and Bede, whose
ROW is already their true order, should damage or barely move them.
Same degradation everywhere = fail. Weighting caveat from round 3's
theorem: word-level metrics are partly direction-blind (diversity
averages left and right, so reversal mostly cancels), so the WORD
streams are a weak test; glyph H2 is direction-sensitive (round 3:
reversing real forward text raises it, the fake's stays flat), so the
FULL streams carry the verdict.

## Results (Δ vs ROW in parentheses)

| Corpus | Stream | H2 | Diversity | Rep-bigram | One-edit % |
|---|---|---|---|---|---|
| Voynich | ROW | 2.622 | 0.972 | 0.223 | 4.57 |
| | WORD-A | 2.659 (+0.037) | 1.000 (+0.028) | 0.214 (−0.009) | 4.67 |
| | WORD-B | 2.661 (+0.039) | 1.000 (+0.028) | 0.215 (−0.008) | 4.68 |
| | FULL-A | 3.160 (+0.538) | 0.993 (+0.021) | 0.162 (−0.062) | 4.32 |
| | FULL-B | 3.160 (+0.538) | 0.982 (+0.009) | 0.162 (−0.061) | 4.31 |
| Dante | ROW | 3.392 | 0.807 | 0.405 | 2.41 |
| | WORD-A | 3.406 (+0.014) | 0.875 (+0.068) | 0.377 (−0.028) | 2.62 |
| | WORD-B | 3.416 (+0.024) | 0.875 (+0.068) | 0.376 (−0.029) | 2.63 |
| | FULL-A | 3.581 (+0.189) | 0.833 (+0.026) | 0.351 (−0.054) | 2.60 |
| | FULL-B | 3.575 (+0.184) | 0.833 (+0.026) | 0.351 (−0.054) | 2.62 |
| Bede | ROW | 3.485 | 0.900 | 0.202 | 0.20 |
| | WORD-A | 3.495 (+0.010) | 0.932 (+0.032) | 0.169 (−0.032) | 0.19 |
| | WORD-B | 3.496 (+0.010) | 0.932 (+0.032) | 0.170 (−0.032) | 0.20 |
| | FULL-A | 3.631 (+0.146) | 0.917 (+0.017) | 0.149 (−0.052) | 0.19 |
| | FULL-B | 3.631 (+0.146) | 0.917 (+0.017) | 0.150 (−0.052) | 0.19 |
| Fake | ROW | 3.890 | 1.000 | 0.055 | 6.61 |
| | WORD-A/B | 3.890 (−0.000) | 1.000 (0.000) | 0.055 (±0.001) | 6.69 |
| | FULL-A | 3.895 (+0.005) | 1.000 (0.000) | 0.044 (−0.012) | 6.37 |
| | FULL-B | 3.896 (+0.006) | 1.000 (0.000) | 0.043 (−0.013) | 6.33 |
| Shuffled | ROW | 2.687 | 1.000 | 0.180 | 3.36 |
| | WORD-A/B | 2.689 (+0.001) | 1.000 (0.000) | 0.179 (−0.002) | 3.37 |
| | FULL-A | 3.235 (+0.547) | 1.000 (0.000) | 0.109 (−0.072) | 2.98 |
| | FULL-B | 3.235 (+0.547) | 1.000 (0.000) | 0.109 (−0.071) | 2.99 |

## Verdicts

1. **BOUSTRO-WORD (both phases): FAIL.** Voynich degrades exactly as
   the controls degrade. Diversity rises to the 1.000 ceiling
   (predicted: fall toward 0.81–0.90); repeated bigrams fall; H2
   rises. Dante and Bede move the same directions (diversity +0.068 /
   +0.032, rep-bigram −0.028 / −0.032). Neither phase shows any
   advantage over the other (all A/B differences ≤ 0.002 on the word
   metrics). As expected from round 3, this is the weak test — but it
   points the wrong way, not the right way.
2. **BOUSTRO-FULL (both phases): FAIL, and this one is decisive.**
   If alternate lines had been written right-to-left, un-flipping
   their glyphs would have *lowered* Voynich's H2. It rose +0.538,
   the largest rise of any real text in the table — larger than
   Dante's +0.189 and Bede's +0.146 — and indistinguishable from
   Voynich's own shuffled control (+0.547; the shuffle preserves
   word-internal glyph order, so glyph reversal damages it
   identically). The fake's H2 stays flat (+0.005) because it has no
   directional glyph structure to damage. Conclusion: Voynich's
   glyphs run forward on the even lines just as on the odd ones.
   There is no backwards half to un-flip.
3. **One-edit adjacency is non-evidence here**, as in round 3: it
   drifts small amounts in inconsistent directions across corpora
   (Voynich WORD +0.10, FULL −0.25; fake FULL −0.24 to −0.28) and
   separates nothing.

**What this test cannot see.** FULL reverses glyph *order* on
alternate lines; a scribe who flipped glyph *shapes* while keeping
conventional letter order would be invisible to any
transliteration-based statistic (same caveat as round 3's mirror
streams). Alternation is restarted per block; a manuscript-wide
alternation that ignored page breaks is conceivable in principle,
but pages are the physical writing unit and no per-block phase or
variant shows even a flicker in the right direction.

**Bottom line.** The manuscript does not read boustrophedon either.
With columns (round 3), full reversal (round 3), mirroring (round 3),
frames (round 4), and now alternating direction all tested and
failed, every historical reading-order system on the table has been
run against the controls, and Voynich degrades under each one the
same way real forward-written text does. Its glyphs run forward,
line after line, page after page. Round 2's neighbor anomaly
survives this test too: it is not a direction artifact.
