# Round 20 sources (data20/raw/, not in git; rebuild with the commands below)

All fetched sequentially (3-4 s apart) with a generic User-Agent (`research-fetch/1.0`) and no account details, 2026-11-20.
Wikisource pages came from `https://<lang>.wikisource.org/w/index.php?title=<title>&action=raw`.
Licence: Wikisource's own compilation/markup is CC BY-SA 4.0; the underlying texts are public domain unless flagged.
`scripts20/10_build_genres.py` turns these files into `data20/genres20.json`.

| Genre | Local file(s) | Source | Text status |
|---|---|---|---|
| (a) litany | lit_sanctorum.txt | la.wikisource.org "Litaniae Sanctorum" | Modern Roman form (R. responses, "ora pro nobis"). Wikisource-hosted; underlying liturgical text, PD status of this modern edition not verified. Not medieval. |
| (a) litany | lit_arelatenses.txt, lit_carolinae.txt, lit_patribus.txt, lit_byz.txt | la.wikisource.org "Litaniae Arelatenses / Carolinae / constitutae a S. patribus / Byzuntinae (Auctor incertus)" (10th c. texts, Migne PL 138, 1844-65) | PD (Migne) |
| (a) litany | lit_lauretanae.txt | la.wikisource.org "Litaniae Lauretanae beatae Mariae Virginis" | 16th c. form; PD |
| (b) charms | charm_ohg_1..10.txt (no. 8 excluded as a table layout) | de.wikisource.org "Althochdeutsche Zaubersprüche" and its subpages (Wiener Hundesegen, Lorscher Bienensegen, Pro Nessia, Contra vermes, Ad signandum domum, Strassburger Blutsegen, Ad equum errehet, Bamberger Blutsegen, Spurihalz). Edition: Braune, Althochdeutsches Lesebuch, ed. Helm (13th ed. 1958) | 9th-10th c. texts, PD; the 1958 edition's editorial layer may carry its own rights, only the transcribed text is used |
| (b) charms | lorica.txt, lorica_patricius.txt | la.wikisource.org "Lorica" (Laidcenn, 7th c., Bibliotheca Augustana) and "Lorica (Patricius)" (Latin rendering of St Patrick's Breastplate, 1852 ed.) | PD |
| (b) charms, not used | charms_merseburg.txt | de.wikisource.org "Merseburger Zaubersprüche" | scribal lines with glued words; excluded |
| (b) charms, not used | charm_nine_herbs.txt | en.wikisource.org "Nigon Wyrta Galdor" | page holds links only, no Old English text; excluded |
| (c) hymns | hym_amb_I..XII.txt (hym_ambrose_idx.txt is the index) | la.wikisource.org "Hymni (Ambrosius)/Hymnus I-XII" | PD |
| (c) hymns | hym_notker.txt | la.wikisource.org "Sequentiae (Notkerus Balbulus)" (9th c., Migne PL 131) | PD |
| (c) hymns | hym_hildegard.txt | la.wikisource.org "Hymni (Hildegardis)" (12th c., Analecta hymnica L) | PD |
| (c) hymns | hym_stabat.txt | la.wikisource.org "Stabat Mater (Blume atque Bannister)" (Analecta hymnica) | PD |
| (c) hymns | ll_hymni.html | https://www.thelatinlibrary.com/hymni.html (Latin Library; no explicit licence stated, texts are old editions/PD works). The page also holds an English lullaby refrain (by, lully), so a Latin-only `hymns_core` set without this page is the primary hymn control | PD works, site licence not stated |
| (c) not used | hym_sequentiae.txt | la.wikisource.org "Sequentiae" (index) | index only |
| (d) psalms | psalms_index.txt | la.wikisource.org "Vulgata Clementina/Liber Psalmorum" (Clementine Vulgate, 1592) | PD |
| (e) Nahuatl song | none | Skipped: no verifiable public-domain transcription of the Cantares Mexicanos was retrieved. data15/raw/bible_nahuatl is a Bible translation, not song text, and was not used. |
| index pages | medieval_index.html, ll_carm.bur.html, ll_miscmed.html, ll_psalms_try.html, t_*.html | Latin Library, fetched to look for litanies/charms/hymns; not used in any test |

Text extent after cleaning (tokens): litany_all 3,773; litany_early 1,710; charms 1,186; hymns_core 8,374; hymns 9,961; psalms 30,313.
