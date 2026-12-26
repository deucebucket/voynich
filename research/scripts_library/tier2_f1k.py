"""First1KGreek (OpenGreekAndLatin): medical/scientific Greek texts (TEI)."""
import sys, re, json, pathlib, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
REPO = "OpenGreekAndLatin/First1KGreek"
SETS = {
 "first1kgreek_galen": (["tlg0057"], "Galen (Kuhn edition, Graeco-Arabic digital corpus)", "2nd c. CE text", "t2_herbal,t2_nonlatin", "medicine"),
 "first1kgreek_dioscorides_ptolemy": (["tlg0656", "tlg0363"], "Dioscorides De materia medica (Wellmann) and Ptolemy Almagest/Syntaxis (Heiberg)", "1st-2nd c. CE texts", "t2_herbal,t2_nonlatin,b_jupiter", "materia medica; astronomy"),
 "first1kgreek_hippocratic": (["tlg0627", "tlg0530"], "Hippocratic corpus (Littre ed.) and pseudo-Galen", "5th c. BCE - 2nd c. CE texts", "t2_nonlatin", "medicine"),
}
def run():
    tree = json.loads(subprocess.run(["gh", "api", f"repos/{REPO}/git/trees/HEAD?recursive=1"], capture_output=True, text=True).stdout)["tree"]
    for name, (auths, title, dr, needs, genre) in SETS.items():
        d = T.corpus_dir(name)
        if (d / "STATS.json").exists(): continue
        fs = [x for x in tree if x["path"].startswith("data/") and x["path"].endswith(".xml") and "grc" in x["path"] and x["path"].split("/")[1] in auths and "__cts__" not in x["path"]]
        toks = 0; rows = []
        for x in fs:
            fn = x["path"].split("/")[-1]; f = d / fn
            if not f.exists():
                try: f.write_text(liblib.get(f"https://raw.githubusercontent.com/{REPO}/master/{x['path']}", timeout=300))
                except Exception as e: print("ERR", fn, e); continue
            t = f.read_text()
            b = t[t.find("<body"):] if "<body" in t else t
            c = T.count_tokens(re.sub(r"<[^>]+>", " ", b)); toks += c
            ti = re.search(r"<title[^>]*>(.*?)</title>", t, re.S)
            rows.append(dict(file=fn, tokens=c, title=re.sub(r"\s+", " ", ti.group(1))[:100] if ti else "", urn=x["path"].split("/")[1] + "." + x["path"].split("/")[2]))
        T.register(name, title=f"First1KGreek: {title}", source_url="https://github.com/OpenGreekAndLatin/First1KGreek", licence="CC BY-SA 4.0 (Open Greek and Latin; see repo README/LICENSE)",
                   licence_text="First1KGreek TEI texts are distributed under CC BY-SA 4.0 by the Open Greek and Latin project; confirm in the upstream repository README before redistribution.",
                   language="Ancient Greek", date_range=dr, tokens=toks, documents=len(rows), line_status="NOT manuscript lines: TEI edition structure (book/chapter/section)",
                   word_spacing="normalised critical-edition text", formats="TEI XML (EpiDoc/CTS)", notes="Ancient texts transmitted in medieval manuscripts; period tag 'early'.",
                   needs=needs, genre=genre, transcription_source="Open Greek and Latin / Perseus", access_method="download (GitHub raw)", rows=rows)
if __name__ == "__main__": run()
