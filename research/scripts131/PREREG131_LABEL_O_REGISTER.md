> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 131: Label `o`-Register — Layout Spelling Rule vs Lexical Word Class (`#332`)

- **Issue**: `source issue #332` (Review 2, Proposal 9)
- **Date**: 2026-11-24
- **Scope**: Purely distributional and statistical measurement. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive (`PC-QO2O`, `PC-CH2O`) and negative (`NC-SHUF-PAGES`, `NC-PARA-SPLIT`) controls (`scripts131/1311_controls_pilot.py`) are executed and audited BEFORE computing real Voynich within-page label↔paragraph variant-pair rates (`scripts131/1312_run_voynich.py`).

---

## 1. Motivation (from `#332`)

Voynich labels exhibit a strong `o`-initial excess (`~0.48–0.53` vs `~0.20` in paragraphs; C9). Two competing structural explanations exist:
1. **Layout spelling rule**: Labels are drawn from the page's own paragraph vocabulary, with `qo-` (or `ch-`) respelled as `o-` in label position (connecting C9 to line-start alternation C3).
2. **Distinct lexical word class**: Label `o`-words form their own vocabulary class rather than respelled copies of the page's paragraph words.

## 2. Dataset & Variant-Pair Metrics

- **Pages**: All `40` pages in `data/eva_words.jsonl` containing BOTH label loci (`locus_type[1] == 'L'`) and paragraph loci (`locus_type[1] == 'P'`) (`807` label tokens, `385` `o`-initial; pharmaceutical `15`, biological `11`, herbal `5`, cosmological `4`, astronomical `3`, text_only `2`).
- **Eligible label `o`-words**: Unique `o`-initial label types per page (`w = "o" + X` with `len(X) >= 2`, primary; all tokens also reported as secondary).
- **Primary metrics (within-page variant pairs)**:
  1. **`P_qo`**: Share of page `p`'s `o-X` label types whose partner `"qo" + X` occurs in page `p`'s paragraph text.
  2. **`P_qo_or_ch`**: Share of page `p`'s `o-X` label types whose partner `"qo" + X` OR `"ch" + X` occurs in page `p`'s paragraph text.
  3. **`P_qo_excl_verbatim`** (sharp respelling check): Share of page `p`'s `o-X` label types that do **NOT** occur verbatim (`o-X`) in page `p`'s paragraphs, yet whose partner `"qo" + X` (or `"ch" + X`) **does** occur in page `p`'s paragraphs.
  4. **`P_rev_qo`**: Reverse direction — share of page `p`'s `qo-X` paragraph types whose partner `"o" + X` occurs in page `p`'s labels.
- **Two Null Models (`N = 2,000` draws)**:
  1. **`NULL_CROSS_PAGE`**: Permute label sets across pages within the same `(section, currier)` stratum (preserving section/Currier dialect vocabulary while breaking same-page coupling).
  2. **`NULL_FREQ_LEN`**: For each `o-X` label type on page `p`, draw a length- and frequency-matched `o-Y` word from other pages' labels in the same `(section, currier)` stratum and test whether `"qo" + Y` / `"ch" + Y` appears in page `p`'s paragraphs.

## 3. Controls & Gates (Piloted Before Voynich)

| Control | Setup | Gate |
|---|---|---|
| **`PC-QO2O`** | `30` seeds: start from within-stratum shuffled labels, replace `50%` of each page's `o`-label slots with `"o" + X` derived from a random `"qo" + X` paragraph word on that page | Mean `P_qo >= 0.25` (vs `~0.03–0.06` null) AND power `>= 0.95` at `p_holm < 0.05` |
| **`PC-CH2O`** | `30` seeds: same `50%` planted `ch-X -> o-X` respelling | Mean `P_qo_or_ch >= 0.25` AND power `>= 0.95` at `p_holm < 0.05` |
| **`NC-SHUF-PAGES`** | `200` seeds: labels permuted across pages within `(section, currier)` | False-positive rate at `alpha = 0.05` `<= 0.10` across primary metrics |
| **`NC-PARA-SPLIT`** | `200` seeds: within each of the 40 pages, split paragraph words into pseudo-label `o-X` sample (size-matched to the page's label `o`-count) vs remaining paragraphs | Quantifies ordinary same-page paragraph stem co-occurrence (`o-X` + `qo-X` on the same page without any label-specific spelling rule!) |

## 4. Preregistered Decision Rule

| Verdict | Criteria (Holm-corrected across `P_qo`, `P_qo_or_ch`, `P_rev_qo`) |
|---|---|
| **`LAYOUT_SPELLING_RULE`** | `P_qo` or `P_qo_or_ch` significantly exceeds BOTH `NULL_CROSS_PAGE` and `NULL_FREQ_LEN` (`p_holm < 0.05`, effect `>= +0.10` above null) AND exceeds `NC-PARA-SPLIT` (including on `P_qo_excl_verbatim`). |
| **`SAME_PAGE_STEM_SHARING_ONLY`** | `P_qo` / `P_qo_or_ch` exceeds cross-page nulls (`p_holm < 0.05`), but sits at or below `NC-PARA-SPLIT` (no excess beyond normal within-page paragraph stem clustering) and vanishes on `P_qo_excl_verbatim`. |
| **`DISTINCT_WORD_CLASS (NULL)`** | Neither `P_qo` nor `P_qo_or_ch` nor `P_rev_qo` significantly exceeds the matched nulls (`p_holm >= 0.05`). |
