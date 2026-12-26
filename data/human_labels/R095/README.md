# R095: owner votes on font glyph variants

**What was labelled.** 28 votes by the owner on candidate glyph shapes in the Round 95 font build (23 glyph/variant ids across several hand families). A vote is +1 (accept; locks the master) or -1 (send back for rebuild), with an optional flag marking the variant as the best pick of its group. These judge drawn shape quality, not readings.

**Why / procedure.** `research/scripts95/REPORT95b_VOTES_REPAIRS.md` and `research/scripts95/955_vote_pack.py`: the candidates were shown next to the original crops in the workshop vote pack, and the owner rated them up or down. Rule: +1 locks a master; -1 triggers a rebuild (an up-voted alternate, else the v2 shape, else a re-cut), republished as version + 1. One rater, one pass, not blind. No agreement statistic. The report text counts 18 votes at the time it was written; the vote file used here holds 28 (27 of +1, 1 of -1, 19 best picks) from a later collection. Authorship is determined from the `author` field on every vote, which names the owner.

**Source.** `research/results95/font_v3/votes.json` (`outcomes`, each with a `votes` list).

**File.** `font_glyph_votes_R095.csv`: `variant_id`, `family`, `glyph`, `kind` (base, odd...), `variant_version`, `vote_value`, `best_pick` (0/1), `carried_over_from_version` (an earlier version's vote carried over after a technical similarity test), `vote_date_utc`, `variant_outcome`.

**Transformation.** Timestamps converted from milliseconds to a UTC date. Dropped: `author` (role: owner), `note` (always empty), the carry-over test numbers. The hand repairs recorded in `research/results95/font_v3/repairs.json` are shape edits, not labels, and are not exported.
