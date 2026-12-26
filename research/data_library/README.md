# data_library: open-channel manuscript and book library (data only)

A durable catalog of medieval manuscripts (priority 1350-1450), early printed books (post-1450, labelled reference only), finding aids, HTR datasets and open text corpora, gathered 2026-11-28 through official machine interfaces only (IIIF, OAI-PMH, open dumps, REST APIs). No test was run, nothing is compared with Voynich glyphs, no meaning is assigned.

| File | What |
|---|---|
| `catalog.csv` | 14,830 rows, one per manuscript/book/corpus. Columns: id, institution, shelfmark, title, date_start, date_end, date_basis (catalogue words quoted), place, language_script, genre, iiif_manifest, transcription (y/n), transcription_source, licence, access_method, fetched, needs, period, notes, group, tag_basis, priority, genre_class |
| `catalog_summary.md` | counts per group, period, priority, genre class, need tag |
| `SOURCES.md` | coverage table (ok / partial / blocked / key) and every per-endpoint table |
| `BLOCKED.md` | institutions that refused automated access, what is there, human routes, ranked folios for a human visit |
| `manifests/` | IIIF manifests under 300 KB (rows with `fetched=y`); larger ones are URL only |
| `finding_aids/` | PAL dump (CC BY), Jordanus hits, Wikidata dated MSS, CLaMM labels, Hill 1915 rows |
| `htr_datasets.csv`, `htr_dataset_stats.csv`, `htr_hits_index.csv` | 165 HTR datasets; per-dataset counts of rum marks, digit-4 tokens, sign characters; located lines (digit hits include folio and verse numbers: locators, not evidence) |
| `texts/` | open text corpora, git-ignored except per-corpus README/LICENCE/STATS (1.5 GB); `texts_manifest.csv` lists them; backup at `[private backup location]` |
| `_parts/` | per-group CSVs and source logs the catalog is merged from; `print_citations.csv` (Hill, Homeyer, Hudd citations of dated originals) |
| `robots_disallowed_hosts.txt` | manifest hosts whose robots.txt disallows scripts (rows are browser-only) |

## Reading the catalog

- `needs` tags: a_numeral4, b_jupiter, c_merchant, d_rum (verified exemplar exists) / d_rum_cand (Latin-text candidate), t2_table, t2_inventory, t2_verse, t2_herbal, t2_recipe, t2_nonlatin, ref_printed, ref_scholarly, finding_aid. Tags are catalogue-keyword guesses (`tag_basis=keyword`) except finding-aid rows; they say where to look, not what is there.
- `period`: pre1450 (inside or around 1350-1450), early, post1450 (reference only, not counted toward the 1350-1450 gate). `priority` A: pre1450 + manifest + calendar/astronomical/account/notarial/inventory genre.
- Many dates are a century or a wide range (stated in `date_basis` / notes). Ids are unique.
- Licences are recorded as the source states them (CC0, PDM, CC BY, "not stated"). Images are not stored here; `manifests/` plus region URLs make them re-fetchable. Plates in Cappelli, Homeyer, Hudd, Hill are redrawn reference, never exemplars.

## Re-fetching

```
python3 scripts_library/fetch_iiif.py --list
python3 scripts_library/fetch_iiif.py --need b_jupiter --manifest-only --limit 50
python3 scripts_library/fetch_iiif.py --id uk-... --images 1-20     # open licences only; images to library/ (ignored)
python3 scripts_library/merge_catalog.py                            # rebuild catalog.csv from _parts/
python3 scripts_library/build_sources_md.py
```

`scripts_library/liblib.py` does the polite fetching (>= 1 s per host, generic User-Agent, robots.txt check, challenge/403/429 raise `Blocked`; it never retries around a block). The other `scripts_library/<group>_*.py` re-run each harvest (resumable from `data_library/_cache/`, git-ignored). Europeana was used only with its public demo key `api2demo`, sparingly.

## Exemplars

New round-156 exemplars are in `data156/exemplars/` (see its README addendum for counts and caveats).
