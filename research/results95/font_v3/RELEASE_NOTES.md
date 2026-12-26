# Voynich Workshop font v3: release notes

**Status:** release candidate `font-v3.0-rc1`, not frozen. `font-v3.0` is tagged once the project owner has rated the core glyphs (unified base letters and benches).

- **Human-rated masters.** Every candidate master was shown to the project owner next to its real manuscript crops and the v2 glyph, for an up / down vote in the workshop (`Rate glyphs`).
  - +1 locks a master.
  - -1 sends it back for a rebuild.
  - A "best" pick among a glyph's candidates resolves the whole group.
  - Outcomes per glyph: `votes.json`, and `build_report.json` under `votes_applied`.
- **Picked shapes in the unified family** (so far): e, k and ch (with c, h and @150) are Hand 1 masters; the f57v composite uses Hand 5's d.
- **Hand repairs.** A glyph the project owner repaired on the Rate glyphs screen is credited "repaired by hand (the project owner)" in its provenance (`repairs.json`, before / after / diff images in `repairs/`). A repair that adds ink the real crops do not show is applied but flagged.
- **Licence and provenance.** SIL Open Font License 1.1. Outlines traced from the Beinecke Rare Book & Manuscript Library's open-access images of MS 408 (Yale University).
