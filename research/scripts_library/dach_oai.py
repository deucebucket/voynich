"""Generic OAI-PMH oai_dc harvester for DACH sources (e-rara, e-manuscripta, SBB). Resumable by page cache.
Usage: python3 scripts_library/dach_oai.py [key ...]"""
import sys, json, pathlib, re, urllib.parse, html
import xml.etree.ElementTree as ET
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library/_cache/dach/oai"; C.mkdir(parents=True, exist_ok=True)
SRC = {
 "erara_ch15": ("https://www.e-rara.ch/oai", "ch15"),
 "erara_alch": ("https://www.e-rara.ch/oai", "alch"),
 "erara_stibi": ("https://www.e-rara.ch/oai", "stibi"),
 "emanus_rezepte": ("https://www.e-manuscripta.ch/oai/", "rezepte"),
 "emanus_chroniken": ("https://www.e-manuscripta.ch/oai/", "chroniken"),
 "emanus_kataloge": ("https://www.e-manuscripta.ch/oai/", "kataloge"),
 "emanus_genealogie": ("https://www.e-manuscripta.ch/oai/", "genealogie"),
 "emanus_texte": ("https://www.e-manuscripta.ch/oai/", "texte"),
 "emanus_bes": ("https://www.e-manuscripta.ch/oai/", "bes"),
 "emanus_sbs": ("https://www.e-manuscripta.ch/oai/", "sbs"),
 "emanus_kbv": ("https://www.e-manuscripta.ch/oai/", "kbv"),
 "emanus_zbs": ("https://www.e-manuscripta.ch/oai/", "zbs"),
 "emanus_emanusbau": ("https://www.e-manuscripta.ch/oai/", "emanusbau"),
 "emanus_zuz": ("https://www.e-manuscripta.ch/oai/", "emanuszuz"),
 "sbb_handschriften": ("https://digital.staatsbibliothek-berlin.de/oai", "handschriften"),
 "sbb_tabellen": ("https://digital.staatsbibliothek-berlin.de/oai", "tabellen"),
 "sbb_einblatt": ("https://digital.staatsbibliothek-berlin.de/oai", "einblattdrucke"),
}
NS = {"o": "http://www.openarchives.org/OAI/2.0/", "dc": "http://purl.org/dc/elements/1.1/"}
def parse(t):
    root = ET.fromstring(t.encode("utf-8") if isinstance(t, str) else t)
    recs = []
    for r in root.iter("{%s}record" % NS["o"]):
        h = r.find("o:header", NS)
        if h is None or h.get("status") == "deleted": continue
        d = {"oai_id": h.findtext("o:identifier", namespaces=NS), "sets": [s.text for s in h.findall("o:setSpec", NS)]}
        md = r.find("o:metadata", NS)
        if md is not None:
            for e in md.iter():
                if e.tag.startswith("{%s}" % NS["dc"]):
                    d.setdefault(e.tag.split("}")[1], []).append((e.text or "").strip())
        recs.append(d)
    tok = root.find(".//o:resumptionToken", NS)
    return recs, (tok.text if tok is not None and tok.text else None)
def harvest(key):
    base, s = SRC[key]; out = C / f"{key}.jsonl"; state = C / f"{key}.state"
    if state.read_text() == "done" if state.exists() else False: print(key, "cached"); return
    recs = []; url = f"{base}?verb=ListRecords&metadataPrefix=oai_dc&set={s}"; n = 0
    while url:
        try: t = liblib.get(url, timeout=120)
        except Exception as e: print("ERR", key, e, flush=True); return
        r, tok = parse(t); recs += r; n += 1
        if n % 20 == 0: print(key, n, len(recs), flush=True)
        url = f"{base}?verb=ListRecords&resumptionToken={urllib.parse.quote(tok)}" if tok else None
    out.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in recs)); state.write_text("done")
    print(key, "records", len(recs), flush=True)
for k in (sys.argv[1:] or SRC): harvest(k)
