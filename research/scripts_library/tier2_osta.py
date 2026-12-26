"""OSTA (Old Spanish Textual Archive, hispanicseminary/OSTA): semi-paleographic transcriptions of Old Spanish manuscripts."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
REPO = "hispanicseminary/OSTA"
def yr(s):
    m = re.findall(r"\b(1[0-9]{3}|[89][0-9]{2})\b", s or ""); return int(m[0]) if m else None
def run():
    cod = T.read_xlsx(T.CACHE / "osta_codices.xlsx") if (T.CACHE / "osta_codices.xlsx").exists() else None
    if cod is None:
        b = liblib.get(f"https://raw.githubusercontent.com/{REPO}/main/tables/tabla-codices.xlsx", binary=True)
        (T.CACHE / "osta_codices.xlsx").write_bytes(b)
        b = liblib.get(f"https://raw.githubusercontent.com/{REPO}/main/tables/tabla-obras.xlsx", binary=True)
        (T.CACHE / "osta_obras.xlsx").write_bytes(b)
        cod = T.read_xlsx(T.CACHE / "osta_codices.xlsx")
    h = cod[0]; ix = {k: i for i, k in enumerate(h)}
    groups = {"osta_manuscripts_to1450": [], "osta_manuscripts_1451_1500": []}
    for r in cod[1:]:
        r += [""] * (len(h) - len(r))
        if r[ix["formato"]] != "manuscrito": continue
        a, b = yr(r[ix["SPDT-inicio"]]), yr(r[ix["SPDT-fin"]])
        end = b or a
        if end is None: continue
        g = "osta_manuscripts_to1450" if end <= 1450 else ("osta_manuscripts_1451_1500" if (a or end) <= 1500 else None)
        if g: groups[g].append((r, a, b))
    for g, lst in groups.items():
        d = T.corpus_dir(g); tx = T.corpus_dir(g) / "transcriptions"; tx.mkdir(exist_ok=True)
        toks = 0; rows = []; n = 0
        for r, a, b in lst:
            ab = r[ix["Abreviatura HSMS"]]
            f = tx / ("TEXT." + ab.replace(" ", "_").replace(",", "") + ".txt")
            if not f.exists():
                try: t = liblib.get(f"https://raw.githubusercontent.com/{REPO}/main/transcriptions/TEXT.{__import__("urllib.parse").parse.quote(ab)}.txt", timeout=180)
                except Exception as e: print("ERR", ab, e); continue
                f.write_text(t)
            t = f.read_text(); c = T.count_tokens(t); toks += c; n += 1
            rows.append(dict(id=r[ix["HSMS ID"]], abbr=ab, library=r[ix["Biblioteca"]], shelfmark=r[ix["Signatura"]],
                             date_start=a, date_end=b, date_raw=f"{r[ix['SPDT-inicio']]} / {r[ix['SPDT-fin']]}", place=r[ix["Lugar específico de producción"]],
                             folios=r[ix["número folios"]], facsimile=r[ix["facsímildigital"]], philobiblon=r[ix["PhiloBiblonlink"]],
                             tokens=c, file="transcriptions/" + f.name))
        (d / "tabla-codices.xlsx").write_bytes((T.CACHE / "osta_codices.xlsx").read_bytes())
        (d / "tabla-obras.xlsx").write_bytes((T.CACHE / "osta_obras.xlsx").read_bytes())
        T.register(g, title=f"OSTA Old Spanish Textual Archive: manuscripts ({'<=1450' if 'to1450' in g else '1451-1500'})",
                   source_url="https://github.com/hispanicseminary/OSTA", licence="CC BY-NC-SA 4.0",
                   licence_text="CC BY-NC-SA 4.0 (LICENSE.md in the repository). Non-commercial research use with attribution and share-alike. Cite: OSTA, Hispanic Seminary of Medieval Studies, DOI 10.5281/zenodo.18931375.",
                   language="Old Spanish (Castilian); some Latin, Catalan, Leonese", date_range="SPDT production dates 1223-1450" if "to1450" in g else "1451-1500",
                   tokens=toks, documents=n, line_status="PRESERVED: semi-paleographic; folio, column and manuscript line numbers marked; abbreviations partly kept",
                   word_spacing="as in transcription (manuscript word-division, semi-paleographic)", formats="txt (one file per codex), xlsx metadata",
                   notes="Codex-level metadata in tabla-codices.xlsx; work-level in tabla-obras.xlsx. Verticalized lemmatised versions not downloaded (size).",
                   needs="t2_nonlatin,t2_verse,t2_inventory", genre="mixed (law, chronicle, medicine, verse, documents)", transcription_source="OSTA/HSMS semi-paleographic transcriptions",
                   access_method="download (GitHub raw)", rows=rows)
if __name__ == "__main__":
    run()
