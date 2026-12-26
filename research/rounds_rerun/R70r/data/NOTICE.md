# Scribal line-broken manuscripts (round 70r control data)

`scribal_lines.json.gz` is built by `rounds_rerun/R70r/scripts/70r0_build_scribal.py` from three HTR ground-truth
sets fetched by the library acquisition (`data_library/texts/htr/`, not in git). Transcriptions only, no images.
Lines are in the reading order of the eScriptorium ALTO export (one file per page, TextBlocks and TextLines in
order). Licence of all three sets: CC-BY 4.0. Keep the attribution below when reusing.

| set in this file | source dataset | reference |
|---|---|---|
| latin_prose, latin_verse | CREMMA Medii Aevi (Latin manuscripts, 12th-16th c.) | Clérice, Vlachou-Efstathiou, Chagué, "CREMMA Medii Aevi: Literary manuscript text recognition in Latin", Journal of Open Humanities Data, 2023 (hal-03828353) |
| latin_prose, latin_verse | HTRomance, Latin subset | HTRomance project (HTR-United catalogue, `htromance-latin`) |
| italian_prose, italian_verse | HTRomance, Italian subset | HTRomance project (HTR-United catalogue, `htromance-italian`) |

Counts: latin_prose 33 manuscripts, 167 pages, 10,487 lines, 87,914 words; italian_prose 5 manuscripts, 23 pages,
1,213 lines, 8,368 words; latin_verse 10 manuscripts, 2,949 lines; italian_verse 5 manuscripts, 1,351 lines.
The prose / verse split is by manuscript content (list in the build script).

Integrity check of the reading order (no Voynich statistic involved): the last word of a line joined to the first
word of the next line gives a word attested at least twice in the set 841 times in 10,206 Latin prose line pairs,
against 65 when the next lines are shuffled within the page (Italian prose 109 against 10.5). The copy of CATMuS
used in round 152 is not in reading order (41 against 36 for hyphenated line ends) and is not used.
