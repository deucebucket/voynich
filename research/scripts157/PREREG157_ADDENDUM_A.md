# Round 157: Addendum A (locked before any `voynich_EVAL` generation)

Written 2026-11-26 after a **FIT-only** smoke test. No EVAL text was generated and no EVAL number was computed.

**Problem.** The preregistered M5c register is the set of bare short words, with initial s, d, t, y and l excluded, that are over-represented at FIT line start. Under that definition the register has exactly **1 type** (`sho`). With it, FIT-generated M5c scored phi_ex at z = +33 and R_ls at z = −17.

The FIT counts show the definition contradicts its stated purpose. Round 127's register is the short a/o stems **carrying an s/d/t prefix at line start**: `dain` 28 vs 73, `sor` 17 vs 10, `sol` 16 vs 14, `sar` 15 vs 12, `tol` 14 vs 9, `sain` 26 vs 10 (line-start vs mid-line counts). The bare stems are *depleted* at line start: `ain` 0/60, `aiin` 0/204, `ol` 18/255, `ar` 2/148. Excluding PFX4 initials removed exactly the forms the mechanism exists to model.

**Fix.** The M5c register R is redefined as up to 12 FIT word types meeting all of the following:
- 2 to 4 units long;
- the first unit is in PFX4 = {s, d, t, y};
- the rest is a short a/o stem (first unit `a` or `o`, 1 to 3 units);
- FIT line-start count ≥ 10;
- line-start/mid-line share ratio > 1.2.

Each type is weighted by its excess. The q_reg replacement, l-depletion (q_l) and scaled `spell_any` (s_spell) steps, the grid, the gates, the blockers and the verdict all stay exactly as preregistered.

This is the only change, and it applies only to M5c. It is a FIT-side definitional fix made before any EVAL contact.
