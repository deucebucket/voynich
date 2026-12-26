> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 140: Bench Gallows Compositionality (`cGh` vs `Gch` vs `G`/`ch`), Split Gallows ("Bridge") Circumfix Inventory, and `-in/-iin` PPMI Minimal-Pair Context Test (`#92`)

- **Issue**: `source issue #92` (the project owner's bench gallows "bridge", composition order `cth` vs `tch`, split gallows circumfixes `@132/@133/@155/@196`, tokenizer bug missing `cph`/`cfh`, and `dain/daiin` minim minimal-pair substitution test)
- **Date**: 2026-11-24
- **Scope**: Purely distributional, orthographic, and structural measurements. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive and negative controls (`scripts140/1401_controls_pilot.py`) — Latin concatenative ligature control (`qu, st, nt, pr, tr, ch`), independent-letter negative control, and Latin inflectional minimal-pair PPMI control (`vita/vitae`, `regis/regi/regem`, etc.) — are executed and verified (`all_controls_pass == True`) BEFORE evaluating real Voynich bench gallows, split gallows, and `-in/-iin` minimal pairs (`scripts140/1402_run_voynich.py`).

---

## 1. Tokenizer Fix (`cph` & `cfh` Preserved!)
- Unlike the legacy Round-1 tokenizer (`scripts/01_build_corpus.py`), Round 140's glyph tokenizer explicitly parses **all four bench gallows as single atomic units (`cth, ckh, cph, cfh`)** alongside `ch`, `sh`, `qo`, and all ordinary single glyphs (`t, k, p, f, d, l, r, s, o, y, e, a, i, n, m, ...`), AND also tests the sensitivity of Voynich `h1`/`h2`/word-length when `cph`/`cfh` are properly fused vs split into 3 characters.

---

## 2. Four Preregistered Arms

### Arm 1 — Bench Gallows Compositionality (`cGh` vs `ch` & `G`) & Composition Order (`cGh` vs `Gch`) (`#92` Tests 1 & 2)
- For all `4` bench gallows (`cth, ckh, cph, cfh`) AND all `4` pre-bench sequences (`tch, kch, pch, fch`), compute held-out **left-context distribution `L(u)`** (including `<BOS>` word-start!) and **right-context distribution `R(u)`** (including `<EOS>` word-end!) over the full glyph unit alphabet, evaluated via Jensen-Shannon Divergence (`JSD`, in bits):
  1. **Left-context inheritance**: Compare `JSD(L(u), L(ch))` vs `JSD(L(u), L(G))` vs `median JSD(L(u), L(other 10 glyphs))`.
  2. **Right-context inheritance**: Compare `JSD(R(u), R(ch))` vs `JSD(R(u), R(G))` vs `median JSD(R(u), R(other 10 glyphs))`.
  3. **Optimal held-out additive convex blend (`odd -> even` pages)**: Fit `alpha * P(ch) + (1 - alpha) * P(G)` on odd pages and measure held-out `JSD` on even pages vs best unrelated single glyph!
  4. **Consistent operator shift (`cGh` vs `Gch` across all `4` gallows `t, k, p, f`)**: Measure whether moving `G` from **before `ch` (`Gch`)** to **inside `ch` (`cGh`)** produces a **consistent directional shift** across all 4 gallows in:
     - `P(right == y)` (vs `P(right == e)`),
     - `P(word-initial)`, `P(paragraph-first-line)`, and `Currier A share`.
- **Discrimination**:
  - **Concatenative ligature `A + B`** (`PC-LATIN-LIG` / `Gch`): `L(AB)` closer to `L(A)` AND `R(AB)` closer to `R(B)`.
  - **Bench-headed / infixed operator `c[G]h`**: `L(cGh)` inherits `ch` or `G`, while `R(cGh)` shifts systematically across all 4 gallows (`t, k, p, f`) relative to both `G` and `ch` (e.g. towards `y` / `ey` or `ch`).
  - **Independent glyph**: Neither `ch` nor `G` beats unrelated glyphs on held-out `L`/`R` JSD.

### Arm 2 — Tokenizer Sensitivity Check (`cph`/`cfh` Fused vs Split)
- Measure exact glyph-level `h1`, `h2`, `h1 - h2`, and mean word length in units across `voynich_running` with `{cth, ckh}` only (legacy) vs `{cth, ckh, cph, cfh}` properly fused!

### Arm 3 — Complete Corpus Inventory of Split Gallows ("Bridges" `@132/@133/@155/@196`) (`#92` Comments 3–6)
- Extract every split-gallows occurrence directly from raw `ZL3b-n.txt` (bypassing any tokenizer drop).
- Quantitatively test:
  1. **Paragraph-start & word-1 enrichment** vs baseline word distribution (exact binomial `p`).
  2. **Post-bridge `-y` family ending rate** (`y`, `ey`, `ody`) vs (a) all running words and (b) paragraph-initial words (exact binomial `p`).
  3. **Enclosed-span word attestation**: what fraction of tokens enclosed under the bridge are ordinary attested Voynich running words (`freq >= 5`) vs nonce strings?

### Arm 4 — `-in / -iin` Minim Minimal-Pair PPMI Substitution Test (`dain/daiin` & `10` Pairs) (`#92` Comment 2)
- Build a PPMI-weighted `(left_word, right_word)` context vector for every word with `freq >= 15` in `voynich_running` (eliminating the raw-count frequent-neighbour distortion noted in `#92`).
- Compute PPMI cosine similarity for `dain ↔ daiin` AND for ALL `10` frequent `-in / -iin` minimal pairs (`ain/aiin, dain/daiin, qokain/qokaiin, okain/okaiin, otain/otaiin, chain/chaiin, shain/shaiin, kain/kaiin, sain/saiin, rain/raiin`), tested against **`N = 3,000` frequency-matched unrelated Voynich word pairs**!
- Also run the exact same PPMI cosine pipeline on **`latin_bede`** inflectional minimal pairs (`vita/vitae`, `regis/regi/regem`, `anno/annis`, `die/dies`, `loco/locis`, `terra/terrae/terram`, `tempore/temporibus`, `gentis/gentem`) as a certified positive control!

---

## 3. Blind Controls & Gates (Piloted Before Voynich)

| Control | Setup | Gate |
|---|---|---|
| **`PC-LATIN-LIG`** | `6` frequent Latin concatenative digraphs (`st, nt, qu, pr, tr, ch`) in `latin_bede`: test whether `L(AB)` beats unrelated letters for `L(A)` AND `R(AB)` beats unrelated letters for `R(B)` | `>= 5 / 6` digraphs recover `L(A)` closer than median unrelated AND `R(B)` closer than median unrelated (`p < 0.01`) |
| **`NC-IND-LETTER`** | `6` unrelated single letters paired artificially (`X` tested against random `(A, B)`) in `latin_bede` | `0 / 6` pass both `L(A)` & `R(B)` closer than median by `>= 0.15` bits |
| **`PC-LATIN-MINPAIR`** | `10` true Latin inflectional minimal pairs in `latin_bede` vs `3,000` frequency-matched random Latin pairs (PPMI `(left, right)` cosine) | Mean PPMI cosine beats frequency-matched null at `p < 0.005` (`z >= 3.0`) |
| **`NC-RAND-MINPAIR`** | `50` random sets of `10` frequency-matched unrelated pairs in `latin_bede` | FPR at `alpha = 0.05` `<= 0.10` |
