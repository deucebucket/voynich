"""EEBO-TCP (Text Creation Partnership, CC0 'Free' status texts): incunabula to 1500, and 1501-1550 technical (medical/herbal/almanac)."""
import sys, re, csv, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
def run():
    f = T.CACHE / "TCP.csv"
    if not f.exists(): f.write_text(liblib.get("https://raw.githubusercontent.com/textcreationpartnership/Texts/master/TCP.csv", timeout=600))
    rows = list(csv.DictReader(open(f)))
    def yr(x):
        m = re.search(r"\d{4}", x["Date"]); return int(m.group()) if m else None
    kw = re.compile(r"herbal|herbe|leech|medic|physic|almanac|prognostic|pronostic|kalend|calend|cooker|cokery|receipt|recipe|surgery|astrolab|urine|bloodlet|regiment|secrets|distyllacyon|health", re.I)
    sets = {
     "tcp_eebo_incunabula_to1500": ([x for x in rows if yr(x) and yr(x) <= 1500 and x["Status"] == "Free"], "EEBO-TCP Free texts printed up to 1500 (Caxton, de Worde, Pynson etc.; mostly Middle English works composed 1300-1490)", "to 1500 print date; text composition 14th-15th c.", "t2_verse,t2_herbal,t2_recipe"),
     "tcp_eebo_technical_1501_1550": ([x for x in rows if yr(x) and 1500 < yr(x) <= 1550 and kw.search(x["Title"]) and x["Status"] == "Free"], "EEBO-TCP Free medical / herbal / almanac / prognostication texts printed 1501-1550", "1501-1550 print date (reference only)", "t2_herbal,t2_recipe,t2_table,ref_printed"),
    }
    for name, (sel, title, dr, needs) in sets.items():
        d = T.corpus_dir(name)
        if (d / "STATS.json").exists(): continue
        toks = 0; out = []; lb = 0
        for x in sel:
            i = x["TCP"]; p = d / f"{i}.xml"
            if not p.exists():
                try: p.write_text(liblib.get(f"https://raw.githubusercontent.com/textcreationpartnership/{i}/master/{i}.xml", timeout=300))
                except Exception as e: print("ERR", i, e); continue
            t = p.read_text(); b = t[t.find("<body"):] if "<body" in t else t
            n_lb = len(re.findall(r"<lb\b", b)); lb += n_lb
            c = T.count_tokens(re.sub(r"<[^>]+>", " ", b)); toks += c
            out.append(dict(id=i, stc=x["STC"], author=x["Author"], print_date=x["Date"], title=x["Title"][:200], pages=x["Pages"], tokens=c, lb_tags=n_lb, file=f"{i}.xml", url=f"https://github.com/textcreationpartnership/{i}"))
        T.register(name, title=title, source_url="https://github.com/textcreationpartnership (index: Texts/TCP.csv)", licence="CC0 1.0 (EEBO-TCP Phase I/II 'Free' status)",
                   licence_text="TCP texts are released CC0 1.0 Universal (see Texts/LICENSE and the availability statement in each file). Only status 'Free' texts were fetched.",
                   language="Middle/Early Modern English (some Latin, French)", date_range=dr, tokens=toks, documents=len(out),
                   line_status=f"PRESERVED as printed-line <lb/> tags and <pb/> page breaks ({lb} lb tags); printed lines, not manuscript lines", word_spacing="transcribed from early printed type; spelling original, long-s and abbreviations expanded/normalised per TCP guidelines",
                   formats="TEI P5 XML", notes="Printed incunabula/early books, not manuscripts; useful for line-bounded early vernacular technical prose and verse.",
                   needs=needs, genre="mixed", transcription_source="EEBO-TCP", access_method="download (GitHub raw per text)", rows=out)
if __name__ == "__main__": run()
