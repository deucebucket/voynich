# d_rum_rotunda sources (data collection only; PARTIAL, 36 verified, 5 manuscripts)

Exemplar manuscripts (all crops looked at; contact sheet checked):
- Trinity College Cambridge R.15.21 (Foxton, Liber Cosmographiae), 11 crops, all f. 30r. Date "Cent xv (1408)" from James catalogue (medium: catalogue date, colophon f.77a only records the donation). Manifest licence field CC BY-NC 4.0.
- Porrentruy, Bibl. cantonale jurassienne Ms. 11 (Cassianus), 10 crops, ff. 38r-188r. 1425, internal date (note beside colophon f. 284v: 1623 - 1425 = 208). e-codices manifest licence CC BY-NC 4.0.
- Geneve, Bibl. de Geneve Ms. lat. 54 (Sallust), 4 crops, ff. 18r-58r. "around 1420" (catalogue estimate, medium). CC BY-NC 4.0.
- Penn LJS 267 (OPenn), 1 crop, f. 28r (TEI surface label; labels may run one image off). "1409 (f. 71r)". OPenn text: "free of known copyright restrictions and in the public domain".

Method: seeds found by eye, then OpenCV template matching of seed crops over whole pages (scripts kept in scratchpad, not repo), every candidate sheet looked at, only clear signs kept (z/4-shaped r with tail after o/a/e). Plain r rotunda (z shape, no tail) and -bus/-que signs rejected.

Examined, no or unclear exemplars: e-codices csg 0695 (1354; flourished cursive, unclear), ubb A II 3 (1401; cursive, unclear), kbt y059 (1390/91; textualis, template run found no -rum signs), ubb B I 1 (1445 Bible; none seen), csg 0328/0710/0734 (cursive paper; template matches were noise), OPenn LJS 56 (1420 Padua; logic text, none clear), LJS 16/60 (dates ok, not examined).
Leads not yet used: e-codices dated list built by crawl (mf_old.json in scratchpad): csg 0694/0776/0688/0891/0813, fcc 0026/0062, zhl 0019, mvs RCap-0243 (Bible 1440), bbb 0218 (1371), bcuf L0037 (1447, date >1450 limit? 1447 ok), vad 0298; OPenn LJS 16 (ca. 1400), LJS 60 (1440-50).
Dead ends: HF CATMuS dataset-server search returned HTTP 500; curl without the polite User-Agent was connection-reset by e-codices.
Notes: e-codices/OPenn/Trinity were fetched with 1 req/s throttle via the lib.

Round 2 additions: Sion/Sitten, Mediatheque Valais RCap 243 (Latin Bible, 1440 catalogue date, Canton Fribourg probably; CC BY-NC 4.0), 10 crops, ff. 62r-374r (seed "litterarum" f. 152r, then template matching over 8 pages).
Round 2 examined, template-match sheets all noise (no -rum sign in these hands/pages): e-codices fcc 0062, fcc 0026, bcuf L0037, csg 0813, csg 0328, csg 0710, csg 0734; OPenn LJS 16 (French, full forms); csg 0891 and csg 0694 looked at by eye, none clear.
Trinity James catalogue search (POST /Search/GetResults) returned an error without a form token, so no second Trinity/English manuscript was found.
Still missing: second English, Italian beyond LJS 267 (1 crop), Bohemian/German beyond Porrentruy.
