#!/usr/bin/env python3
"""Round 101: build the notarial_signs_1350_1450 Symbol Lab set (index.json + symbollab_set.json).

All facts (date, place, notary, shelfmark, licence) are copied from the holding library's IIIF metadata
(Heidelberg UB, Urk. Barth) or from the Wikimedia Commons file description; nothing is inferred.
Usage: python3 -I 1013d_notarial_build.py <repo root> <cut_qa.json>"""
import sys, json, pathlib

root, qa_p = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
d = root / "data101" / "notarial_signs_1350_1450"
qa = json.loads(qa_p.read_text())
HD_LIC = "Public Domain Mark 1.0 (Universitätsbibliothek Heidelberg IIIF manifest licence; medieval original)"
VER = ("tracing checked by eye against the photograph on a check tile (photo crop beside the SVG rasterised back); "
       "date/place/notary copied from the source metadata, not re-read from the charter")
S = [
    dict(id="notarial_heidelberg_barth25_1351", notary=None, date=(1351, 1351), date_txt="1351 November 13",
         place="Koblenz", shelf="Heidelberg, Universitätsbibliothek, Urk. Barth 25",
         url="https://doi.org/10.11588/diglit.11668", lic=HD_LIC,
         note="Heidelberg metadata names 'Clemens VI., Papst' as author (the document's issuer); the notary is not named in the metadata",
         src="Heidelberg UB IIIF manifest https://digi.ub.uni-heidelberg.de/diglit/iiif/barth25/manifest.json"),
    dict(id="notarial_heidelberg_barth42_1395", notary=None, date=(1395, 1395), date_txt="1395 Februar 13",
         place="Worms, Stift St. Martin", shelf="Heidelberg, Universitätsbibliothek, Urk. Barth 42",
         url="https://doi.org/10.11588/diglit.11685", lic=HD_LIC,
         note="Heidelberg metadata names 'Detmar von Langenbeke' as author; his role (notary or party) is not stated, so no notary name is given",
         src="Heidelberg UB IIIF manifest https://digi.ub.uni-heidelberg.de/diglit/iiif/barth42/manifest.json"),
    dict(id="notarial_heidelberg_barth56_1402", notary=None, date=(1402, 1402), date_txt="1402 März 31",
         place="Heidelberg", shelf="Heidelberg, Universitätsbibliothek, Urk. Barth 56",
         url="https://doi.org/10.11588/diglit.11699", lic=HD_LIC,
         note="Heidelberg metadata names 'Friedrich Epping' as author; his role is not stated, so no notary name is given",
         src="Heidelberg UB IIIF manifest https://digi.ub.uni-heidelberg.de/diglit/iiif/barth56/manifest.json"),
    dict(id="notarial_heidelberg_barth58_1404_wild", notary="Bechthold Wild (Tübingen)", date=(1404, 1404),
         date_txt="1404 September 27", place="Tübingen", shelf="Heidelberg, Universitätsbibliothek, Urk. Barth 58",
         url="https://doi.org/10.11588/diglit.11701", lic=HD_LIC,
         note=("notary named in the Wikimedia Commons file 'Notar Bechthold Wild von Tübingen bestätigt am 27. September 1404 ...' "
               "(description: 'Notariatsinstrument: Nikolaus Last, Propst von St. Stefan in Konstanz ...'); Heidelberg metadata "
               "authors: 'Nikolaus Last; Bechthold Wild'"),
         src="Heidelberg UB IIIF manifest https://digi.ub.uni-heidelberg.de/diglit/iiif/barth58/manifest.json"),
    dict(id="notarial_heidelberg_barth84_1440", notary=None, date=(1440, 1440), date_txt="1440 Oktober 10",
         place="Konstanz", shelf="Heidelberg, Universitätsbibliothek, Urk. Barth 84",
         url="https://doi.org/10.11588/diglit.11755", lic=HD_LIC, note="no author/notary in the Heidelberg metadata",
         src="Heidelberg UB IIIF manifest https://digi.ub.uni-heidelberg.de/diglit/iiif/barth84/manifest.json"),
    dict(id="notarial_braunschweig_gerwin_hameln_1445", notary="Gherwinus de Hameln (Gerwin von Hameln)", date=(1445, 1445),
         date_txt="1445-03-05", place="Braunschweig", shelf="Stadtarchiv Braunschweig, 2 A III 7 42 (per Commons file title)",
         url="https://commons.wikimedia.org/wiki/File:Gerwin_von_Hameln_2_A_III_7_42_(Stadtarchiv_Braunschweig)_(2).JPG",
         lic="public domain (Wikimedia Commons: PD-old-100 / Public Domain Mark; credit Stadtarchiv Braunschweig)",
         note="Commons: 'Instrument of civil law notary Gherwinus de Hameln from Braunschweig, Germany. Dating 5 March 1445.' A cropped "
              "version of the same sign: File:Notariatssignet Gerwins von Hameln von 1445 - Stadtarchiv Braunschweig.png",
         src="Wikimedia Commons file description"),
    dict(id="notarial_speyer_selbach_1442", notary="Johannes Selbach", date=(1442, 1442), date_txt="1442-11-26",
         place="Speyer (Stadtarchiv Speyer)", shelf="Stadtarchiv Speyer; monasterium.net record DE-StaASpeyer/1Uchron/106 (per Commons source field)",
         url="https://commons.wikimedia.org/wiki/File:Speyer_notariatsinstrument_selbach.jpg",
         lic="public domain (Wikimedia Commons: PD-Art (PD-old-100); source monasterium.net DE-StaASpeyer/1Uchron/106)",
         note="Commons: 'Notariatsinstrument des Johannes Selbach, Stadtarchiv Speyer'; the name 'Johannes Selbach' is written in the "
              "sign's scroll. Faint lower flourish only partly traced; two small fragments of the neighbouring initial remain at the right edge",
         src="Wikimedia Commons file description"),
    dict(id="notarial_kritzelmor_1436", notary="Johann Kritzelmor aus Kulmbach", date=(1436, 1436), date_txt="1436-09-29",
         place=None, shelf="monasterium.net DE-StAN, fonds hlgeistspital, charter 200 (per Commons source field)",
         url="https://commons.wikimedia.org/wiki/File:Kriczelmoer.jpg",
         lic="public domain (Wikimedia Commons: PD-old-100 / Public Domain Mark; source monasterium.net DE-StAN/hlgeistspital/200)",
         note="Commons: 'Notariatsinstrument des Johann Kritzelmor aus Kulmbach'; the scroll in the sign reads 'Joh. kritzelmor'. "
              "Faint long lower flourishes only partly traced",
         src="Wikimedia Commons file description"),
]
items, idx = [], []
for s in S:
    q = qa[s["id"]]
    ds, de = s["date"]
    it = {
        "id": s["id"],
        "name": "Notarial sign" + (f" of {s['notary']}" if s["notary"] else "") + f", {s['date_txt']}",
        "svg_path": f"svg/{s['id']}.svg",
        "meaning": None,
        "date": f"{s['date_txt']} (date of the notarial instrument)",
        "source": s["url"],
        "citation": f"Notarial instrument, {s['shelf']}; {s['place'] + ', ' if s['place'] else ''}{s['date_txt']}; signum notarii",
        "url": s["url"],
        "date_start": ds,
        "date_end": de,
        "date_basis": "date of the notarial instrument (document date in the holding institution's metadata / Commons description)",
        "date_confidence": "high",
        "date_source": s["src"],
        "pre1450": "yes" if ds < 1450 else "no",
        "licence": s["lic"],
        "produced": "traced by agent from scan: photograph crop, background-normalised threshold, OpenCV contours + approxPolyDP",
        "verified": True,
        "verified_note": VER,
        "meaning_source": None,
        "tags": ["notarial sign", "signum notarii"],
        "flags": (["notary_not_named_in_source"] if not s["notary"] else []) + (["partial_trace_faint_strokes"] if "partly traced" in s["note"] else []),
    }
    items.append(it)
    idx.append(dict(it, notary=s["notary"], place=s["place"], shelfmark=s["shelf"], source_note=s["note"],
                    crop_file=q["file"], crop_box_px=q["box"], threshold=q["threshold"], svg_bytes=q["svg_bytes"]))
setobj = {"set_id": "notarial_signs_1350_1450", "name": "Notarial signs from dated instruments, 1350-1450",
          "description": (f"{len(items)} signa notarii traced from photographs of dated 14th-15th c. notarial instruments "
                          "(Heidelberg UB Urk. Barth, Public Domain Mark; Wikimedia Commons public-domain files). Notary named "
                          "only where the source names him."),
          "items": items}
(d / "symbollab_set.json").write_text(json.dumps(setobj, ensure_ascii=False, indent=1) + "\n")
(d / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1) + "\n")
print(len(items))
