# PREREG 169: the h2 gap — memorised word list or within-word rule?

Issue #632. Lead T1-1 in `docs/leads/LEADS_2026-11-28.md`. Sources: `scripts_z/REPORT_PROPOSAL_Z_WAVE6A.md`
(Stage 2), `docs/wave6/WAVE6_SYNTHESIS_AND_STATUS.md`, `scripts44/REPORT44_LM_TRANSFER.md`.
Written and committed before any Voynich or standard-control number of this round was computed.

## Question

Proposal Z Stage 2 found that three lexicon-free generators floor at h2 2.77-2.84 against the Voynich FIT
value 2.602, and that shuffling FIT word order moves h2 to 2.669 while shuffling glyphs inside words moves
it to 3.772. It concluded that the predictability is "the specific memorised glyph sequences of its word
types", and stated that a null granted a word bank was not tested. This round asks whether the gap is
carried by a memorised word list or by a within-word rule. It runs the same decomposition on every
standard control as well as on Voynich.

## Fixed definitions

- **h2**: `common76.h2` on `common76.text_from_tokens`. This is the lib10 H2 definition: plug-in
  H(X2|X1) over the concatenated unit stream with no separator. It is the statistic Proposal Z used.
- **Halves**: the lib107 FIT/EVAL bifolium split (`lib107.half_pages`), the same split Proposal Z used.
  Generators are fitted on FIT and laid on the EVAL layout. The **target** is h2(EVAL).
- **Corpora**: Voynich `10b` running text (35,070 tokens). The controls are laid in text order on the full
  Voynich running layout and then split by the same FIT/EVAL pages, so that a control's FIT and EVAL are
  disjoint text. (Inference: `lib107.control` lays the first N words of Bede on each half, so its FIT and
  EVAL would be the same words. That cannot be used for a held-out test.) The controls are `latin_bede`,
  `italian_dante`, `encrypted_bede` (lib10 substitution, seed 1), `timm` (K51), and `shuffled` (lib10
  within-page shuffle of Voynich, seed 107300). Bede, Dante and encrypted Bede have 34,873 words, so the
  last 197 Voynich layout slots are empty for them.
- **Subsets**: `all`, hands `H1`, `H2`, `H3` (with calls), `H4` and `H5` (descriptive only), and Currier
  `A` and `B`. The controls are subset by the hand or Currier label of the Voynich slot they occupy.
- **WordKN(order m)**: the round-44 interpolated Kneser-Ney estimator (`lm44.KN`, `probs()` unchanged),
  with n-gram order N = m + 1. Counting is restricted to within-word events: each word is padded with N-1
  boundary symbols, and only events that predict a real unit or the end of the word are counted. Units use
  `lm44.rank_map`, which keeps the top 62 units and maps the rest to OTHER. Markov order m means the
  context length in units.
- **Generators**: all of them produce i.i.d. words laid on the EVAL slots.
  - `Gtok(m)`: WordKN(m) trained on FIT tokens, for m = 0..4.
  - `Gtyp(m)`: the same model trained on FIT types, each type once.
  - `Glist`: FIT tokens resampled, i.e. the memorised list with its frequencies.
  - `v2`: the Proposal Z NC-STRUCT-NULL v2 (`scripts_z/z2b_null.py`) with its frozen knobs (persist 0.6,
    leaf_s 0, l1_q 0.6). This is the generator behind the 2.78 floor. It is not an i.i.d.-word generator.
  - Ladders: base `v2` (Voynich-unit corpora only) and base `Gtyp(3)` (all corpora). For each N in
    {50, 200, 1000}, every token is replaced with probability share_N (the FIT token share of the top-N
    FIT types) by a draw from those top-N types in proportion to frequency. N = 0 is the base and
    N = all is `Glist`.
- **target_iid**: the mean h2 of EVAL under a within-page word shuffle (30 seeds). Instrument repair
  R169-1: an i.i.d.-word generator cannot carry word order, so it is scored against target_iid, not the
  target. The word-order part of the gap, target_iid - target, is measured separately.
- **OOV share**: the share of a text's tokens whose word is not a FIT type. The real value is OOV(EVAL).
- **Exact decomposition**: h2 = H(B|X1) + p_w h_within + p_j h_join - H(B|X1,X2), where B marks a pair
  that spans a word join. Every term is reported.

## Arms

**C (lead part c, every corpus):** the target, the within-page word shuffle and the glyph shuffle inside
words (`lib10.shuffle_tokens`), each with 30 seeds (mean, sd, z, ratio), on EVAL and on FIT. The FIT row
is the reproduction of Z's 2.669 and 3.772. Z does not say which word shuffle it used, so the global
shuffle is also reported on FIT. The share of structure inside words is
f_in = (h2_glyph - h2_word) / (h2_glyph - target).

**A (h2 generators, every corpus and subset):** `Gtok(m)` and `Gtyp(m)` for m = 0..4, `Glist`, both
ladders, and `v2` on Voynich-unit corpora. Each arm has 30 seeds and reports h2, OOV share and the
decomposition terms. The lead's literal test is also run: `Gtyp(3)` restricted to words not in FIT
("novel-only"), scored against the target.

**B (held-out generalisation; the list/rule split):** for each m = 1..4 there is a WordKN(m) and a
WordKN(0), both trained on FIT types (primary) or on FIT tokens (secondary). Each is scored in bits per
event (units plus end of word) on the EVAL types that are absent from FIT, each type counted once. The
gain is gain_m = CE(order 0) - CE(order m). This tests whether the within-word structure learned from FIT
predicts words never seen.

The gain is calibrated by self-simulation, a parametric bootstrap under the rule hypothesis. `Gtok(m)`
fitted on FIT generates a synthetic FIT' and EVAL' of the real sizes, and the gain is recomputed on them
the same way. This uses 30 seeds per corpus and subset. The statistic is F_m = gain_real / mean(gain_sim),
together with its z on the simulation sd. A text generated by a within-word rule has F near 1. A text
whose unseen words do not follow the rule learned from its frequent words has F near 0.

## Prediction stated in advance (P1)

h2 is a bigram statistic. A first-order chain fitted by maximum likelihood reproduces the expected
within-word bigram counts of its training tokens, and i.i.d. words reproduce the join pairs of a
word-shuffled text. `Gtok(1)` is therefore predicted to reach target_iid on every corpus, including
PC-LIST. Arm A can then test Z's floor claim, but it cannot separate a list from a rule. Arm B is the
discriminating arm.

## Positive and negative controls (each 30 seeds; corpus seed = replicate)

- **PC-RULE**: an order-2 within-word Markov source (WordKN(2) on all Voynich running tokens), i.i.d.
  words on the Voynich layout, open vocabulary. It must be called RULE in arm B.
- **PC-LIST**: every Voynich type relabelled as a random string of the same length, with units i.i.d. from
  the Voynich unit distribution over types (order 0 inside words). Word order, frequencies and layout are
  Voynich's. It must be called LIST in arm B.
- **PC-ORDER**: PC-RULE plus a planted join dependency. Inside a line, with p 0.5, a word is redrawn so
  that its first unit equals the previous word's last unit. The word shuffle must raise h2 at z > 3.
  PC-RULE alone must give |z| < 3, as a negative control on the word-order measure.
- **Negative**: within-page shuffled Voynich must get the same arm-B call as Voynich, with |F diff| <= 0.05.
- **Not saturated**: h2(Gtok(0)) - target_iid > 0.10 on Voynich and on PC-RULE.
- Per PC replicate, arm B uses 30 self-simulation seeds and arm A uses 5 generator seeds.

Pilot disclosure: before this file was written, one replicate each of PC-RULE and PC-LIST was run to check
timing and the sign of F. Nothing else was run. PC-RULE: F_3 0.92 and F_1 0.87 (1 sim). PC-LIST: F_3
-0.35 and F_1 0.06. `Gtok(1)` came within 0.005 of target_iid on both, as P1 predicts. No Voynich or
control value was computed.

## Pass/fail (fixed now)

Gates:
- G-PC-RULE: F_3 (type-trained) >= 0.8 in >= 27/30 replicates.
- G-PC-LIST: F_3 <= 0.2 in >= 27/30.
- G-ORDER: PC-ORDER z > 3 in >= 27/30, and PC-RULE |z| < 3 in >= 27/30.
- G-NEG: shuffled Voynich gets the same call as Voynich.
- G-SAT: the saturation check above.

If G-PC-RULE or G-PC-LIST fails, arm B's verdict is INSTRUMENT_BLIND.

**B call (primary, per corpus and per call subset), on F_3 type-trained:**
- RULE if F_3 >= 0.8.
- LIST if F_3 <= 0.2.
- MIXED otherwise. Rule fraction = clip(F_3, 0, 1), list fraction = 1 - rule fraction.
- F_1, F_2, F_4 and the token-trained F values are reported. They do not change the call.

**A1 (Z floor claim):** FLOOR_NOT_LEXICAL if some m in {1, 2, 3} has `Gtok(m)` within 0.02 of target_iid
in 30/30 seeds, with mean OOV share >= OOV(EVAL) - 0.02. Otherwise FLOOR_STANDS. Per P1, this does not
discriminate list from rule.

**A2 (partition of the 0.18 bits, Voynich all):**
- word-order part = target_iid - target, with its own-shuffle z.
- inside-word part = h2(v2) - target_iid.
- Of the inside-word part, the order-3 chain part is h2(v2) - h2(Gtok(3)), and the whole-word residual is
  h2(Gtok(3)) - target_iid.

**A3 (h2 three-part split, every corpus):**
- type-rule part = h2(Gtok(0)) - h2(Gtyp(3)).
- frequency part = h2(Gtyp(3)) - h2(Gtok(3)).
- whole-word part = h2(Gtok(3)) - target_iid.

These are descriptive and are compared with the controls.

**Lead literal (secondary):**
- literal "rule" if the novel-only `Gtyp(3)` is within 0.02 of the target in 30/30.
- literal "list" if it is within 0.05 of h2(v2) while the v2 ladder at N = all is within 0.02 of
  target_iid.
- otherwise literal "mixed".

R169-1 explains why this test is not primary: an i.i.d.-word generator cannot reach the target, and
excluding FIT words also removes the frequent words.

**C separation:** f_in "separates Voynich" if Voynich differs from each of Bede, Dante and encrypted Bede
by more than 0.05 and by more than 3 pooled seed sd. Otherwise "does not separate".

**Final verdict:** the arm-B call on Voynich `all`, provided the gates pass, stated with A1, the A2
partition and the per-hand calls. The answer is stated as a number against the controls only. A RULE call
would not show that the text is generated, and a LIST call would not show a natural lexicon. A table or
grille also yields a fixed list.
