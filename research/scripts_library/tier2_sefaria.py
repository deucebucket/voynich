"""Sefaria-Export (public GCS bucket; per-version licence in JSON) -> medieval Hebrew / Judaeo-Arabic corpora."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
OK = {"Public Domain", "CC0", "CC-BY", "CC-BY-SA", "CC-BY-NC"}
CORPORA = {
 "sefaria_rishonim_thought_he": (["Jewish Thought", "Rishonim"], None, "Medieval Jewish thought (Rishonim): Kuzari, Duties of the Heart, Guide etc. (Hebrew/Judaeo-Arabic versions)", "11th-15th c.", "philosophy/theology"),
 "sefaria_rishonim_halakhah_he": (["Halakhah", "Rishonim"], None, "Medieval halakhic works (Rishonim)", "11th-15th c.", "law, custumals"),
 "sefaria_rishonim_responsa_he": (["Responsa", "Rishonim"], None, "Medieval responsa (Rishonim)", "11th-15th c.", "legal letters (responsa)"),
 "sefaria_rishonim_musar_he": (["Musar", "Rishonim"], None, "Medieval ethical literature (Rishonim)", "11th-15th c.", "ethics"),
 "sefaria_zohar_he": (["Kabbalah", "Zohar"], None, "Zohar and Zohar-related texts", "13th c. (Moses de Leon) onwards", "kabbalah"),
 "sefaria_mishneh_torah_he": (["Halakhah", "Mishneh Torah"], "Wikisource Mishneh Torah", "Maimonides, Mishneh Torah (c.1180), main text", "c.1170-1180", "law code"),
}
def flat(x, out):
    if isinstance(x, str):
        t = re.sub(r"<[^>]+>", "", x).strip()
        if t: out.append(t)
    elif isinstance(x, list):
        for y in x: flat(y, out)
    elif isinstance(x, dict):
        for k, y in x.items(): flat(y, out)
def run():
    bk = T.CACHE / "sefaria_books.json"
    if not bk.exists(): bk.write_text(liblib.get("https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json", timeout=300))
    books = json.loads(bk.read_text())["books"]
    for name, (pref, vtitle, title, dr, genre) in CORPORA.items():
        d = T.corpus_dir(name)
        if (d / "STATS.json").exists(): continue
        sel = [x for x in books if x["categories"][:len(pref)] == pref and x["language"] == "Hebrew" and x["versionTitle"] != "merged"
               and (vtitle is None or x["versionTitle"] == vtitle) and (name != "sefaria_mishneh_torah_he" or len(x["categories"]) == 3)]
        toks = 0; rows = []; lic = {}; n = 0
        for x in sel:
            try: j = liblib.get_json(x["json_url"], timeout=180)
            except Exception as e: print("ERR", x["title"], e); continue
            L = j.get("license")
            if L not in OK: continue
            out = []; flat(j.get("text"), out)
            if not out: continue
            fn = liblib.slug(x["title"] + "__" + x["versionTitle"], 120) + ".txt"
            (d / fn).write_text("\n".join(out) + "\n")
            c = sum(T.count_tokens(o) for o in out); toks += c; n += 1; lic[L] = lic.get(L, 0) + 1
            rows.append(dict(title=x["title"], version=x["versionTitle"], actual_language=j.get("actualLanguage"), licence=L,
                             source=j.get("versionSource"), tokens=c, file=fn, categories=x["categories"]))
        if not n: print("EMPTY", name); continue
        T.register(name, title=f"Sefaria export: {title}", source_url="https://github.com/Sefaria/Sefaria-Export (bucket gs://sefaria-export, JSON per version)",
                   licence="per text: " + ", ".join(f"{k} ({v})" for k, v in lic.items()),
                   licence_text="Each Sefaria text carries its own licence in the JSON 'license' field (Public Domain, CC0, CC-BY, CC-BY-SA, CC-BY-NC). Only versions with a stated licence in that set were kept; per-file licence is in ROWS.json.",
                   language="Hebrew (some Judaeo-Arabic in Hebrew script)", date_range=dr, tokens=toks, documents=n,
                   line_status="NOT manuscript lines: one line per Sefaria segment (verse/paragraph); edition text",
                   word_spacing="normalised edition text (HTML stripped; nikud present in some versions)", formats="txt (flattened from Sefaria JSON)",
                   notes="Edition (printed/online) texts, not diplomatic MS transcriptions.", needs="t2_nonlatin", genre=genre,
                   transcription_source="Sefaria / contributing edition (see ROWS.json source)", access_method="download (public GCS bucket)", rows=rows)
if __name__ == "__main__": run()
