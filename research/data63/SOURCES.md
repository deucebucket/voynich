# Round 63 sources (data63/raw/, not in git; rebuild with the commands below)

Fetched 2026-11-21, one request every 2-3 s, generic User-Agent `research-fetch/1.0`, no account details. `scripts63/630_build_controls.py` turns them into `data63/units63.json` (units = entries, recipes, paragraphs, verses, headings; tokens normalised as in the prereg).

| Id (class) | Local file | Fetched from | Text and status |
|---|---|---|---|
| tariff_1550 (list) | raw/tcp/A21347.xml | `https://raw.githubusercontent.com/textcreationpartnership/A21347/master/A21347.xml` | *The rates of the custome house bothe inwarde and outwarde*, London 1550 (customs tariff). EEBO-TCP Phase I, public domain / CC0 |
| rome_rates_1673 (list) | raw/tcp/A38175.xml | same pattern, A38175 | *The Book of rates now used in the sin custom-house of the church of Rome* (prices of dispensations and pardons), London 1673. EEBO-TCP, CC0 |
| music_catalogue_1691 (list) | raw/tcp/A31255.xml | A31255 | *A Catalogue of ancient and modern musick books*, London 1691 (sale catalogue). EEBO-TCP, CC0 |
| tcp_tables (list) | raw/tcp/A22113.xml, B03010.xml, A24509.xml | same pattern | *Officers fees for Englishmen ... port of London* 1615; *The table of the prices to be payed to the bell-men and grave-makers*, Edinburgh 1658; *An account of monies disbursed out of the tonnage and poundage* 1642. EEBO-TCP, CC0 |
| richmond_inventories (list) | raw/ia/willsandinvento01raingoog_djvu.txt | `https://archive.org/download/willsandinvento01raingoog/willsandinvento01raingoog_djvu.txt` | J. Raine (ed.), *Wills and Inventories from the Registry of the Archdeaconry of Richmond*, Surtees Society 26 (1853). Public domain; archive.org OCR (errors kept) |
| durham_accounts (list) | raw/ia/durhamhouseholdb18surtuoft_djvu.txt | `https://archive.org/download/durhamhouseholdb18surtuoft/durhamhouseholdb18surtuoft_djvu.txt` | J. Raine (ed.), *The Durham Household Book; or, the accounts of the bursar of the monastery of Durham, 1530-1534*, Surtees Society 18 (1844). Public domain; OCR |
| forme_of_cury (recipe) | raw/ia/8cury10.txt | `https://archive.org/download/theformeofcury08102gut/8cury10.txt` | *The Forme of Cury* (c. 1390), ed. S. Pegge 1780; Project Gutenberg #8102. Public domain |
| good_huswife_1587 (recipe) | raw/tcp/A19957.xml | A19957 | T. Dawson, *The good huswifes jewell*, 1587. EEBO-TCP, CC0 |
| widowes_treasure_1588 (recipe) | raw/tcp/A09123.xml | A09123 | *The widowes treasure*, 1588. EEBO-TCP, CC0 |
| gentlewoman_1653 (recipe) | raw/tcp/A47270.xml | A47270 | *A true gentlewomans delight*, 1653. EEBO-TCP, CC0 |
| celsus_5_6 (recipe) | ../data38/celsus_tokens.json | round 38 (LacusCurtius, Marx 1915) | Celsus, *De medicina* books 5-6. Public domain |
| herball_1552 (herbal) | raw/tcp/A03040.xml | A03040 | *A boke of the propreties of herbes called an herball*, 1552. EEBO-TCP, CC0 |
| gerard_1633 (herbal) | raw/tcp/A01622.xml | A01622 | J. Gerard, ed. T. Johnson, *The herball or Generall historie of plantes*, 1633 (first 1,500 lines used). EEBO-TCP, CC0 |
| compleat_herbal_1694 (herbal) | raw/tcp/A53912.xml | A53912 | J. Pechey, *The compleat herbal of physical plants*, 1694. EEBO-TCP, CC0 |
| bede, caesar, italian_prose, dante (prose) | ../data10/corpora10.json | round 10 | natural segmentation (paragraphs; Dante verses) |
| litany_all, psalms (reported only) | ../data20/genres20.json | round 20 | natural lines |
| index | raw/TCP.csv | `https://raw.githubusercontent.com/textcreationpartnership/Texts/master/TCP.csv` | the TCP catalogue, used to find the documents |

Looked at and not used:
- 18th-c. German apothecary *Taxa* on archive.org (`b30524775` Basel 1701, `b30545456` 1731): Fraktur OCR scrambles item and price columns; no entry recoverable. Kept in raw/ia for the record.
- `willsandinvent00camduoft` (Tymms, *Wills and Inventories ... Bury St Edmund's*, 1850): fetched, mostly wills (bequest prose), not used.
- Bristol particulars of account (Carus-Wilson, Bristol Record Society 7, 1937): not public domain.
- No bathhouse or bath-service tariff with a public-domain transcription was found.

Rebuild: fetch the files above into `data63/raw/tcp/` and `data63/raw/ia/`, then `python3 scripts63/630_build_controls.py`.
