"""Wikisource (MediaWiki API, CC BY-SA 4.0 texts): Latin Macer Floridus 'De viribus herbarum', Carmina Burana pages, Cennini Libro dell'arte (it)."""
import sys, re, json, pathlib, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
liblib.MIN_GAP = 3.0
SETS = {
 "wikisource_la_macer_floridus": ("la", ["De viribus herbarum"], False, "Macer Floridus, De viribus herbarum (Latin Wikisource)", "Latin", "c.1070-1112 (Odo of Meung)", "t2_herbal,t2_verse", "herbal in hexameter verse"),
 "wikisource_la_carmina_burana": ("la", ["Carmina Burana"], True, "Carmina Burana pages (Latin Wikisource)", "Latin", "c.1230 (Clm 4660)", "t2_verse", "goliardic verse"),
 "wikisource_it_cennini_libro_dellarte": ("it", ["Il libro dell'arte"], True, "Cennino Cennini, Il libro dell'arte (Italian Wikisource)", "Italian", "c.1400", "t2_recipe", "craft handbook with recipes"),
}
def api(lang, **p):
    return liblib.get_json(f"https://{lang}.wikisource.org/w/api.php?" + urllib.parse.urlencode({**p, "format": "json"}))
def run():
    for name, (lang, titles, prefix, title, language, dr, needs, genre) in SETS.items():
        d = T.corpus_dir(name)
        if (d / "STATS.json").exists(): continue
        pages = list(titles)
        if prefix:
            pages = [x["title"] for x in api(lang, action="query", list="allpages", apprefix=titles[0], aplimit=500)["query"]["allpages"]]
        toks = 0; rows = []
        for t in pages:
            try: raw = liblib.get(f"https://{lang}.wikisource.org/w/index.php?" + urllib.parse.urlencode({"title": t, "action": "raw"}), timeout=120)
            except Exception as e: print("ERR", t, e); continue
            fn = liblib.slug(t, 100) + ".txt"; (d / fn).write_text(raw)
            c = T.count_tokens(raw); toks += c
            rows.append(dict(page=t, url=f"https://{lang}.wikisource.org/wiki/" + urllib.parse.quote(t.replace(" ", "_")), tokens=c, file=fn))
        if not rows: continue
        T.register(name, title=title, source_url=f"https://{lang}.wikisource.org (MediaWiki API, action=raw)", licence="CC BY-SA 4.0 (Wikisource; underlying edition public domain)",
                   licence_text="Wikisource text is available under CC BY-SA 4.0 (see each page history for contributors); the transcribed editions are in the public domain. Raw wikitext retained.",
                   language=language, date_range=dr, tokens=toks, documents=len(rows), line_status="wikitext verse/prose lines of the transcribed edition (verse lines kept); not manuscript lines",
                   word_spacing="edition spelling as transcribed by volunteers", formats="txt (wikitext)", notes="Volunteer transcription of a printed edition.", needs=needs, genre=genre,
                   transcription_source="Wikisource volunteers", access_method="REST (MediaWiki API)", rows=rows)
if __name__ == "__main__": run()
