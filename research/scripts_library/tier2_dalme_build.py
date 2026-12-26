"""Assemble DALME inventories corpus from the cache written by tier2_dalme.py (one text file per record, raw transcription incl. TEI-like tags, line breaks as in source)."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
C = T.CACHE.parent / "dalme"
def year(r):
    m = re.findall(r"\b(1[0-9]{3})\b", (r.get("full_date") or "") + " " + (r.get("date") or "")); return int(m[0]) if m else None
def run():
    name = "dalme_inventories"; d = T.corpus_dir(name); (d / "records").mkdir(exist_ok=True)
    L = json.loads((C / "list.json").read_text())
    rows = []; toks = 0; nfetched = 0; folios_tr = 0
    for r in L:
        rid = r["id"]; rf = C / f"rec_{rid}.json"
        row = dict(id=rid, name=r["name"], short_name=r.get("short_name"), parent=r.get("parent_name"), date=r.get("date"), full_date=r.get("full_date"), year=year(r), language=r.get("language"),
                   locale=r.get("locale"), record_type=r.get("record_type"), collections=[c["name"] for c in r.get("collections", [])], no_folios=r.get("no_folios"),
                   no_transcriptions=r.get("no_transcriptions"), has_transcriptions=r.get("has_transcriptions"), format=r.get("format_info"), credit=(r.get("get_credit_line") or {}).get("credit_line"),
                   url=f"https://dalme.org/collections/records/{rid}/", tokens=0, file="")
        if rf.exists():
            rec = json.loads(rf.read_text()); parts = []; ntr = 0
            for fo in rec.get("folios", []):
                t = fo.get("transcriptionId")
                tf = C / f"tr_{t}.json" if t else None
                if tf and tf.exists():
                    tr = json.loads(tf.read_text()); txt = tr.get("transcription") or ""
                    parts.append(f"## folio {fo.get('pageName')} | transcriber {tr.get('author')} | version {tr.get('version')}\n{txt}\n"); ntr += 1 if txt.strip() else 0
                elif t:
                    parts.append(f"## folio {fo.get('pageName')} | NOT FETCHED\n")
            if ntr:
                hdr = f"# {r['name']} | {r.get('date')} | {r.get('locale')} | {r.get('language')} | {rid}\n"
                body = hdr + "\n".join(parts); fn = f"records/{rid}.txt"; (d / fn).write_text(body)
                c = T.count_tokens(re.sub(r"<[^>]+>", " ", body)); toks += c; nfetched += 1; folios_tr += ntr
                row.update(tokens=c, file=fn, folios_transcribed=ntr)
        rows.append(row)
    (d / "records.json").write_text(json.dumps(rows, ensure_ascii=False))
    T.register(name, title="DALME public records: household and shop inventories, estate records, tariffs (transcriptions)", source_url="https://dalme.org/api/public/sources/ (catalogue); https://data.dalme.org/transcriptions/ (folio transcriptions)",
               licence="DALME data: Open Data Commons Attribution License v1.0 (https://dalme.org/about/open-access/); documentation CC BY-SA 4.0",
               licence_text="DALME Open Access page: all data available under the Open Data Commons Attribution License v1.0 provided it does not infringe third-party rights; documentation CC BY-SA 4.0. Credit line per record (editor names) is in records.json. Fetched via the public JSON API the DALME website itself uses.",
               language="Latin, Italian, Catalan, Occitan/Old Provencal, French, Hebrew etc.", date_range="13th-16th c. (records dated <= 1460 fetched; per-record dates in records.json)", tokens=toks, documents=nfetched,
               line_status="PRESERVED: transcription kept line-by-line (newline per manuscript line; TEI-like inline tags for abbreviations/deletions/hands)", word_spacing="transcription with expanded abbreviations marked up; manuscript word-division",
               formats="txt per record (records/<id>.txt) + records.json metadata for all public records", notes=f"{len(L)} public records catalogued; {nfetched} with fetched transcriptions ({folios_tr} transcribed folios). Records dated after 1460 were not fetched.",
               needs="t2_inventory,t2_table,c_merchant", genre="inventories, estate and guardianship records, price lists/tariffs, sales", transcription_source="DALME project editors (see credit lines)", access_method="REST (public JSON API)", rows=rows)
if __name__ == "__main__": run()
