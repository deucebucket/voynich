# Round 172 Addendum A: the verdict rule, repaired after the positive control failed

Locked 2026-11-28, after `results172/controls_172.json` and **before any Voynich head-to-head number** (the eval stage has not been run under either rule). The preregistered result stands as written: under PREREG172 the head-to-head is **INSTRUMENT_FAIL** and no Voynich verdict is quoted under that rule.

## What failed

PC-PRE at p = 0.10 was attributed correctly in only 9/30 seeds (21 MIXED); PC-SUF in 24/30 (6 MIXED). PC-CORE passed 30/30, NC-LINE and NC-PAGE gave NO_ORDER in 30/30 each.

The cause is visible in the stored contributions. A prefix carry lights the cells that contain the prefix of the next word, including core_i -> pre_i+1 and suf_i -> pre_i+1, because the prefix is correlated with the core and the suffix inside the same word. The prefix shares more with the core than with the suffix, so the core picks up more of this leak than the suffix (mean A over the 30 PC-PRE seeds: pre 0.0206, core 0.0025, suf 0.0006). The rule in PREREG172 sec. 3 compares each outer slot only with the core, so "suf below core" (D_suf upper bound < 0) turned a clear prefix plant into MIXED. The plant was attributed to the right slot every time by size; the rule mislabelled it.

## Change (only this)

The statistic, the cells, the null, the per-bit calibration, A_s, the bootstrap, the seeds, the thresholds and the gates are unchanged. The verdict now uses all three pairwise differences, pre - core, suf - core and pre - suf, each with its 95% page-block bootstrap interval from the same replicates:

- **NO_ORDER**: total T z < 3 (unchanged).
- A slot that beats both others (interval of the difference above 0 for both) gives **OUTER(pre)**, **CORE** or **OUTER(suf)**.
- Two slots that each beat the third but not each other give **TIE(a,b)** (TIE(pre,suf) is "outer, both").
- No interval excludes 0: **BALANCED**.
- Anything else: **MIXED**.

PC gates are the same: each single-slot plant at p = 0.10 must be named in >= 27/30 seeds; weak level p = 0.05 power reported with the 24/30 note; per hand >= 8/10 per slot; NC-LINE and NC-PAGE must give NO_ORDER or BALANCED in >= 28/30. The controls are rerun on the same seeds (so on identical data) and written to `results172/controls_172a.json`; the Voynich stage writes `results172/eval_172a.json` and also records what the PREREG172 rule would have said, labelled "not certified".

## Disclosure

This rule was chosen after seeing that the original rule failed on the positive controls, and after seeing the control means quoted above. It was not tuned on any Voynich number. The standard-control verdicts in `controls_172.json` (Latin and Dante MIXED, Italian prose and Gerard CORE, Timm NO_ORDER) were also seen; they are re-reported under the new rule.
