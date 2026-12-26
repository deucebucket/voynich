"""OpenITI RELEASE 2025.1.9: medical / astronomical / occult-science texts to 850 AH (1446 CE), primary versions."""
import sys, csv, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
def run():
    mp = T.CACHE / "openiti_meta.tsv"
    if not mp.exists(): mp.write_text(liblib.get("https://raw.githubusercontent.com/OpenITI/RELEASE/master/metadata/OpenITI_metadata_2025-1-9.tsv", timeout=300))
    r = list(csv.DictReader(open(mp), delimiter="\t"))
    pat = re.compile(r"^(_TIBB|GAL@medicine|GAL@astronomy|GAL@astrology|GAL@mathematics|GAL@natural-sciences|GAL@sciences-occult|_NUJUM|GAL@veterinaryscience)$")
    sel = [x for x in r if any(pat.match(t) for t in x["tags"].split(" :: ")) and x["date"].isdigit() and int(x["date"]) <= 850 and x["status"] == "pri"]
    d = T.corpus_dir("openiti_sciences_to850AH")
    toks = 0; rows = []
    for x in sel:
        fn = pathlib.Path(x["local_path"]).name
        f = d / fn
        if not f.exists():
            try: f.write_text(liblib.get("https://raw.githubusercontent.com/OpenITI/RELEASE/master/" + x["local_path"], timeout=300))
            except Exception as e: print("ERR", fn, e); continue
        c = T.count_tokens(f.read_text()); toks += c
        ah = int(x["date"]); rows.append(dict(id=x["version_uri"], author=x["author_lat"], title=x["title_lat"], date_ah=ah,
                                              date_ce_approx=round(ah * 0.9703 + 622), tokens=c, file=fn, ed_info=x["ed_info"], ocr=x["uncorrected_OCR"], tags=x["tags"][:200]))
    (d / "OpenITI_metadata_selection.json").write_text(json.dumps(rows, ensure_ascii=False))
    T.register("openiti_sciences_to850AH", title="OpenITI 2025.1.9: medicine, astronomy, mathematics, occult sciences (death date <= 850 AH)",
               source_url="https://github.com/OpenITI/RELEASE (Zenodo 10.5281/zenodo.3082463)", licence="CC BY-NC-SA 4.0 (OpenITI; per-text edition credit in file headers)",
               licence_text="OpenITI states texts are released under CC BY-NC-SA 4.0 on the project site; each file carries #META# ed_info with the source edition/digitiser. Cite OpenITI (Romanov, Seydi, Miller, Savant). Check https://kitab-project.org/docs/openITI before redistribution.",
               language="Arabic", date_range="author death 175-800 AH (c. 790-1398 CE)", tokens=toks, documents=len(rows),
               line_status="Edition lines/pages marked with OpenITI mARkdown (PageV..P.. markers, '~~' wrapped lines); NOT manuscript lines",
               word_spacing="normalised modern edition; vowels mostly absent; mARkdown tags inline", formats="OpenITI mARkdown text (.completed/.mARkdown) with #META# headers",
               notes="Primary versions only. Selection by GAL/_TIBB/_NUJUM tags in the OpenITI metadata TSV (selection list in OpenITI_metadata_selection.json). Includes the Hawi (al-Razi), Zij (al-Battani), Jami li-mufradat (Ibn al-Baytar).",
               needs="t2_nonlatin,t2_herbal,b_jupiter", genre="medicine, pharmacology, astronomy (zij), occult sciences", transcription_source="OpenITI corpus (multiple digitisers)",
               access_method="download (GitHub raw)", rows=rows)
if __name__ == "__main__": run()
