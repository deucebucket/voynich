# Round 168 Addendum A. Code fixed to match the prereg text before any battery ran

Merged before any split battery, sd_half_v2 value or gate number existed. The prereg (`PREREG168_SDHALF_RECALIBRATION.md`, PR #613) is not edited.

**Discrepancy.** Prereg §2 fixes the equal-token tolerance at `|n_FIT − n_EVAL| <= 200` running tokens (R119's `max_imbalance`), and the bookkeeping check quoted there (200/200 distinct, mean 15.3 draws, mean imbalance 102) was run with `tol=200`. The merged `scripts168/common168.py` default was `TOL = 700` (its docstring said "2.0%"). A first `controls` launch printed only the G-DISTINCT bookkeeping line with the 700 default (200/200 and 200/200 distinct, mean imbalance 344) and was killed before any battery finished; nothing from it is kept.

**Fix.** `common168.TOL = 200`, as the prereg text says. Nothing else changes: no gate, threshold, seed, estimator, panel or change rule. The preregistered text governs.
