"""Manuscriptorium OAI-PMH (EDM) harvester, resumable, capped pages per run.
Usage: python3 scripts_library/dach_manuscriptorium.py [max_pages]"""
import sys, json, pathlib, re, urllib.parse
import xml.etree.ElementTree as ET
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library/_cache/dach/manuscriptorium"; C.mkdir(parents=True, exist_ok=True)
B = "https://oai.manuscriptorium.com/"
cap = int(sys.argv[1]) if len(sys.argv) > 1 else 300
st = C / "state.json"
state = json.loads(st.read_text()) if st.exists() else {"token": None, "page": 0}
N = {"o": "http://www.openarchives.org/OAI/2.0/", "edm": "http://www.europeana.eu/schemas/edm/",
     "dc": "http://purl.org/dc/elements/1.1/", "dcterms": "http://purl.org/dc/terms/",
     "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#"}
out = open(C / "records.jsonl", "a", encoding="utf-8")
for _ in range(cap):
    url = B + ("?verb=ListRecords&resumptionToken=" + urllib.parse.quote(state["token"]) if state["token"]
               else "?verb=ListRecords&metadataPrefix=edm&set=class:digitized")
    try: t = liblib.get(url, timeout=120)
    except Exception as e: print("ERR", e, flush=True); break
    root = ET.fromstring(t.encode())
    for r in root.iter("{%s}record" % N["o"]):
        h = r.find("o:header", N)
        d = {"pid": h.findtext("o:identifier", namespaces=N), "sets": [s.text for s in h.findall("o:setSpec", N)]}
        cho = r.find(".//edm:ProvidedCHO", N)
        if cho is None: continue
        for e in cho:
            k = e.tag.split("}")[1]; d.setdefault(k, []).append((e.text or "").strip())
        wr = r.find(".//edm:WebResource", N)
        if wr is not None:
            rt = wr.find("edm:rights", N)
            d["rights"] = rt.get("{%s}resource" % N["rdf"]) if rt is not None else None
            d["ref"] = (wr.find("dcterms:isReferencedBy", N).get("{%s}resource" % N["rdf"])
                        if wr.find("dcterms:isReferencedBy", N) is not None else None)
        ag = r.find(".//edm:dataProvider", N)
        d["provider"] = ag.text if ag is not None else None
        out.write(json.dumps(d, ensure_ascii=False) + "\n")
    out.flush()
    tok = root.find(".//o:resumptionToken", N)
    state["page"] += 1
    state["token"] = tok.text if tok is not None and tok.text else None
    st.write_text(json.dumps(state))
    if state["page"] % 25 == 0: print("page", state["page"], flush=True)
    if not state["token"]: print("done"); break
