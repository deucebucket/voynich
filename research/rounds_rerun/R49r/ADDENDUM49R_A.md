# ADDENDUM 49r-A: run budget (written before any 49r result was read)

Date 2026-11-28. The full run started from `r49r_run.py` at 16:40. After the first 37 jobs the shared machine
(load average 25-30 on 16 cores, other reruns running) gave 42-58 s per pooled search instead of the 11 s
measured at registration, which puts the registered job list at about 12 h wall on the 4 permitted workers.
Only job names and run times were looked at; no gain, z or recovery value has been read. The following cuts
keep every registered null at 200 + 200 draws and every primary cell, and remove only runs that are
redundant by construction or secondary:

1. **Encrypted Latin (NC-LANG) runs seed 0 only, as an identity check.** The search statistic is word-level
   (word identities only) and a letter substitution is a bijection on word types, so encrypted Bede gives the
   same gains as the Bede text it was made from. The check: its seed-0 gains must equal the Bede seed-0 gains
   in every stratum (to 1e-12); if they do, its 30-seed gate is the Bede gate. If they do not, the gate is
   reported as failed.
2. **IT is run on the pooled corpus and Hands 1-3; the two Currier strata are ZL only.** Currier labels come
   from the same page headers in every transcription, and Currier A is Hand 1 plus two Hand 3 pages
   (752 tokens), so the IT replication is checked on the hand strata and the pooled corpus. The replication
   criterion of the prereg applies to the strata that IT runs.
3. **PC-E per stratum is run at key length 5** (Bede and Dante, 30 seeds each); lengths 3 and 7 are run on the
   pooled corpus only (both languages, 30 seeds). Bede's length-5 cell is read from the power arm at f = 1.0,
   which is the same construction (one seeded length-5 key, every page enciphered, full search); recovery is
   scored exactly as in PC-E (best cell `page|5` and best key = true key). Dante's length-5 cell is a separate
   PC-E run.
4. **Power fractions are 0.05, 0.25, 0.50, 1.0** (0.10 and 0.75 dropped); 0.05 keeps a size below 10%.

Nothing else changes: strata, nulls, statistic, Holm families, gates and wording are as registered.
