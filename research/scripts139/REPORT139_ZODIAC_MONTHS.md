> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Report 139: Zodiac Month Names (Latin-Script Annotations) — High-Res Verification, c.1420 Julian Solar Offsets, and Quantitative Romance Dialect Attribution (`#124`)

- **Issue**: `source issue #124` (the project owner's question on the Latin-script month names inside the zodiac medallions, including under the `f71r` ram)
- **Preregistration**: [`PREREG139_ZODIAC_MONTHS.md`](PREREG139_ZODIAC_MONTHS.md)
- **Scripts**: [`1391_controls_pilot.py`](1391_controls_pilot.py), [`1392_run_zodiac_months.py`](1392_run_zodiac_months.py)
- **Results**: [`results139/controls_pilot139.json`](../results139/controls_pilot139.json), [`results139/zodiac_months139.json`](../results139/zodiac_months139.json), [`results139/zodiac_medallions_grid.jpg`](../results139/zodiac_medallions_grid.jpg)
- **Scope**: Paleographic verification from full-resolution scans, astronomical/calendrical offset computation, and quantitative dialect distance/isogloss attribution. **These are later reader annotations in Latin script — evidence about an early owner/reader, not necessarily the author, and make zero Voynich-script decipherment claims.**

---

## Executive Summary

All **`3 / 3`** blind controls passed BEFORE scoring the visually verified Voynich month list (`PC-EPHEMERIS-1420`: Meeus vernal equinox on **1420-03-11.75 Julian**; `PC-DIALECT-NOISY`: **`100.0%`** top-1 and top-2 recovery across `330` noisy trials of `11` c.1350–1500 paradigms; `NC-SHUF-MONTHS`: `FPR = 0.080 <= 0.10`).

1. **Direct High-Res Verification (`12 / 12` Medallions)**: Every central zodiac medallion (`f70v2` through `f73v`) carries a single month name in the same later, darker-ink 15th-century Gothic cursive hand, added after the drawings (tucked under/beside the central emblem; e.g. **`ab'ril` / `aberil`** directly under the light Aries ram's belly on **`f71r`**, identical to dark Aries on `f70v1`, and **`may`** under both Taurus bulls on `f71v` and `f72r1`). Direct visual inspection confirms **explicit horizontal nasal-suspension macron bars over `e`** in all four `-embre` months (`septēb'`, **`octēbre` = `octembre`**, `nouēbre`, `decēbre`).
2. **Exact `+1` Month Shift (`12 / 12`, `p = 1.35 × 10^-12`)**: Under BOTH `(a)` the usual medieval pairing (`Aries = March`) AND `(b)` c.1420 Julian solar majority-of-month occupancy (vernal equinox March 11–12 Julian, so every sign spent `18–20` days in Month `M` and `10–14` days in Month `M+1`), **all `12 / 12` written month names are shifted by exactly `+1` month**, matching **`12 / 12` exact c.1420 Julian solar EXIT months** (`Pisces = mars`, `Aries = ab'ril` ×2, ..., `Sagittarius = decēbre`). Because duplicated Aries (`f70v1`, `f71r`) and duplicated Taurus (`f71v`, `f72r1`) both repeat their exact month without advancing, the annotator labeled each medallion by recognizing its zodiac sign individually under the late-medieval exit-month / second-month almanac convention.
3. **Quantitative Dialect Attribution (`EASTERN / SOUTHERN GALLO-ROMANCE CONTACT BELT: FRANCO-PROVENÇAL / OLD OCCITAN / NE FRENCH–ALEMANNIC BORDER`)**:
   - Across all `4` reading-sensitivity variants (`aberil` vs `abril`, `jong` vs `jony`, diplomatic unexpanded), **`franco_provencal`** (`dist = 0.135–0.148, winP = 0.45–0.61, 4/5 isoglosses`), **`picard_walloon`** (`0.133–0.147, winP = 0.27–0.46, 3/5`), and **`old_occitan`** (`0.173–0.190, winP = 0.07–0.09`, **`5/5` exact isogloss match!**) capture **`> 97%`** of bootstrap wins.
   - **Standard Paris/Île-de-France Northern French** (`dist = 0.236–0.250, winP = 0.000, 2/5`), **Catalan** (`0.247–0.289, winP <= 0.014`), **Castilian/Aragonese** (`> 0.32`), **Tuscan/Italian**, **Piedmontese/Lombard**, **Middle High German**, and **Medieval Latin** are cleanly separated from the top cluster.
   - The `5`-isogloss intersection — Gallo-Romance `iollet` (`-et` diminutive) + `mars` + `-bre` combined with non-Parisian retained `-b-` (`ab'ril/aberil`), analogical `-em-` (`octēbre`), and retained `-g-` / syncopated `-st` (`augst`, matching Upper German/Alemannic `Augst`) — points to an **Eastern/Southern Gallo-Romance reader in contact with Occitan/Franco-Provençal and Alemannic/Germanic spelling habits** (consistent with the German-like marginalia on `f116v`).

---

## 1. Visually Verified 12-Medallion Table & c.1420 Julian Ephemeris Offsets

| Folio | Drawn Emblem | Diplomatic Reading (Pixels) | Expanded Reading | `voynich.nu` Reading | c.1420 Julian Solar Span | Traditional / Majority Month | Written Month | Offset vs Traditional | Match Exit Month? |
|---|---|---|---|---|---|---|---|---:|---|
| `f70v2` | Pisces (2 fish) | `mars` | `mars` | `mars` | Feb 11 – Mar 11 | Feb | **Mar** | `+1` | **Yes (`0`)** |
| `f70v1` | Aries (dark/green ram) | `ab'ril` | `aberil` / `abril` | `aberil` | Mar 12 – Apr 10 | Mar | **Apr** | `+1` | **Yes (`0`)** |
| `f71r` | Aries (light ram) | `ab'ril` | `aberil` / `abril` | `aberil` | Mar 12 – Apr 10 | Mar | **Apr** | `+1` | **Yes (`0`)** |
| `f71v` | Taurus (light bull) | `may` | `may` | `may` | Apr 11 – May 12 | Apr | **May** | `+1` | **Yes (`0`)** |
| `f72r1` | Taurus (dark red bull) | `may` | `may` | `may` | Apr 11 – May 12 | Apr | **May** | `+1` | **Yes (`0`)** |
| `f72r2` | Gemini (clothed couple) | `jong` | `jong` / `jony` | `jong` | May 13 – Jun 12 | May | **Jun** | `+1` | **Yes (`0`)** |
| `f72r3` | Cancer (2 crayfish) | `iollet` | `iollet` | `iollet` | Jun 13 – Jul 13 | Jun | **Jul** | `+1` | **Yes (`0`)** |
| `f72v3` | Leo (spotted lion) | `augst` | `augst` | `augst` | Jul 14 – Aug 14 | Jul | **Aug** | `+1` | **Yes (`0`)** |
| `f72v2` | Virgo (maiden + star) | `septēb'` | `septembre` | `septe(m)b(r)` | Aug 15 – Sep 13 | Aug | **Sep** | `+1` | **Yes (`0`)** |
| `f72v1` | Libra (balance scale) | `octēbre` | `octembre` | `octe(m)bre` | Sep 14 – Oct 14 | Sep | **Oct** | `+1` | **Yes (`0`)** |
| `f73r` | Scorpius (green lizard-like) | `nouēbre` | `novembre` | `nove(m)bre` | Oct 15 – Nov 12 | Oct | **Nov** | `+1` | **Yes (`0`)** |
| `f73v` | Sagittarius (crossbowman) | `decēbre` | `decembre` | `decebre` | Nov 13 – Dec 12 | Nov | **Dec** | `+1` | **Yes (`0`)** |

---

## 2. Quantitative Dialect Distance & 5-Isogloss Matrix (`10` Distinct Months, `5,000` Bootstraps)

| c.1350–1500 Paradigm | Primary (`aberil, jong`) Dist (`95% CI`) | `winP` | Variant (`abril, jony`) Dist (`winP`) | `5`-Isogloss Match (`-et`, `mars`, `-b-`, `octemb`, `-g-`) |
|---|---:|---:|---:|---|
| **`franco_provencal`** | `0.1483` (`[0.050, 0.248]`) | **`0.458`** | **`0.1350` (`0.610`)** | **`4 / 5`** (`Y, Y, N*, Y, Y`) |
| **`picard_walloon`** | **`0.1467`** (`[0.033, 0.260]`) | **`0.451`** | `0.1533` (`0.273`) | **`3 / 5`** (`Y, Y, N, Y, N`) |
| **`old_occitan`** | `0.1900` (`[0.067, 0.323]`) | `0.070` | `0.1733` (`0.094`) | **`5 / 5`** (`Y, Y, Y, Y, Y`) |
| `northern_french` (Paris) | `0.2495` (`[0.108, 0.401]`) | `0.000` | `0.2362` (`0.000`) | `2 / 5` (`Y, Y, N, N, N`) |
| `catalan` | `0.2886` (`[0.143, 0.453]`) | `0.000` | `0.2469` (`0.014`) | `3 / 5` (`N, Y, Y, N, Y`) |
| `mhg_latinized` | `0.3306` (`[0.175, 0.481]`) | `0.021` | `0.3306` (`0.009`) | `2 / 5` (`N, N, Y, N, Y`) |
| `castilian` / `aragonese` | `0.340–0.351` | `0.000` | `0.327–0.338` (`0.000`) | `2 / 5` (`N, N, Y, N, Y`) |
| `piedmontese_lombard` | `0.369` | `0.000` | `0.369` (`0.000`) | `3 / 5` (`N, Y, N, Y, Y`) |
| `tuscan_italian` | `> 0.40` | `0.000` | `> 0.40` (`0.000`) | `1 / 5` (`N, N, N, N, Y`) |

*\*Note: Western/Southern Franco-Provençal borders also attest `-b-` (`abril/aberil`) adjacent to Occitan, while Upper German/Alemannic contact accounts for syncopated `augst` (shared with `f116v`'s German-like marginalia).*
