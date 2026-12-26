"""Universal Dependencies treebanks of pre-1450 languages -> data_library/texts/ud_<name>/ (conllu as published)."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
# repo -> (language, date_range, genre, needs)
UD = {
 "UD_Old_Church_Slavonic-PROIEL": ("Old Church Slavonic", "9th-11th c. (mss 11th-16th)", "gospels, Suprasliensis, religious", "t2_nonlatin"),
 "UD_Old_East_Slavic-TOROT": ("Old East Slavic", "11th-17th c. (mostly pre-1450)", "chronicles, hagiography, legal", "t2_nonlatin"),
 "UD_Old_East_Slavic-Birchbark": ("Old East Slavic", "11th-15th c.", "birchbark letters (short private documents)", "t2_nonlatin,c_merchant"),
 "UD_Old_East_Slavic-Ruthenian": ("Ruthenian / Old East Slavic", "14th-17th c.", "chancery, legal, chronicle", "t2_nonlatin"),
 "UD_Gothic-PROIEL": ("Gothic", "4th c. text, mss 6th c.", "Bible", "t2_nonlatin"),
 "UD_Latin-ITTB": ("Latin (medieval)", "13th c. (Thomas Aquinas, Index Thomisticus)", "scholastic prose", "t2_verse,t2_table"),
 "UD_Latin-UDante": ("Latin (medieval)", "c.1300-1321 (Dante Latin works)", "treatises, letters, eclogues", "t2_verse"),
 "UD_Latin-LLCT": ("Late Latin charters", "8th-9th c.", "charters (Late Latin Charter Treebank)", "t2_inventory"),
 "UD_Latin-CIRCSE": ("Latin", "mixed incl. medieval", "mixed", "t2_nonlatin"),
 "UD_Latin-PROIEL": ("Latin", "Vulgate and classical", "Vulgate, Caesar, Cicero, Peregrinatio", "t2_nonlatin"),
 "UD_Old_French-PROFITEROLE": ("Old French", "9th-13th c.", "verse and prose", "t2_nonlatin,t2_verse"),
 "UD_Old_French-ALTM": ("Old French", "12th-13th c.", "verse and prose", "t2_nonlatin"),
 "UD_Middle_French-PROFITEROLE": ("Middle French", "14th-16th c.", "verse and prose", "t2_nonlatin"),
 "UD_Middle_French-ALTM": ("Middle French", "14th-15th c.", "prose", "t2_nonlatin"),
 "UD_Old_Occitan-CorAG": ("Old Occitan", "12th-15th c.", "mixed", "t2_nonlatin"),
 "UD_Old_Occitan-OOT": ("Old Occitan", "12th-15th c.", "mixed", "t2_nonlatin"),
 "UD_Old_Occitan-CronOc": ("Old Occitan", "13th-15th c.", "chronicles", "t2_nonlatin"),
 "UD_Italian-Old": ("Old Italian", "13th-14th c.", "Dante, Boccaccio-era", "t2_nonlatin,t2_verse"),
 "UD_Old_English-OEDT": ("Old English", "9th-11th c.", "prose, verse, glosses", "t2_nonlatin,t2_verse"),
 "UD_Old_English-TueCL": ("Old English", "9th-11th c.", "Old English prose", "t2_nonlatin"),
 "UD_Old_English-Cairo": ("Old English", "9th-11th c.", "Cairo Old English Corpus", "t2_nonlatin"),
 "UD_Old_Saxon-ConOS": ("Old Saxon", "9th c.", "Heliand etc.", "t2_nonlatin,t2_verse"),
 "UD_Swedish-Old": ("Old Swedish", "13th-16th c.", "mixed", "t2_nonlatin"),
 "UD_Middle_Irish-CritMITB": ("Middle Irish", "10th-12th c.", "Tain/critical edn", "t2_nonlatin"),
 "UD_Old_Irish-DipSGG": ("Old Irish", "8th-9th c.", "glosses (St Gall)", "t2_nonlatin"),
 "UD_Old_Irish-DipWBG": ("Old Irish", "8th-9th c.", "glosses (Wurzburg)", "t2_nonlatin"),
 "UD_Classical_Armenian-CAVaL": ("Classical Armenian", "5th-13th c.", "Bible, histories", "t2_nonlatin"),
 "UD_Middle_Armenian-ArmTDP": ("Middle Armenian", "12th-16th c.", "mixed", "t2_nonlatin"),
 "UD_Old_Georgian-GLC": ("Old Georgian", "5th-11th c.", "mixed", "t2_nonlatin"),
 "UD_Old_Georgian-OGLauRo": ("Old Georgian", "5th-11th c.", "mixed", "t2_nonlatin"),
 "UD_Old_Georgian-MidGLauRo": ("Middle Georgian", "11th-18th c.", "mixed", "t2_nonlatin"),
 "UD_Coptic-Scriptorium": ("Coptic", "4th-12th c.", "Sahidic literature", "t2_nonlatin"),
 "UD_Ancient_Hebrew-PTNK": ("Biblical Hebrew", "ancient", "Bible", "t2_nonlatin"),
 "UD_Hebrew-PostRab": ("Post-rabbinic Hebrew", "medieval", "medieval Hebrew prose", "t2_nonlatin"),
 "UD_Old_Turkish-Clausal": ("Old Turkic", "8th-13th c.", "inscriptions, Uyghur texts", "t2_nonlatin"),
 "UD_Middle_Persian-MPCD": ("Middle Persian", "3rd-10th c.", "inscriptions/literature", "t2_nonlatin"),
 "UD_Classical_Chinese-Kyoto": ("Classical Chinese", "ancient to medieval", "classics", "t2_nonlatin"),
 "UD_Ancient_Greek-Perseus": ("Ancient Greek", "8th c. BC-4th c. AD", "Perseus texts", "t2_nonlatin"),
 "UD_Ancient_Greek-PROIEL": ("Ancient Greek / Koine", "5th c. BC-9th c. AD", "Herodotus, NT, Sphrantzes", "t2_nonlatin"),
 "UD_Komi-OldPermic": ("Old Permic", "14th-15th c.", "Old Permic inscriptions/texts", "t2_nonlatin"),
 "UD_Latin-Perseus": ("Latin", "classical", "Perseus Latin", "t2_nonlatin"),
}
def run(only=None):
    for repo, (lang, dr, genre, needs) in UD.items():
        name = "ud_" + repo[3:].lower().replace("-", "_")
        d = T.corpus_dir(name)
        if (d / "STATS.json").exists() and not only: continue
        try:
            files = T.gh_contents("UniversalDependencies/" + repo)
        except Exception as e:
            print("SKIP", repo, e); continue
        toks = sents = docs = 0
        lic = ""; rd = ""
        for f in files:
            n = f["name"]
            if n.endswith(".conllu"):
                try: txt = liblib.get(f["download_url"], timeout=180)
                except Exception as e: print("ERR", n, e); continue
                (d / n).write_text(txt)
                docs += 1
                for ln in txt.split("\n"):
                    if ln.startswith("# sent_id"): sents += 1
                    elif ln and not ln.startswith("#") and re.match(r"\d+\t", ln): toks += 1
            elif n in ("LICENSE.txt", "README.md", "LICENSE"):
                try:
                    t = liblib.get(f["download_url"]); (d / ("UD_" + n)).write_text(t)
                    if n == "README.md": rd = t
                    else: lic = t
                except Exception as e: print("ERR", n, e)
        m = re.search(r"^license:\s*(.+)$", rd, re.M | re.I) or re.search(r"License[^\n]*?:\s*([^\n]+)", rd)
        licence = (m.group(1).strip() if m else "see UD_README.md") 
        if docs == 0:
            print("NO CONLLU", repo); continue
        T.register(name, title=f"Universal Dependencies {repo[3:]}", source_url=f"https://github.com/UniversalDependencies/{repo}",
                   licence=licence, licence_text="Licence as stated in the treebank README (UD_README.md) and LICENSE (UD_LICENSE.txt) copied alongside.",
                   language=lang, date_range=dr, tokens=toks, documents=docs,
                   line_status="NOT preserved: one sentence per '# text' line; manuscript line breaks absent",
                   word_spacing="normalised, tokenised (CoNLL-U one token per line; '# text' keeps original spacing of the edition)",
                   formats="conllu", notes=f"{sents} sentences. Genre: {genre}. Edition-normalised text with morphosyntax; not a diplomatic transcription.",
                   needs=needs, genre=genre, transcription_source="Universal Dependencies treebank", access_method="download (GitHub raw)")
if __name__ == "__main__":
    run()
