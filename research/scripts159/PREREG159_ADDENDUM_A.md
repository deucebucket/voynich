# Round 159, Addendum A (locked before the Voynich evaluation)

Written 2026-11-26 after a **controls-only smoke test** (`--smoke`: 6 PC-FACET-TAG seeds, 6 NC-SHUF seeds, 4 seeds per NC-PROSE corpus, N = 1,000, B = 200). **No real-Voynich statistic for this round had been computed.** The NC-SHUF runs use shuffled Voynich, which is a control.

Smoke result: PC-FACET-TAG axis power was 1.0 / 1.0 / 1.0 (A1 z of the outer slot about 20–34, A2 z −6.5 to −8.3, A3 pre-lag-1 z about 71–81). NC-SHUF fired 0/6 on A2 and 0/6 on A3 (A2 p from 0.045 to 0.83). NC-PROSE fired A1 0/4 on each of the four corpora. The 11-class metrics are not saturated on any null.

The preregistration is unchanged. This addendum adds one descriptive control and fixes one descriptive computation:

1. **PC-WEAK (descriptive, not gating).** The preregistered PC is strong: every axis sits far from its threshold, so its power says little about sensitivity near the threshold. We therefore add 10 seeds (159700 + s) of the same generator with a weaker page tilt (0.15 instead of 0.5) and weaker serial grouping (0.08 instead of 0.25). Its axis power and FACET_TAG_COMPATIBLE rate are reported in `controls_159.json` under `PC_WEAK_DESCRIPTIVE`. It does not enter certification or the verdict. A single smoke run with the weak settings still passed all three axes (A2 z −3.5, A3 pre-lag-1 z 17.7).
2. **Strata tiering (descriptive).** In the Currier A/B strata the code reused the whole-corpus full-value entropies for the TIER descriptor. It now recomputes `Hfull` on each stratum's own tokens. This changes nothing in the gating path, because strata are descriptive.
3. **Seed note.** NC-PROSE seeds for the 4th corpus (159500 + s) share integers with the NC-SHUF seeds. The generators are different (a prose offset vs a Voynich permutation), so the runs are independent in effect. The seeds are kept as preregistered.

All gates, seeds, null sizes and verdict rules stay as preregistered.
