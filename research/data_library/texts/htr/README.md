# Open HTR / palaeography transcription datasets (htr group)

Each sub-directory is one dataset: transcription files only (PAGE/ALTO xml, txt, csv, jsonl.gz), never images.
Datasets that were larger than ~10 MB unpacked are archived as `<slug>_transcriptions.tar.xz` next to `stats.json` (and, for Zenodo sets, `zenodo_record.json` with title, licence, DOI, file list).
Licence per dataset: see `data_library/htr_datasets.csv` (licence column) and the record json. Mostly CC-BY-4.0; non-commercial or share-alike exceptions: StABS Ratsbuecher (CC-BY-NC-SA-4.0), Castilian late medieval (CC-BY-NC-SA-4.0), TranscriboQuest 2025 Latin (CC-BY-NC-SA-4.0), AMSMB (CC-BY-SA-4.0), HIMANIS-ActSegmentation (AGPL-3.0+). Keep attribution when reusing.
`stats.json` per dataset: line counts and counts of lines with U+A75D/A75C/A775/A776 (rum), U+A75B (r rotunda), digit-4 tokens, planet/zodiac signs. All hits: `data_library/htr_hits_index.csv`. Rebuild: `scripts_library/htr_40_scan.py` (extract tar.xz first).
`_catalogue/htr-united.yml` is a copy of the HTR-United catalogue (138 datasets).
