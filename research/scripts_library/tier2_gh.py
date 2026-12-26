"""GitHub-hosted open medieval text repos: OpenMedFr/texts, srophe/syriac-corpus, IcePaHC (antonkarl/icecorpus, <=15th c.)."""
import sys, re, json, pathlib, io, tarfile, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib

def tarball(repo, ref):
    f = T.CACHE / (repo.replace("/", "__") + ".tgz")
    if not f.exists():
        f.write_bytes(liblib.get(f"https://codeload.github.com/{repo}/tar.gz/refs/heads/{ref}", binary=True, timeout=600))
    return tarfile.open(f)

def openmedfr():
    name = "openmedfr_old_french"; d = T.corpus_dir(name)
    tf = tarball("OpenMedFr/texts", "master"); toks = 0; rows = []
    for m in tf.getmembers():
        if m.isfile() and m.name.endswith(".txt"):
            t = tf.extractfile(m).read().decode("utf8", "replace"); b = pathlib.Path(m.name).name
            (d / b).write_text(t); c = T.count_tokens(t); toks += c
            hdr = "\n".join(t.split("\n")[:25])
            rows.append(dict(file=b, tokens=c, header=hdr[:600]))
    T.register(name, title="Open Medieval French (OpenMedFr/texts)", source_url="https://github.com/OpenMedFr/texts", licence="CC BY-NC-SA 4.0",
               licence_text="Repository README: plain-text versions of critical editions believed out of copyright or under CC licences, published under CC BY-NC-SA 4.0; takedown procedure stated in README.",
               language="Old French", date_range="12th-13th c. texts (Chretien de Troyes, Alexis, Benoit de Sainte-Maure, etc.)", tokens=toks, documents=len(rows),
               line_status="Edition lines (verse lines kept as in critical editions); not manuscript lines", word_spacing="normalised critical edition",
               formats="txt with metadata header", notes="Header metadata follows CCFM recommendations; file names are DEAF sigla.", needs="t2_verse,t2_nonlatin",
               genre="romance, saints' lives, verse", transcription_source="OpenMedFr project (critical editions)", access_method="download (GitHub tarball)", rows=rows)

def syriac():
    name = "oxford_byu_syriac_corpus"; d = T.corpus_dir(name)
    tf = tarball("srophe/syriac-corpus", "main"); toks = 0; rows = []
    for m in tf.getmembers():
        if m.isfile() and "/data/tei/" in m.name and m.name.endswith(".xml"):
            t = tf.extractfile(m).read().decode("utf8", "replace"); b = pathlib.Path(m.name).name
            (d / b).write_text(t)
            body = re.sub(r"<[^>]+>", " ", t[t.find("<body"):]) if "<body" in t else ""
            c = T.count_tokens(body); toks += c
            ti = re.search(r"<title[^>]*>(.*?)</title>", t, re.S); da = re.findall(r"<date[^>]*>(.*?)</date>", t[:6000], re.S)
            rows.append(dict(file=b, tokens=c, title=re.sub(r"\s+", " ", ti.group(1))[:120] if ti else "", dates=[re.sub(r"\s+", " ", x)[:60] for x in da[:3]]))
    T.register(name, title="Oxford-BYU Syriac Corpus (TEI)", source_url="https://github.com/srophe/syriac-corpus", licence="CC BY 4.0",
               licence_text="Repository README: all files licensed under the Creative Commons Attribution 4.0 International Public License.",
               language="Classical Syriac", date_range="2nd-14th c. (various; per-file dates in ROWS.json where given)", tokens=toks, documents=len(rows),
               line_status="TEI with edition structure; manuscript line breaks not generally encoded", word_spacing="normalised edition (Syriac script, spaces between words)",
               formats="TEI XML", notes="Token counts are body-text whitespace tokens; some files metadata only.", needs="t2_nonlatin", genre="Syriac literature (theology, history, hagiography, some scientific)",
               transcription_source="Oxford-BYU Syriac Corpus project", access_method="download (GitHub tarball)", rows=rows)

def icepahc():
    name = "icepahc_old_icelandic_to1450"; d = T.corpus_dir(name)
    sha = subprocess.run(["gh", "api", "repos/antonkarl/icecorpus/git/trees/HEAD", "--jq", '.tree[]|select(.path=="texts")|.sha'], capture_output=True, text=True).stdout.strip()
    tree = json.loads(subprocess.run(["gh", "api", f"repos/antonkarl/icecorpus/git/trees/{sha}?recursive=1"], capture_output=True, text=True).stdout)["tree"]
    blobs = {x["path"]: x for x in tree if x["type"] == "blob" and re.match(r"(12|13|14|15)th/", x["path"]) and x["path"].endswith(".txt")}
    dirs = {}
    for p in blobs: dirs.setdefault(p.rsplit("/", 1)[0], []).append(p)
    toks = 0; rows = []
    for dd, ps in sorted(dirs.items()):
        stem = dd.split("/")[-1]; merged = [p for p in ps if p.endswith(f"/{stem}.txt")]
        use = merged or [p for p in ps if not p.endswith(".raw.txt")]
        txt = ""
        for p in sorted(use):
            f = T.CACHE / ("ice_" + p.replace("/", "__"))
            if not f.exists(): f.write_text(liblib.get(f"https://raw.githubusercontent.com/antonkarl/icecorpus/master/texts/{p}", timeout=120))
            txt += f.read_text()
        (d / (dd.replace("/", "_") + ".txt")).write_text(txt); c = T.count_tokens(txt); toks += c
        rows.append(dict(file=dd.replace("/", "_") + ".txt", century=dd.split("/")[0], text=stem, tokens=c))
    T.register(name, title="IcePaHC Icelandic Parsed Historical Corpus: texts of the 12th-15th centuries (raw text)", source_url="https://github.com/antonkarl/icecorpus (IcePaHC 2024.03)",
               licence="CC BY 4.0", licence_text="README: IcePaHC 2024.03 distributed under Creative Commons Attribution (CC BY) 4.0 or later.",
               language="Old / Middle Icelandic", date_range="c.1150-1450 (texts by century dir)", tokens=toks, documents=len(rows),
               line_status="NOT preserved: sentence-per-line normalised text", word_spacing="normalised, tokenised modern-edition spelling",
               formats="txt (the corpus .txt layer; .psd treebank layer not fetched)", notes="Texts: Homiliubok, Alexanders saga, Jartein, Thorlaks saga, Sturlunga, Grettis saga, Finnboga, etc. Dates per 'info' files not downloaded.",
               needs="t2_nonlatin,t2_verse", genre="sagas, homilies, saints' lives", transcription_source="IcePaHC project (normalised editions)", access_method="download (GitHub raw)", rows=rows)

def mcvf():
    name = "mcvf_ppchf_old_french_parsed"; d = T.corpus_dir(name)
    tf = tarball("beatrice57/mcvf-plus-ppchf", "main"); toks = 0; rows = []
    term = re.compile(r"\(([^()\s]+) ([^()\s]+)\)")
    for m in tf.getmembers():
        if m.isfile() and "/data/" in m.name and "MCVF_1.0_2009" not in m.name and not m.name.endswith(".DS_Store"):
            t = tf.extractfile(m).read().decode("utf8", "replace"); b = "__".join(m.name.split("/")[2:])
            (d / b).write_text(t)
            c = sum(1 for tag, w in term.findall(t) if tag not in ("ID", "CODE", "META") and not w.startswith(("*", "0", "{", "E_S")))
            toks += c; rows.append(dict(file=b, terminal_tokens=c, tokens=c))
    T.register(name, title="MCVF + Penn-BFM Parsed Corpus of Historical French (Old and Middle French, parsed)", source_url="https://github.com/beatrice57/mcvf-plus-ppchf",
               licence="CC BY-NC-SA 4.0", licence_text="Repository LICENSE.rst: Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International.",
               language="Old French, Middle French", date_range="9th-16th c. (MCVF text sample dates per file)", tokens=toks, documents=len(rows),
               line_status="NOT preserved: parsed sentence trees (psd)", word_spacing="normalised tokenised edition text inside bracketed parse trees",
               formats="psd (Penn Treebank-style bracketed trees)", notes="Token count = terminal nodes excluding traces/empty categories (approximate).", needs="t2_nonlatin,t2_verse",
               genre="verse and prose", transcription_source="MCVF/PPCHF projects (editions)", access_method="download (GitHub tarball)", rows=rows)


if __name__ == "__main__":
    for fn in (openmedfr, syriac, icepahc, mcvf):
        if len(sys.argv) > 1 and fn.__name__ not in sys.argv[1:]: continue
        try: fn()
        except Exception as e: print("ERR", fn.__name__, e)
