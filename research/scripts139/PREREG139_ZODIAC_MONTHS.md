> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 139: Zodiac Month Names (Latin-Script Annotations) — High-Res Verification, c.1420 Julian Ephemeris Sign→Month Offset, and Quantitative Romance Dialect Attribution (`#124`)

- **Issue**: `source issue #124` (the project owner's question on the Latin-script month names inside the zodiac wheels, e.g. under the Aries ram on `f71r`)
- **Date**: 2026-11-24
- **Scope**: Paleographic verification from full-resolution scans, astronomical/calendrical offset computation, and quantitative medieval Romance/Germanic dialect distance & phonological isogloss analysis. **No Voynich-script decipherment claims** (these are later reader annotations in Latin script, evidence about an early owner/reader, not necessarily the author).
- **Blind rule**: All positive and negative controls (`scripts139/1391_controls_pilot.py`) — Meeus Julian-1420 equinox verification, noisy dialect-family recovery across `11` historical c.1350–1500 month paradigms (`30` seeds each), and shuffled-month negative control (`50` seeds) — are executed and verified (`all_controls_pass == True`) BEFORE scoring the visually verified Voynich month list (`scripts139/1392_run_zodiac_months.py`).

---

## 1. Visual Verification Protocol (`results139/crops/*.png`)
- All `12` zodiac central medallions (`f70v2, f70v1, f71r, f71v, f72r1, f72r2, f72r3, f72v3, f72v2, f72v1, f73r, f73v`) are cropped at full source resolution (`920×920 px`) using `results78/diagrams.json` centers and visually read letter-by-letter before any tabulation.
- Each folio records: emblem drawn, ink/hand contrast vs Voynich rings, diplomatic reading (noting exact medieval suspension macrons over `e` in `septēb'`, `octēbre`, `nouēbre`, `decēbre`), expanded reading, published `voynich.nu` reading, and confidence.

---

## 2. Astronomical & Calendrical Offset Test (Arm 1)
- Compute exact solar ecliptic longitude `lambda(t)` across calendar year **1420 (Julian)** (midpoint of vellum radiocarbon 1404–1438) using Meeus solar equations (verified against historical c.1420 vernal equinox March 11–12 Julian).
- For every zodiac sign `s`, tabulate:
  1. Traditional medieval pairing (`Aries = March`, i.e. entry month = majority-occupancy month),
  2. Exact c.1420 Julian solar entry & exit dates and exact number of days spent in each calendar month,
  3. Observed Voynich written month and exact integer offset `Delta_m` (`mod 12`), tested against a uniform-random month null (`12` medallions including duplicated Aries `f70v1/f71r` and Taurus `f71v/f72r1`).

---

## 3. Quantitative Medieval Dialect Attribution & Isogloss Matrix (Arm 2)
- Compare the `10` distinct visually verified Voynich month names (testing BOTH diplomatic/unexpanded forms and macron-expanded forms, plus sensitivity on `abril` vs `aberil` and `jong` vs `jony`) against **`11` documented c.1350–1500 month paradigms**:
  1. `old_occitan` (Occitan / Provençal: `mars, abril, mai, junh, julhet, agost, septembre, octembre, novembre, decembre`)
  2. `franco_provencal` (Savoy / Dauphiné / Lyonnais: `mars, avril/abril, mai, jon/jun, jollet/juillet, aost/agost, septembre, octembre, novembre, decembre`)
  3. `northern_french` (Île-de-France / Middle French: `mars, avril, mai, juin, juillet, aoust, septembre, octobre, novembre, decembre`)
  4. `picard_walloon` (NE French / Walloon / Burgundian: `mars, avril, may, juing, jullet, aoust, septembre, octembre, novembre, decembre`)
  5. `catalan` (Old Catalan: `mars, abril, maig, juny, juliol, agost, setembre, octubre, novembre, desembre`)
  6. `aragonese` (Old Aragonese: `marzo, abril, mayo, junio, julio, agosto, setiembre, octobre, noviembre, diciembre`)
  7. `castilian` (Old Castilian: `marzo, abril, mayo, junio, julio, agosto, septiembre, octubre, noviembre, diciembre`)
  8. `piedmontese_lombard` (Old Gallo-Italic: `mars, avril, magg, zugn, luj, agost, setember, otemb(er), november, desember`)
  9. `tuscan_italian` (Old Tuscan: `marzo, aprile, maggio, giugno, luglio, agosto, settembre, ottobre, novembre, dicembre`)
  10. `middle_high_german` (Upper German / Alemannic: `merz, aberel, meye, brachet, heuwet, augst, herbstmanot, winmanot, wintermanot, christmanot` + Latinized MHG `merz, april, may, iuni, iuli, augst, september, october, november, december`)
  11. `medieval_latin` (`martius, aprilis, maius, iunius, iulius, augustus, september, october, november, december`)
- **Metrics**:
  1. Mean normalized Levenshtein distance across all `10` months (with `N = 5,000` bootstrap over the 10 months to give exact `95% CI` and pairwise dominance probabilities — so we honestly distinguish ties/border zones from clean winners!).
  2. **5 Binary Diagnostic Phonological Isoglosses**:
     - `ISO1_GALLO_DIM_JULY`: `-et` diminutive in July (`iollet / juillet / julhet`)
     - `ISO2_MARS_FINAL_S`: `mars` (vs `marzo / merz / martius`)
     - `ISO3_APRIL_B`: retained bilabial `-b-` in April (`aberil / abril`, vs French `avril` / Italian `aprile`)
     - `ISO4_OCTEMBRE_EM`: analogical `-em-` in October (`octe(m)bre`, vs `octobre / ottobre / octubre`)
     - `ISO5_AUGST_G`: retained velar `-g-` in August (`augst / agost`, vs French `aoust`)

---

## 4. Blind Controls & Gates (Piloted Before Scoring Voynich)

| Control | Setup | Gate |
|---|---|---|
| **`PC-EPHEMERIS-1420`** | Meeus solar longitude computation for Julian year 1420 | Vernal equinox (`lambda = 0°`) falls on `1420-03-11` or `1420-03-12` Julian (exact historical date) |
| **`PC-DIALECT-NOISY`** | `30` seeds per paradigm (`11` paradigms = `330` trials): perturb 2 random characters across the 10 months and score nearest paradigm | Top-1 exact dialect recovery `>= 0.90` and top-2 recovery `>= 0.98` |
| **`NC-SHUF-MONTHS`** | `50` random permutations of month-to-month pairings scored against `old_occitan` / `northern_french` | `FPR <= 0.10` at `alpha = 0.05` (edit distance beats null at `p < 0.05`) |
