> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 100 addendum (dated exploratory, 2026-11-22): papal-curia cipher signs as a source set, two named pairings

Written after PREREG100 was merged (PR #386) and while the primary fit was running. It was written before any distance
involving the cipher signs, the project owner's crop or @176 was computed. Everything here is **exploratory**: raw p, outside the
primary Holm family, and no gate depends on it. Shapes only. The plaintext letter that Meister prints over a cipher sign
says nothing about any Voynich glyph.

## Source sets (data101, merged after the prereg)

`data101/cipher_alphabets_1379_1450` holds 332 signs from Meister 1906:
- Gabriel de Lavinde's key book of 1379: 294 signs (234 alphabet signs and 60 nulls).
- The 14th-c. "H-sign" slip: 6 signs.
- Petrus of Naples, 1363-64: 32 signs.

All are pre-1450.

- **cipher_pre1450:** a seeded draw of 40 of the 332 signs (seed "100:cipher_pre1450"). It is processed exactly like every primary set: k = 24, R = 20 subsets, pooled null B = 1000, coherent scripts, scrambled Voynich, X/Y ablations.
- **lavinde_k03:** Lavinde key 3 complete (26 signs), the key that holds the sign the project owner picked. Same procedure.
- **Simeone de Crema (1401):** not available locally. It is listed as not run.

The project owner's hypothesis, as the coordinator relayed it, concerns the Symbol Lab tiles: [project hypothesis, see Research Questions in the ledger]

## Named pairings

| # | Cipher sign | Voynich query |
|---|---|---|
| L1 | `lavinde1379.k03.pt_y` (a vertical stem standing on a horizontal double loop) | The project owner's uploaded crop: a small loop at the top, a long stem, an open ring at the foot. The folio is unidentified at the time of writing. It is searched among the v2 masters (all @-codes) and the data56 object crops; if not found, the crop itself is the query. |
| L2 | `lavinde1379.k04.pt_n`, which the project owner flips both ways (= rotated 180 deg) | v2 master `at176` (@176: a loop on a stem with a foot; ZL 3 times; RF1b writes @176 where ZL has k) |

Per pair:
- D under all 112 variant rules; the best rule and the top 5; identity D; rot180 D.
- Null: the same min-over-rules D for 200 null letters from the source sign's complexity decile (seed 100), p = (1 + #{null <= obs}) / 201.
- The rank of the sign among all 332 cipher signs.

## Gallows / k family

For cipher_pre1450 and lavinde_k03 the question is whether the set maps onto the gallows family (k t p f cth ckh cph cfh) more than null pseudo-scripts do. For each target, take the min over sources and variant rules of D. Two statistics:
- the mean over the 8 gallows targets;
- the gallows-minus-rest contrast.

Both are tested against 1000 pooled complexity-matched pseudo-scripts, one-sided. The gallows share of the targets that the full-set fit explains is also reported.

## Additions (same day, before any of these distances was computed)

- **L3:** `lavinde1379.k13.pt_z` (Meister 1906 p. 173, key 13, 1379; a pi shape, which the project owner flips vertically) against data56 `f1r_04` (the f1r red V with curled arms; round 35 G6 = @252/@253). Same statistic as L1/L2; the mirTB (vertical flip) D is also reported. Context only: the f1r red marks stand at paragraph starts on f1r, the page where Fagin Davis's 2024 MSI shows erased marginal letter columns (`ledger/msi_2014.md`).
- **Y inventory:** the three-stroke figure inside the toothed ring `85v-and-86r-foldout_69` is added to the Voynich-side Y count (by eye). The project owner paired it with Unicode U+1F709 aqua vitae. No dated pre-1450 form exists in data99 or in the period sets, so it is labelled "no period form available" and is not tested.
- Every comparison against the Unicode alchemical block (`alch_uni`) is labelled "post-period form (1620-1720 tables)". The period-sets agent found that the securely dated alchemical manuscripts before 1450 (Wellcome MS 708, Rupescissa, 1443; MS 523, Saulnier, 1430) write substances as words, not signs.
- **L4** (added before its distance was computed): `lavinde1379.k03.pt_f` (key 3, 1379), which the project owner flips vertically, against the font-v3 Hand 3 master `x` (`results95/font_v3/glyphs/VoynichWorkshop-Hand3/x.svg`). EVA x is rare: about 119 ZL word tokens contain it. The pair also enters the X/Y motif notes.
- **Random-pair baseline for all named pairs:** 200 random pairs of one cipher sign (out of 332) and one v2 core master (seed 100), each scored by the same min-over-112-rules D. For each of the project owner's pairs: the percentile of its best D among the random pairs. This answers whether his pairs rank higher than random pairs under the grammar.

## Cappelli named case and source set (added before any of these distances was computed)

- **cappelli_verified:** the data45 Cappelli signs whose printed gloss is verified (`data101/verification/cappelli_verify.json`), using the data101 retrace where one exists and otherwise the original trace if it is marked `trace_ok`. Seeded cap of 40. It gets the full set-level test of a primary set (exploratory, outside Holm).
- **C1:** retraced `pXXXI_04` ('= esse': two e's, each with a hooked stroke above) against the v2 masters sh, ch, and e+e side by side. Same pair statistic as L1-L4. Rank among the cappelli_verified signs.
- **Structural check (exploratory; `1062_sh_ch.py`):** does sh behave like a marked form of ch? Three statistics on corpus 10b: the difference in word-initial rate, the difference in the remainder length that follows, and the share of sh-word types whose ch-twin is attested. The null is every ordered pair of other glyphs whose frequencies are within 4x. No meanings.
