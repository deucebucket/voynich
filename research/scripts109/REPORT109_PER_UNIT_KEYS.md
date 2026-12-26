> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 109: per-unit keys (relabelling search) and three keys (H3K)

Preregistered in `scripts109/PREREG109_PER_UNIT_KEYS.md` before any Voynich number of this round was computed.
Code: `scripts109/` (`lib109.py`, `gen109.py`, `1091_pairs.py`, `1092_mix.py`, `1093_verdict.py`).
Results: `results109/` (`design.json`, `pairs_*.jsonl` across 31 corpora, `mix_*.jsonl` across 10 corpora, `verdict.json`, `tables.md`, `run1091_log.txt`, `run1092_log.txt`). CPU-only (`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`).

No decipherment is claimed and no meanings are assigned. Any glyph-to-glyph correspondence recovered here is a structural comparison of distributional transition roles, not a reading.

## 1. The owner's questions (verbatim)

- **The project owner:** [project hypothesis, see Research Questions in the ledger]
- **The project owner, follow-up (named hypothesis H3K):** [project hypothesis, see Research Questions in the ledger]

## 2. Preregistered verdicts and certification gates

Both instruments **failed one positive-control gate** and are **NOT CERTIFIED** by the preregistered rules (`core_certified: false`, `h3k_certified: false` in `results109/verdict.json`). Per `scripts109/PREREG109_PER_UNIT_KEYS.md` Sections 5.8 and 6, all Voynich results below are **descriptive only**; no level is formally called for Voynich.

| instrument | gate | status | outcome summary |
|---|---|---|---|
| Core pairwise relabelling (`1091_pairs.py`) | `G_POS` | **FAIL** (`false`) | 19 / 20 positive controls pass (`KEYED` + recovery >= 0.80). **`pos_lav_bifolium_italian` fails** (`call = GAIN WITHOUT CONSISTENCY`, `trans_mean = 0.5718 < 0.60`; `recovery = 0.8360`, `false_rate = 0.4561`) |
| Core pairwise relabelling (`1091_pairs.py`) | `G_NEG` | **PASS** (`true`) | 0 / 9 negative controls called `KEYED` at any of the 5 levels (42 `NO GAIN`, 3 `timm` cells `GAIN WITHOUT CONSISTENCY`) |
| **Core overall certification** | `core_certified` | **NOT CERTIFIED** (`false`) | Voynich numbers are descriptive only (`NO GAIN` numerically at all 5 levels; `effect` -0.0007 to 0.0044, `p_holm` 0.068–0.655, `transitivity` 0.26–0.32) |
| H3K page mixture (`1092_mix.py`) | `G_H3K_POS` | **FAIL** (`false`) | 5 / 6 positive controls return exact true `K` (`K1`, `K2`, `K3_k4_latin`, `K4`, `K3_k8_latin`). **`K3_k4_italian` fails** (`K_hat = 4` vs true `3`; `Delta_4 = 0.0249 > Q95 = 0.0003`, though `boot_K = {3: 27, 4: 3}`, `ARI = 1.00`) |
| H3K page mixture (`1092_mix.py`) | `G_H3K_NEG` | **PASS** (`true`) | Both topic controls return `K_hat = 1` (`topic2_latin`, `topicdis_latin`, `boot_K = {1: 30}`). Ungated `timm` gives `K_hat = 6` (`boot_K = {6: 30}`) |
| **H3K overall certification** | `h3k_certified` | **NOT CERTIFIED** (`false`) | Voynich numbers are descriptive only (`K_hat = 1`, `boot_K = {1: 30}`, `90% CI = [1, 1]`, `K3_supported = false`, `Delta_2 = -0.0025 < Q95 = -0.0007`) |

## 3. Core test: Voynich and shuffled Voynich (descriptive only)

Because `core_certified` is `false`, these Voynich numbers are reported descriptively without making formal level calls (`results109/tables.md`, `results109/verdict.json`). Units, pairs, and triples are fixed by `results109/design.json`:
- `currier`: 2 units (`A`, `B`), 1 pair, 0 triples.
- `hand`: 5 units (`1`–`5`), 10 pairs, 10 triples.
- `section`: 6 units (`biological`, `cosmological`, `herbal`, `pharmaceutical`, `stars`, `text_only`), 15 pairs, 20 triples.
- `bifolium`: 42 units (>= 300 tokens), 30 pairs, 20 triples.
- `pagegroup`: 41 units (>= 600 tokens), 30 pairs, 20 triples.

### 3.1 Level statistics (verbatim from `results109/tables.md`)

| corpus | level | T | null mean (sd) | effect | z | p Holm | triples moved / n | transitivity | recovery | call |
|---|---|---|---|---|---|---|---|---|---|---|
| shuffled_voynich | currier | -0.0009 | -0.0002 (0.0002) | -0.0007 | -0.3 | 0.747 | 0 / 0 | - | - | NO GAIN |
| shuffled_voynich | hand | -0.0019 | -0.0025 (0.0019) | 0.0006 | 0.3 | 0.747 | 10 / 10 | 0.26 | - | NO GAIN |
| shuffled_voynich | section | -0.0007 | -0.0022 (0.0006) | 0.0015 | 0.8 | 0.659 | 20 / 20 | 0.32 | - | NO GAIN |
| shuffled_voynich | bifolium | -0.0038 | -0.0064 (0.0026) | 0.0026 | 1.0 | 0.647 | 20 / 20 | 0.32 | - | NO GAIN |
| shuffled_voynich | pagegroup | -0.0004 | -0.0037 (0.0014) | 0.0033 | 1.6 | 0.248 | 18 / 20 | 0.30 | - | NO GAIN |
| voynich | currier | 0.0006 | -0.0003 (0.0005) | 0.0009 | 0.4 | 0.655 | 0 / 0 | - | - | NO GAIN |
| voynich | hand | -0.0018 | -0.0026 (0.0017) | 0.0007 | 0.4 | 0.655 | 10 / 10 | 0.26 | - | NO GAIN |
| voynich | section | -0.0001 | -0.0021 (0.0005) | 0.0020 | 1.0 | 0.480 | 20 / 20 | 0.32 | - | NO GAIN |
| voynich | bifolium | -0.0035 | -0.0066 (0.0016) | 0.0031 | 1.6 | 0.237 | 20 / 20 | 0.32 | - | NO GAIN |
| voynich | pagegroup | 0.0001 | -0.0043 (0.0016) | 0.0044 | 2.2 | 0.068 | 18 / 20 | 0.30 | - | NO GAIN |

### 3.2 Restricted searches (1 / 2 / 4 transpositions, verbatim from `results109/tables.md`)

| corpus | level | k=1 | k=2 | k=4 |
|---|---|---|---|---|
| shuffled_voynich | currier | -0.0002 (-0.1) | -0.0002 (-0.1) | -0.0003 (-0.2) |
| shuffled_voynich | hand | 0.0001 (0.0) | 0.0002 (0.1) | 0.0003 (0.2) |
| shuffled_voynich | section | 0.0014 (0.7) | 0.0015 (0.7) | 0.0012 (0.6) |
| voynich | currier | 0.0009 (0.4) | 0.0008 (0.4) | 0.0008 (0.4) |
| voynich | hand | 0.0003 (0.2) | -0.0000 (-0.0) | 0.0002 (0.1) |
| voynich | section | 0.0018 (0.9) | 0.0019 (1.0) | 0.0018 (0.9) |

### 3.3 Descriptive summary of Voynich full-data moves and consistency

- Across all 5 levels, Voynich cross-validated gain `T` is near zero or slightly negative (`-0.0035` to `0.0006`), `effect = T - null_mean` ranges from `0.0007` to `0.0044` (well below the preregistered `0.02` minimum effect), and all `p_holm` values are `>= 0.068`.
- Restricted searches (`k = 1, 2, 4` transpositions) at `currier`, `hand`, and `section` also show near-zero effects (`-0.0000` to `0.0019`, `z` from `-0.0` to `1.0`), giving no indication of a small partial key swap at those levels.
- Full-data hill-climbing still swaps a small number of rare or near-equivalent glyph labels (`mean_moved`: `9.0` at `currier`, `5.60` at `hand`, `5.27` at `section`, `3.17` at `bifolium`, `2.90` at `pagegroup`), dominated by low-frequency bench/gallows/rare labels such as `tch<->pch`, `cfh<->fch`, `ckh<->cth`, `cph<->dch`, `q<->sch`, `q<->cph` (e.g., at `currier`: `tch->pch`, `pch->tch`, `cph->cfh`, `fch->cph`, `cfh->fch`, `sch->q`, `q->sch`, `b->x`, `x->b`). Mean triple transitivity is low (`0.26` at `hand`, `0.32` at `section`, `0.32` at `bifolium`, `0.30` at `pagegroup`) and matches `shuffled_voynich` (`0.26`, `0.32`, `0.32`, `0.30`), as expected for an intra-word transition statistic when word order within pages is shuffled.

## 4. Core test: Negative controls (Gate `G_NEG`: PASS)

All 9 negative controls avoid `KEYED` at every level (`G_NEG = true`):

| corpus | level | T | null mean (sd) | effect | z | p Holm | triples moved / n | transitivity | recovery | call |
|---|---|---|---|---|---|---|---|---|---|---|
| plain_latin | currier | 0.0000 | 0.0000 (0.0000) | 0.0000 | 0.0 | 1.000 | 0 / 0 | - | - | NO GAIN |
| plain_latin | hand | 0.0000 | -0.0013 (0.0012) | 0.0013 | 0.7 | 1.000 | 0 / 10 | - | - | NO GAIN |
| plain_latin | section | -0.0000 | -0.0003 (0.0003) | 0.0003 | 0.1 | 1.000 | 0 / 20 | - | - | NO GAIN |
| plain_latin | bifolium | -0.0018 | -0.0068 (0.0012) | 0.0050 | 2.5 | 0.032 | 3 / 20 | 0.00 | - | NO GAIN |
| plain_latin | pagegroup | -0.0002 | -0.0015 (0.0004) | 0.0013 | 0.7 | 1.000 | 0 / 20 | - | - | NO GAIN |
| plain_italian | currier | 0.0000 | 0.0000 (0.0000) | 0.0000 | 0.0 | 0.500 | 0 / 0 | - | - | NO GAIN |
| plain_italian | hand | -0.0006 | -0.0057 (0.0043) | 0.0050 | 1.2 | 0.351 | 0 / 10 | - | - | NO GAIN |
| plain_italian | section | 0.0000 | -0.0032 (0.0027) | 0.0032 | 1.2 | 0.351 | 0 / 20 | - | - | NO GAIN |
| plain_italian | bifolium | -0.0078 | -0.0210 (0.0060) | 0.0132 | 2.2 | 0.054 | 1 / 20 | 0.00 | - | NO GAIN |
| plain_italian | pagegroup | -0.0013 | -0.0074 (0.0017) | 0.0061 | 3.0 | 0.006 | 1 / 20 | 0.00 | - | NO GAIN |
| single_latin | currier | 0.0000 | 0.0000 (0.0000) | 0.0000 | 0.0 | 1.000 | 0 / 0 | - | - | NO GAIN |
| single_latin | hand | 0.0000 | -0.0013 (0.0012) | 0.0013 | 0.7 | 1.000 | 0 / 10 | - | - | NO GAIN |
| single_latin | section | -0.0000 | -0.0003 (0.0003) | 0.0003 | 0.1 | 1.000 | 0 / 20 | - | - | NO GAIN |
| single_latin | bifolium | -0.0018 | -0.0068 (0.0012) | 0.0050 | 2.5 | 0.032 | 3 / 20 | 0.00 | - | NO GAIN |
| single_latin | pagegroup | -0.0002 | -0.0015 (0.0004) | 0.0013 | 0.7 | 1.000 | 0 / 20 | - | - | NO GAIN |
| single_italian | currier | 0.0000 | 0.0000 (0.0000) | 0.0000 | 0.0 | 0.500 | 0 / 0 | - | - | NO GAIN |
| single_italian | hand | -0.0006 | -0.0057 (0.0043) | 0.0050 | 1.2 | 0.351 | 0 / 10 | - | - | NO GAIN |
| single_italian | section | 0.0000 | -0.0032 (0.0027) | 0.0032 | 1.2 | 0.351 | 0 / 20 | - | - | NO GAIN |
| single_italian | bifolium | -0.0078 | -0.0210 (0.0060) | 0.0132 | 2.2 | 0.055 | 1 / 20 | 0.00 | - | NO GAIN |
| single_italian | pagegroup | -0.0013 | -0.0074 (0.0017) | 0.0061 | 3.0 | 0.006 | 1 / 20 | 0.00 | - | NO GAIN |
| timm | currier | 0.0295 | 0.0116 (0.0088) | 0.0179 | 2.0 | 0.043 | 0 / 0 | - | - | NO GAIN |
| timm | hand | 0.0554 | 0.0300 (0.0186) | 0.0254 | 1.4 | 0.086 | 10 / 10 | 0.22 | - | NO GAIN |
| timm | section | 0.0780 | 0.0344 (0.0194) | 0.0436 | 2.2 | 0.037 | 20 / 20 | 0.25 | - | GAIN WITHOUT CONSISTENCY |
| timm | bifolium | 0.1445 | 0.0595 (0.0167) | 0.0850 | 5.1 | 0.000 | 20 / 20 | 0.13 | - | GAIN WITHOUT CONSISTENCY |
| timm | pagegroup | 0.1616 | 0.0003 (0.0047) | 0.1613 | 34.4 | 0.000 | 20 / 20 | 0.17 | - | GAIN WITHOUT CONSISTENCY |
| topic2_latin | currier | 0.0000 | 0.0000 (0.0000) | 0.0000 | 0.0 | 0.956 | 0 / 0 | - | - | NO GAIN |
| topic2_latin | hand | -0.0002 | -0.0012 (0.0008) | 0.0009 | 0.5 | 0.956 | 4 / 10 | 0.25 | - | NO GAIN |
| topic2_latin | section | 0.0004 | -0.0004 (0.0004) | 0.0007 | 0.4 | 0.956 | 12 / 20 | 0.32 | - | NO GAIN |
| topic2_latin | bifolium | -0.0018 | -0.0066 (0.0013) | 0.0048 | 2.4 | 0.041 | 12 / 20 | 0.49 | - | NO GAIN |
| topic2_latin | pagegroup | -0.0002 | -0.0018 (0.0005) | 0.0016 | 0.8 | 0.852 | 17 / 20 | 0.60 | - | NO GAIN |
| topic2_italian | currier | 0.0000 | 0.0000 (0.0000) | 0.0000 | 0.0 | 0.918 | 0 / 0 | - | - | NO GAIN |
| topic2_italian | hand | -0.0015 | -0.0030 (0.0029) | 0.0015 | 0.5 | 0.918 | 0 / 10 | - | - | NO GAIN |
| topic2_italian | section | -0.0003 | -0.0009 (0.0006) | 0.0005 | 0.3 | 0.918 | 0 / 20 | - | - | NO GAIN |
| topic2_italian | bifolium | -0.0076 | -0.0203 (0.0058) | 0.0126 | 2.2 | 0.060 | 2 / 20 | 0.00 | - | NO GAIN |
| topic2_italian | pagegroup | -0.0014 | -0.0068 (0.0023) | 0.0054 | 2.3 | 0.050 | 5 / 20 | 0.00 | - | NO GAIN |
| topicdis_latin | currier | 0.0000 | -0.0000 (0.0000) | 0.0000 | 0.0 | 1.000 | 0 / 0 | - | - | NO GAIN |
| topicdis_latin | hand | 0.0000 | -0.0013 (0.0014) | 0.0013 | 0.6 | 1.000 | 0 / 10 | - | - | NO GAIN |
| topicdis_latin | section | 0.0000 | -0.0002 (0.0002) | 0.0002 | 0.1 | 1.000 | 0 / 20 | - | - | NO GAIN |
| topicdis_latin | bifolium | -0.0011 | -0.0066 (0.0022) | 0.0054 | 2.5 | 0.033 | 0 / 20 | - | - | NO GAIN |
| topicdis_latin | pagegroup | -0.0003 | -0.0016 (0.0005) | 0.0012 | 0.6 | 1.000 | 1 / 20 | 0.00 | - | NO GAIN |
| topicdis_italian | currier | 0.0000 | 0.0000 (0.0000) | 0.0000 | 0.0 | 0.905 | 0 / 0 | - | - | NO GAIN |
| topicdis_italian | hand | 0.0000 | -0.0040 (0.0026) | 0.0040 | 1.5 | 0.186 | 0 / 10 | - | - | NO GAIN |
| topicdis_italian | section | -0.0004 | -0.0006 (0.0005) | 0.0002 | 0.1 | 0.905 | 0 / 20 | - | - | NO GAIN |
| topicdis_italian | bifolium | -0.0050 | -0.0166 (0.0053) | 0.0116 | 2.2 | 0.062 | 4 / 20 | 0.00 | - | NO GAIN |
| topicdis_italian | pagegroup | -0.0018 | -0.0063 (0.0012) | 0.0045 | 2.2 | 0.062 | 11 / 20 | 0.00 | - | NO GAIN |

Restricted searches (`k = 1, 2, 4` transpositions; `effect (z)`):

| corpus | level | k=1 | k=2 | k=4 |
|---|---|---|---|---|
| plain_latin | currier | 0.0000 (0.0) | 0.0000 (0.0) | 0.0000 (0.0) |
| plain_latin | hand | 0.0008 (0.4) | 0.0011 (0.5) | 0.0011 (0.6) |
| plain_latin | section | 0.0002 (0.1) | 0.0002 (0.1) | 0.0002 (0.1) |
| plain_italian | currier | 0.0000 (0.0) | 0.0000 (0.0) | 0.0000 (0.0) |
| plain_italian | hand | 0.0015 (0.7) | 0.0026 (1.0) | 0.0036 (1.2) |
| plain_italian | section | 0.0013 (0.7) | 0.0018 (0.9) | 0.0023 (1.0) |
| single_latin | currier | 0.0000 (0.0) | 0.0000 (0.0) | 0.0000 (0.0) |
| single_latin | hand | 0.0008 (0.4) | 0.0011 (0.5) | 0.0011 (0.6) |
| single_latin | section | 0.0002 (0.1) | 0.0002 (0.1) | 0.0002 (0.1) |
| single_italian | currier | 0.0000 (0.0) | 0.0000 (0.0) | 0.0000 (0.0) |
| single_italian | hand | 0.0015 (0.7) | 0.0026 (1.0) | 0.0036 (1.2) |
| single_italian | section | 0.0013 (0.7) | 0.0018 (0.9) | 0.0023 (1.0) |
| timm | currier | 0.0074 (2.4) | 0.0112 (2.3) | 0.0137 (1.9) |
| timm | hand | 0.0059 (1.1) | 0.0112 (1.2) | 0.0179 (1.5) |
| timm | section | 0.0106 (1.6) | 0.0200 (2.0) | 0.0310 (2.4) |
| topic2_latin | currier | 0.0000 (0.0) | 0.0000 (0.0) | 0.0000 (0.0) |
| topic2_latin | hand | 0.0005 (0.3) | 0.0008 (0.4) | 0.0010 (0.5) |
| topic2_latin | section | 0.0004 (0.2) | 0.0006 (0.3) | 0.0006 (0.3) |
| topic2_italian | currier | 0.0000 (0.0) | 0.0000 (0.0) | 0.0000 (0.0) |
| topic2_italian | hand | -0.0001 (-0.0) | 0.0005 (0.2) | 0.0009 (0.4) |
| topic2_italian | section | 0.0000 (0.0) | 0.0003 (0.1) | 0.0004 (0.2) |
| topicdis_latin | currier | 0.0000 (0.0) | 0.0000 (0.0) | 0.0000 (0.0) |
| topicdis_latin | hand | 0.0010 (0.5) | 0.0011 (0.5) | 0.0011 (0.6) |
| topicdis_latin | section | 0.0001 (0.0) | 0.0001 (0.1) | 0.0001 (0.1) |
| topicdis_italian | currier | 0.0000 (0.0) | 0.0000 (0.0) | 0.0000 (0.0) |
| topicdis_italian | hand | 0.0016 (0.8) | 0.0025 (1.3) | 0.0033 (1.4) |
| topicdis_italian | section | -0.0002 (-0.1) | -0.0000 (-0.0) | 0.0001 (0.1) |

Notes on negative controls:
- **Topic shift (`topic2_*`, `topicdis_*`)**: Neither swapping source author by section (`topic2`) nor banning half the token mass per section (`topicdis`) triggers a gain above `0.02` at any level (`effect <= 0.0126`).
- **Timm (`timm`)**: Produces genuine cross-validated role-score gains from copying drift at `section` (`effect = 0.0436`, `p_holm = 0.037`), `bifolium` (`effect = 0.0850`, `p_holm = 0.000`), and `pagegroup` (`effect = 0.1613`, `p_holm = 0.000`), and is separated from `KEYED` by transitivity (`0.25`, `0.13`, `0.17 < 0.60`), giving **`GAIN WITHOUT CONSISTENCY`** on those three levels (`NO GAIN` at `currier` and `hand`).

## 5. Core test: Positive controls (Gate `G_POS`: FAIL)

19 of 20 positive controls pass; **`pos_lav_bifolium_italian` fails** (`call = GAIN WITHOUT CONSISTENCY`, `transitivity = 0.57` [`0.5718`] `< 0.60`), causing `G_POS = false`. Note that `recovery` (`0.84` [`0.8360`]) is reported here alongside `false_rate_mean` from `results109/verdict.json`.

| corpus | level | T | null mean (sd) | effect | z | p Holm | triples moved / n | transitivity | recovery | false rate | call |
|---|---|---|---|---|---|---|---|---|---|---|---|
| pos_full_section_latin | section | 0.8587 | -0.0003 (0.0003) | 0.8590 | 429.5 | 0.000 | 20 / 20 | 1.00 | 0.96 | 0.00 | KEYED |
| pos_p2_section_latin | section | 0.2206 | -0.0003 (0.0003) | 0.2209 | 110.5 | 0.000 | 20 / 20 | 1.00 | 1.00 | 0.00 | KEYED |
| pos_p4_section_latin | section | 0.3638 | -0.0003 (0.0003) | 0.3641 | 182.0 | 0.000 | 20 / 20 | 1.00 | 1.00 | 0.00 | KEYED |
| pos_p8_section_latin | section | 0.4448 | -0.0003 (0.0003) | 0.4451 | 222.5 | 0.000 | 20 / 20 | 1.00 | 1.00 | 0.00 | KEYED |
| pos_lav_section_latin | section | 0.7986 | -0.0010 (0.0010) | 0.7996 | 399.8 | 0.000 | 20 / 20 | 0.61 | 0.91 | 0.43 | KEYED |
| pos_full_bifolium_latin | bifolium | 0.6632 | -0.0071 (0.0011) | 0.6703 | 335.2 | 0.000 | 20 / 20 | 1.00 | 0.91 | 0.00 | KEYED |
| pos_p2_bifolium_latin | bifolium | 0.1490 | -0.0068 (0.0012) | 0.1559 | 77.9 | 0.000 | 20 / 20 | 0.99 | 1.00 | 0.01 | KEYED |
| pos_p4_bifolium_latin | bifolium | 0.2438 | -0.0069 (0.0012) | 0.2507 | 125.4 | 0.000 | 20 / 20 | 0.99 | 1.00 | 0.02 | KEYED |
| pos_p8_bifolium_latin | bifolium | 0.3992 | -0.0069 (0.0012) | 0.4061 | 203.1 | 0.000 | 20 / 20 | 1.00 | 1.00 | 0.02 | KEYED |
| pos_lav_bifolium_latin | bifolium | 0.5123 | -0.0221 (0.0045) | 0.5344 | 118.1 | 0.000 | 20 / 20 | 0.65 | 0.92 | 0.31 | KEYED |
| pos_full_section_italian | section | 0.8157 | -0.0033 (0.0027) | 0.8190 | 299.9 | 0.000 | 20 / 20 | 1.00 | 1.00 | 0.00 | KEYED |
| pos_p2_section_italian | section | 0.2626 | -0.0032 (0.0027) | 0.2658 | 98.2 | 0.000 | 20 / 20 | 1.00 | 1.00 | 0.00 | KEYED |
| pos_p4_section_italian | section | 0.3291 | -0.0032 (0.0027) | 0.3323 | 123.3 | 0.000 | 20 / 20 | 1.00 | 1.00 | 0.00 | KEYED |
| pos_p8_section_italian | section | 0.5599 | -0.0032 (0.0027) | 0.5631 | 211.2 | 0.000 | 20 / 20 | 1.00 | 1.00 | 0.00 | KEYED |
| pos_lav_section_italian | section | 0.6115 | -0.0095 (0.0042) | 0.6210 | 147.0 | 0.000 | 20 / 20 | 0.69 | 0.92 | 0.20 | KEYED |
| pos_full_bifolium_italian | bifolium | 0.5656 | -0.0215 (0.0062) | 0.5871 | 94.2 | 0.000 | 20 / 20 | 1.00 | 0.98 | 0.00 | KEYED |
| pos_p2_bifolium_italian | bifolium | 0.1303 | -0.0211 (0.0059) | 0.1514 | 25.8 | 0.000 | 20 / 20 | 1.00 | 1.00 | 0.02 | KEYED |
| pos_p4_bifolium_italian | bifolium | 0.2527 | -0.0210 (0.0060) | 0.2738 | 45.4 | 0.000 | 20 / 20 | 1.00 | 0.98 | 0.01 | KEYED |
| pos_p8_bifolium_italian | bifolium | 0.3636 | -0.0210 (0.0061) | 0.3846 | 63.3 | 0.000 | 20 / 20 | 1.00 | 0.99 | 0.01 | KEYED |
| **pos_lav_bifolium_italian** | bifolium | 0.3278 | -0.0292 (0.0052) | 0.3570 | 68.3 | 0.000 | 20 / 20 | **0.57** | 0.84 | 0.46 | **GAIN WITHOUT CONSISTENCY** |

Restricted searches (`k = 1, 2, 4` transpositions) for the section-level positive controls (`effect (z)`):

| corpus | level | k=1 | k=2 | k=4 |
|---|---|---|---|---|
| pos_full_section_latin | section | 0.1270 (63.5) | 0.2196 (109.8) | 0.3664 (183.2) |
| pos_p2_section_latin | section | 0.1506 (75.3) | 0.2209 (110.5) | 0.2209 (110.4) |
| pos_p4_section_latin | section | 0.1286 (64.3) | 0.2065 (103.3) | 0.2978 (148.9) |
| pos_p8_section_latin | section | 0.0962 (48.1) | 0.1670 (83.5) | 0.2656 (132.8) |
| pos_lav_section_latin | section | 0.0491 (24.6) | 0.1020 (51.0) | 0.1973 (98.7) |
| pos_full_section_italian | section | 0.1456 (72.8) | 0.2635 (131.8) | 0.4185 (193.6) |
| pos_p2_section_italian | section | 0.1688 (84.4) | 0.2644 (132.2) | 0.2648 (122.4) |
| pos_p4_section_italian | section | 0.1295 (64.7) | 0.2113 (105.6) | 0.3015 (139.4) |
| pos_p8_section_italian | section | 0.1513 (75.7) | 0.2816 (140.8) | 0.4131 (191.0) |
| pos_lav_section_italian | section | 0.0464 (23.2) | 0.0894 (44.7) | 0.1696 (84.8) |

Why `pos_lav_bifolium_italian` failed `G_POS`:
- All 16 one-to-one substitution controls (`full`, `p2`, `p4`, `p8` across both languages and both `section` and `bifolium`) achieve `transitivity = 0.99–1.00`, `recovery = 0.91–1.00`, `false_rate <= 0.02`, and `KEYED`.
- Under the Lavinde construction (2 homophones for each vowel and `n`/`r`, 6 nulls at 10%, 1-sign nomenclator covering 20% of tokens, dealt into a shared pool), mappings between units are not one-to-one permutations. Even the three passing Lavinde controls sit close to the `0.60` threshold (`0.61`, `0.65`, `0.69` with `false_rate` `0.20–0.43`), and at the smaller Italian bifolium unit size `pos_lav_bifolium_italian` drops to `transitivity = 0.5718` (`false_rate = 0.4561`), triggering `GAIN WITHOUT CONSISTENCY` rather than `KEYED`.

## 6. H3K: mixture of K key-variants (147 pages >= 80 tokens)

### 6.1 Held-out increments `Delta_K (null Q95)` and selection (from `results109/tables.md`)

| corpus | D2 (Q95) | D3 (Q95) | D4 (Q95) | D5 (Q95) | D6 (Q95) | K-hat | bootstrap K | 90% CI | ARI true |
|---|---|---|---|---|---|---|---|---|---|
| K1_k4_latin | -0.0006 (-0.0001) | -0.0000 (0.0001) | -0.0001 (0.0001) | -0.0001 (0.0000) | -0.0003 (0.0000) | 1 | {1: 30} | [1, 1] | 0.00 |
| K2_k4_latin | 0.0987 (-0.0002) | -0.0001 (0.0003) | -0.0002 (0.0000) | -0.0001 (0.0001) | -0.0002 (0.0002) | 2 | {2: 30} | [2, 2] | 1.00 |
| K3_k4_latin | 0.0623 (-0.0002) | 0.0768 (0.0002) | -0.0001 (0.0001) | -0.0002 (0.0002) | -0.0004 (0.0001) | 3 | {4: 2, 3: 27, 2: 1} | [3, 3] | 1.00 |
| K4_k4_latin | 0.0770 (-0.0002) | 0.0396 (0.0003) | 0.0548 (0.0000) | -0.0001 (0.0000) | -0.0001 (0.0002) | 4 | {4: 25, 5: 5} | [4, 5] | 1.00 |
| K3_k8_latin | 0.0762 (-0.0001) | 0.1235 (0.0000) | 0.0000 (0.0001) | -0.0004 (0.0002) | 0.0000 (0.0002) | 3 | {3: 23, 4: 7} | [3, 4] | 1.00 |
| **K3_k4_italian** | 0.0670 (-0.0005) | 0.0545 (0.0001) | **0.0249 (0.0003)** | 0.0001 (0.0000) | -0.0005 (0.0002) | **4** | {3: 27, 4: 3} | [3, 4] | 1.00 |
| topic2_latin | -0.0006 (-0.0003) | 0.0000 (0.0002) | -0.0002 (0.0001) | -0.0001 (0.0000) | -0.0001 (0.0002) | 1 | {1: 30} | [1, 1] | - |
| topicdis_latin | -0.0003 (-0.0001) | 0.0000 (0.0008) | -0.0001 (0.0002) | 0.0000 (0.0000) | 0.0000 (0.0000) | 1 | {1: 30} | [1, 1] | - |
| timm | 0.0111 (-0.0006) | 0.0083 (-0.0002) | 0.0077 (-0.0001) | 0.0020 (0.0000) | 0.0056 (0.0001) | 6 | {6: 30} | [6, 6] | - |
| **voynich** | -0.0025 (-0.0007) | 0.0000 (-0.0003) | -0.0013 (-0.0002) | -0.0002 (-0.0001) | -0.0003 (-0.0001) | **1** | {1: 30} | [1, 1] | - |

### 6.2 Gate outcomes and Voynich / Timm details

- **`G_H3K_NEG`: PASS (`true`)** — Both one-key topic-shift controls (`topic2_latin`, `topicdis_latin`) select `K_hat = 1` in observed data and in 30 / 30 bootstrap resamples.
- **`G_H3K_POS`: FAIL (`false`)** — Five planted controls match their true `K` with `ARI = 1.00` (for `K >= 2`). **`K3_k4_italian` fails** because its held-out log-likelihood at `K = 3` (`-2.183364`) improves at `K = 4` (`-2.158480`, `Delta_4 = 0.024884 > Q95 = 0.000274`), giving `K_hat = 4` instead of `3` (even though in the full-data `K = 4` fit in `results109/mix_K3_k4_italian.jsonl`, component 2 is empty, only 3 groups of 74 / 41 / 32 pages are populated with `ARI = 1.00`, and 27 / 30 bootstrap resamples select `K_hat = 3` [`boot_share_K3 = 0.90`]).
- **Timm (`timm`, reported, not gated):** Selects `K_hat = 6` (`boot_K = {6: 30}`, `90% CI = [6, 6]`, `K3_supported = false`), with positive increments across every step from `K = 2` to `K = 6` (`Delta_2 = 0.011072` down to `Delta_5 = 0.002031` and `Delta_6 = 0.005597`), matching the pilot expectation (`K = 5–6`). Against Voynich page metadata, its 6 groups have `V = 0.6736` (`ARI = 0.0368`) on `bifolium`, `V = 0.4462` (`ARI = 0.0587`) on `quire`, `V = 0.3174` (`ARI = 0.0473`) on `herbal_A_vs_B`, `V = 0.2816` (`ARI = 0.0510`) on `se`, `V = 0.2690` (`ARI = 0.0304`) on `cu`, `V = 0.2516` (`ARI = 0.0256`) on `herbalA_h1_vs_B_h23`, and `V = 0.2104` (`ARI = 0.0236`) on `hd`.
- **Voynich (`voynich`, descriptive only):**
  - `K_hat = 1`, `boot_K = {1: 30}`, `90% CI = [1, 1]`, `boot_share_K3 = 0.0`, `K3_supported = false`.
  - Held-out log-likelihoods (`HLL`): `K = 1: -1.587340`, `K = 2: -1.589876` (`Delta_2 = -0.002536 < Q95 = -0.000689`), `K = 3: -1.589862` (`Delta_3 = 0.000014`), `K = 4: -1.591119` (`Delta_4 = -0.001257`), `K = 5: -1.591295` (`Delta_5 = -0.000176`), `K = 6: -1.591582` (`Delta_6 = -0.000287`).
  - All 147 pages with `>= 80` tokens remain in component `0`, `group_maps = []`, and cross-tabulations against every preregistered partition (`cu`, `hd`, `se`, `quire`, `bifolium`, `herbalA_h1_vs_B_h23`, `herbal_A_vs_B`) are trivially `V = 0.0`, `ARI = 0.0`.

## 7. Limits and open items

1. **Failed certification gates:** Neither instrument passed all preregistered positive-control checks (`core_certified = false` due to `pos_lav_bifolium_italian`; `h3k_certified = false` due to `K3_k4_italian`). Consequently, Round 109 cannot issue a certified rejection of per-unit keys or H3K; Voynich numbers stand as descriptive evidence only.
2. **Transcription and carving:** Tested only on corpus `10b` (ZL glyph tokenization). A key acting on sub-glyph strokes or a different glyph carving is untested.
3. **Key model scope:** The pairwise and mixture models search 1-to-1 glyph relabellings. Homophonic, null-padded, and nomenclator keys are only partially represented as 1-to-1 relabellings, as reflected in `pos_lav_bifolium_italian` (`transitivity = 0.5718`, `false_rate = 0.4561`).
4. **Unit granularity:** Paragraphs are too short for the glyph-transition role statistic and were not tested (R91 covered opener-signalled keys).
5. **H3K optimization on `K3_k4_italian`:** Held-out fold fitting at `K = 3` landed short of the `K = 4` held-out score (`-2.183364` vs `-2.158480`), causing `K_hat = 4` even though the full-data `K = 4` fit left one component empty (`ARI = 1.00`).
