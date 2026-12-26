> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 143: Rosettes Foldout (`f85–f86` / `fRos`) — Full-Res Castle Merlon Verification, ZL Coding, Label-Register Test, Recurrence Elsewhere in the Book, and 9-Rosette Topology (`#121`)

- **Issue**: `source issue #121` (the project owner's question on the 6-panel Rosettes foldout `f85–f86`: corner castle swallow-tail merlons, ZL transcription coding, `o-/no-qo` label register, vocabulary recurrence elsewhere in the book, causeway consistency, and ray/sector counts)
- **Date**: 2026-11-24
- **Scope**: Purely visual-architectural verification, codicological/graph topology, and distributional lexical statistics. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive and negative controls (`scripts143/1431_controls_pilot.py`) — register classification recovery (label vs prose), planted cross-section vocabulary link recovery, and random-shuffle FPR — are executed and verified (`all_controls_pass == True`) BEFORE running real `fRos` statistical tests (`scripts143/1432_run_rosettes.py`).

---

## 1. Three Preregistered Arms

### Arm 1 — Full-Res Visual Architecture & 9-Rosette Graph Topology (`results143/`)
- Directly inspect `0158-85v-and-86r-foldout.jpg` (`7925 × 7268 px`) via full-foldout overview (`rosettes_overview.jpg`) and 1:1 native crops of the Top-Right Rosette 3 castle (`castle_R3_native.jpg`) and Bottom-Right Rosette 9 walled fortress (`castle_R9_native.jpg`).
- Verify and tabulate:
  1. Corner castle battlement morphology (swallow-tail Ghibelline merlons on `R3` & tiered ramparts/blue X-roof keep on `R9`),
  2. Exact `3 × 3` grid connectivity (`R1..R9`) of causeways/bridges + `4` corner diagonal projections,
  3. Radial ray/lobe counts on every symmetric rosette (`R2`, `R4`, `R7`, `R8`).

### Arm 2 — ZL Coding Audit & Label-Register Classification (`o-/ot/ok-` vs `qo-`)
- Tabulate exact ZL locus types across all `f85*`, `f86*`, and `fRos` panels (`@L0/+L0`, `@Cc/=Cc/+Ca`, `@Pb/+Pb/*Pb`, `@P0/+P0`).
- Test statistically (exact `2×2` Fisher / permutation `N = 3,000` + prefix-profile JSD) whether `fRos` labels (`L`, `157` tokens), `fRos` circular rings (`C`, `343` tokens), and `fRos` corner boxes (`P`, `39` tokens) classify with the manuscript's **`o-/no-qo` label register (C9)** (`zodiac/pharma/bio/astro` labels) vs **running paragraph prose** (including the rest of the `f85–f86` foldout paragraphs `f85r1, f86v3, f86v5, f86v6`!).

### Arm 3 — `fRos` Vocabulary Recurrence Elsewhere in the Manuscript
- Measure exact shared word types, Jaccard, and IDF-weighted overlap between `fRos` (`L+C+P`, and separately `fRos_L` labels and `fRos_C` rings) and **every other section** (`zodiac, pharmaceutical, biological, astronomical, herbal, stars, other_cosmological`), tested against:
  1. **Null A (`NULL_MAIN_LEX_MATCHED`, `N = 2,000`)**: Length- and corpus-frequency-matched random word samples drawn from Voynich running text (testing whether `fRos` shares more words with any section than expected by generic manuscript vocabulary).
  2. **Null B (`NULL_SEC_POOL_PERM`, `N = 2,000`)**: Section-label permutations across the other label-bearing sections (testing whether `fRos` labels specifically couple to `zodiac`, `pharmaceutical`, `astronomical`, or `biological` labels above the generic cross-section label pool).
- Tabulate all rare (`running_count <= 3`) `fRos` words recurring elsewhere in the book and their exact target folios!

---

## 2. Blind Controls & Gates (Piloted Before `fRos`)

| Control | Setup | Gate |
|---|---|---|
| **`PC-REG-CLASS`** | `30` seeds: `150`-token random samples of real non-`fRos` labels vs `150`-token samples of real paragraph prose classified by `(o-, qo-, ot/ok-)` JSD | `100%` (`30/30`) separation (`p < 0.001`) |
| **`PC-ROS-LINK`** | `30` seeds: plant `12` rare shared words into a synthetic `fRos`-sized label set (`n=157`) and a target section (`n=300`) | Primary `idf_overlap` detects link at `>= 95%` power (`p < 0.01`) |
| **`NC-ROS-SHUF`** | `50` random splits of non-`fRos` label pool | `FPR <= 0.10` at `alpha = 0.05` |
