"""SARIT corpus (Sanskrit TEI): Ayurveda / rasashastra / jyotisha-medical texts (CC BY-SA 3.0 per file header)."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
FILES = ["carakasamhita", "susrutasamhita", "astangahrdayasamhita", "astangasangraha", "bhelasamhita", "cakradatta", "ayurvedasutram", "siddhayoga",
         "rasarnava", "govindabhagavatpada-rasahrdayatantra", "nityanatha-rasaratnakara-rasayanakhanda", "vagbhata-rasaratnasamuccaya-comms", "ugraditya-kalyanakaraka", "cakrapanidatta-ayurvedadipika"]
def run():
    name = "sarit_ayurveda_rasashastra"; d = T.corpus_dir(name)
    toks = 0; rows = []
    for f in FILES:
        p = d / f"{f}.xml"
        if not p.exists():
            try: p.write_text(liblib.get(f"https://raw.githubusercontent.com/sarit/SARIT-corpus/master/{f}.xml", timeout=300))
            except Exception as e: print("ERR", f, e); continue
        t = p.read_text(); b = t[t.find("<text"):] if "<text" in t else t
        c = T.count_tokens(re.sub(r"<[^>]+>", " ", b)); toks += c
        lic = re.search(r'creativecommons.org/licenses/([a-z-]+/[0-9.]+)', t)
        rows.append(dict(file=f"{f}.xml", tokens=c, licence=("CC " + lic.group(1)) if lic else "see header"))
    T.register(name, title="SARIT: Sanskrit medical (Ayurveda), alchemical (rasashastra) texts, TEI", source_url="https://github.com/sarit/SARIT-corpus", licence="CC BY-SA 3.0 (per-file header; confirm per file in ROWS.json)",
               licence_text="Each SARIT TEI header states: Distributed by SARIT under a Creative Commons Attribution-ShareAlike 3.0 Unported License.",
               language="Sanskrit", date_range="c.100 BCE - 14th c. CE (compositions and commentaries)", tokens=toks, documents=len(rows),
               line_status="NOT manuscript lines: TEI edition structure (verse/prose divisions)", word_spacing="edition text (Devanagari/IAST per file; sandhi-joined running text)",
               formats="TEI XML", notes="Includes Caraka, Susruta, Vagbhata, Bhela, Rasarnava, Rasaratnasamuccaya. Scriptio-continua-like sandhi joining in the original orthography.", needs="t2_nonlatin,t2_herbal,t2_recipe",
               genre="medicine, alchemy, pharmacology", transcription_source="SARIT project (editions)", access_method="download (GitHub raw)", rows=rows)
if __name__ == "__main__": run()
