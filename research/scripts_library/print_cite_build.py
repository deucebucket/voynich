"""print group: assemble data_library/_parts/print_citations.csv from Hill / Homeyer / Hudd extraction JSONs."""
import sys, json, re, csv, difflib, pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
HILL, HOMEYER = sys.argv[1], sys.argv[2]
OUT = BASE / "data_library/_parts/print_citations.csv"
FIELDS = ["work", "source_ref", "page", "shelfmark", "folio", "date", "gate_flag", "what_sign_or_numeral_shown", "repository_now_hint", "cited_source", "extraction", "confidence", "ocr_snippet"]
ROMAN = ["X", "XI", "XII", "XIII", "XIV", "XV", "XVI"]
def norm_date(d):
    d = d.replace("¢.", "c.").replace("Cc.", "c.").replace("M485", "1485").strip(" ,.;")
    def fix(m):
        tok = re.sub(r"[l1i]", "I", m.group(1)); tok = re.sub(r"[^XIV]", "", tok)
        best = difflib.get_close_matches(tok, ROMAN, 1, 0.6)
        return (best[0] if best else tok) + " c."
    d = re.sub(r"\b([XVIl1i]{2,6})\s?c\b\.?", fix, d)
    return re.sub(r"\s+", " ", d)
def gate(d):
    ys = [int(y) for y in re.findall(r"\b(1[2-5]\d\d)\b", d)]
    if ys and any(1350 <= y <= 1450 for y in ys): return "year_in_1350_1450"
    if ys: return "year_outside"
    if re.search(r"\bXIV\b|\bXV\b", d): return "century_XIV_or_XV"
    return "outside_or_undated"
def repo(sh):
    if sh.startswith("B.M."): return "British Library (formerly British Museum)"
    if sh.startswith("Plimpton"): return "Columbia University, Plimpton Collection"
    if sh.startswith("Paris"): return "Bibliotheque nationale de France"
    if sh.startswith(("Vat", "Reg. Vat", "Cod. Vat")): return "Vatican Library"
    return ""
rows = []
# ---------------- Hill
hill = json.load(open(HILL))
DROP_KW = re.compile(r"Drawing|drawing|Draw- ings|Tomb|door|Door|Stone|stone|Church|church|Cathedral|screen|buttress|tabernacle|Beam|seat|Belfry|pavement|shield|Arms of|Elgin|Winchester|Beverley|Colchester|Left-handed|Urs Graf", re.S)
for r in hill:
    what = r["what"]; sh = r["shelfmark"]
    if r["table"] in ("XVI",) and DROP_KW.search(what[:120]): continue
    if re.search(r"Drawing|drawing|Left-handed", what[:90]): continue
    if r["table"] == "II" and r["entry"] == 10: continue
    if r["table"] == "I" and r["entry"] == 2 and what.startswith("Codex Vigilanus"):
        r.update(date="976", shelfmark="Escorial, Codex Vigilanus (written 976, Albelda); Hill Table I no. 1", folio="")
    # date from text preceding the shelfmark when possible
    date = r["date"]
    if sh and sh in what[:120]:
        pre = what[:what.index(sh)]
        if 2 <= len(pre.strip(" .,")) <= 60: date = pre
    elif sh:
        short = sh.split(",")[0]
        if short in what[:120]:
            pre = what[:what.index(short)]
            if 2 <= len(pre.strip(" .,")) <= 60: date = pre
    date = norm_date(date)
    if r["entry"] == "anchor" and not re.match(r"^(c\. )?(\d{4}|[XIV]+ c)", date): date = ""
    shelf = r["shelfmark"]
    if not shelf and r["table"] == "XIII":
        shelf = "(no shelfmark; place only, after Cappelli Dizionario pp. 422-425)"
    shown = "Arabic/Hindu-Arabic numeral forms (Hill table %s, no. %s: %s)" % (r["table"].replace("1X", "IX"), r["entry"], r["table_title"][:40])
    conf = "medium" if r["entry"] != "anchor" and shelf else "low"
    if r["entry"] == "anchor": conf = "low"
    rows.append({"work": "Hill 1915, The development of Arabic numerals in Europe", "source_ref": "IA developmentofara00hill (djvu OCR)", "page": r["page"],
                 "shelfmark": shelf, "folio": r["folio"], "date": date, "gate_flag": gate(date), "what_sign_or_numeral_shown": shown,
                 "repository_now_hint": repo(shelf), "cited_source": "", "extraction": "regex-numbered" if r["entry"] != "anchor" else "regex-anchor",
                 "confidence": conf, "ocr_snippet": re.sub(r"\s+", " ", what)[:200]})
# ---------------- Homeyer
for r in json.load(open(HOMEYER)):
    sh = r["shelfmark"]; cs = r["cited_source"]
    if re.search(r"Lüb|Lub", r["what"]): sh = (sh + " ; " if sh else "") + "Lübeck seal collection (Lübsche Siegelsammlung) as cited by Homeyer"
    rows.append({"work": "Homeyer 1870, Die Haus- und Hofmarken", "source_ref": "IA diehausundhofma00homegoog (djvu OCR)", "page": r["page"], "shelfmark": sh, "folio": "",
                 "date": r["date"], "gate_flag": gate(r["date"]), "what_sign_or_numeral_shown": "house/merchant mark on dated seal, document, stone or book (per Homeyer text)",
                 "repository_now_hint": "", "cited_source": cs, "extraction": "regex-year+keyword", "confidence": "low", "ocr_snippet": r["what"][:200]})
# ---------------- Hudd (hand-entered from IA proceedingsclif02huddgoog OCR, pp. 228-231; quoted lines verified)
HUDD = [
 ("Will of Stephen le Spicer, burgess and former Mayor of Bristol (dated 2 Nov 1348, probate 1348); vellum, 24 lines Latin; one of three seals remaining, bearing his merchant mark", "Library of F. F. Fox, Yate House (owner 1890s; present location unknown)", "", "1348-11-02", "228-232", "merchant mark on seal (Stephen le Spicer)"),
 ("Conveyance of a house in Seynte Nicholastrete and The Erber, Bristol, Nicholas Beuer and John de Payneswyke to John de Wrington; dated Bristol 14 Mar 1350 (24 Edw. III); three seals on red wax: William Reuer (possible merchant mark between two heads), second executor (merchant mark, Lombardic caps), first Mayoral seal", "Bristol Museum, Seyer MSS no. 35", "", "1350-03-14", "228-229", "merchant marks on two seals plus first Mayoral seal"),
 ("Deed of 1408 with ecclesiastical seal, owned by Mr Fox (cited by Hudd as comparison for Dean of Christianity seal)", "Library of F. F. Fox, Yate House", "", "1408", "227", "seal (not merchant mark)"),
 ("Deed (Hudd cites 'a deed in the Church of St. Thomas the Martyr' witnessed by Stephen le Spicer)", "Church of St Thomas the Martyr, Bristol (as cited)", "", "1345-06-21", "230-231", "witness names only (no mark described)"),
 ("Will of John Stoke, Mayor (Hudd cites 'dated 1381')", "as cited in Hudd note", "", "1381", "231", "will; no mark described in the OCR snippet"),
 ("Deed no. 15 'dated 1384' concerning a house in the suburb of Bristol (Richard Spicer, three times Mayor)", "as cited in Hudd note", "No. 15", "1384", "231", "no mark described in the OCR snippet"),
]
for what, sh, fol, date, pg, shown in HUDD:
    rows.append({"work": "Hudd (ed./author), Ancient Bristol Documents No. XIII, Proc. Clifton Antiquarian Club", "source_ref": "IA proceedingsclif02huddgoog (djvu OCR)", "page": pg, "shelfmark": sh, "folio": fol,
                 "date": date, "gate_flag": gate(date), "what_sign_or_numeral_shown": shown, "repository_now_hint": "Bristol Museum / Bristol Archives (to check)", "cited_source": "Seyer, History of Bristol; Hope in Trans. Bristol & Glos. Arch. Soc. xv p.205 (as cited)",
                 "extraction": "manual-from-OCR", "confidence": "medium", "ocr_snippet": what[:200]})
# Maclean Cirencester merchant marks in same volume (no dated shelfmarks extracted)
rows.append({"work": "Maclean, Merchants' Marks (Clifton Antiquarian Club vol.)", "source_ref": "IA proceedingsclif02huddgoog pp.1-4,80", "page": "1-4", "shelfmark": "Archaeologia xxxii p.396 (Benjamin Elys of Great Yarmouth seal)", "folio": "",
             "date": "1393-1394", "gate_flag": "year_in_1350_1450", "what_sign_or_numeral_shown": "merchant mark in base of seal, replacing cinquefoil", "repository_now_hint": "", "cited_source": "Archaeologia xxxii", "extraction": "manual-from-OCR", "confidence": "low",
             "ocr_snippet": "Benjamin Elys, of Great Yarmouth, in 17 Rich. II. (1393-4), who introduced into his seal his Merchant's Mark"})
rows.append({"work": "Cappelli, Lexicon abbreviaturarum (1901 and 1928 eds.)", "source_ref": "IA bub_gb_nFwoAAAAYAAJ, LexiconAbbreviaturarum", "page": "438ff", "shelfmark": "(none)", "folio": "", "date": "", "gate_flag": "outside_or_undated",
             "what_sign_or_numeral_shown": "Arabic numeral section and abbreviation tables cite by century only (e.g. 'xv f.'), without shelfmarks; no extractable dated-original citations", "repository_now_hint": "", "cited_source": "", "extraction": "manual-check", "confidence": "n/a", "ocr_snippet": ""})
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); [w.writerow(r) for r in rows]
from collections import Counter
print(len(rows), Counter(r["work"][:12] for r in rows), Counter(r["gate_flag"] for r in rows))
