"""print group: regex-extract dated-document citations (1350-1450) from Homeyer 1870 IA OCR text."""
import re, sys, json, pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
t = (BASE / "data_library/texts/ref/diehausundhofma00homegoog_djvu.txt").read_text(errors="replace")
lines = t.split("\n")
page = None; out = []
pg_re1 = re.compile(r"^\s*(\d{1,3})\s{2,}\S")
pg_re2 = re.compile(r"^\S.{3,40}\s{2,}(\d{1,3})\s*$")
KW = re.compile(r"Urkunde|Siegel|Marke|Zeichen|Handelsbuch|Contract|Testament|Brief|Rolle|Wappen|Handzeichen|Rechnung|Buch|Schiffer|Kaufleut|Schrägen|Protokoll", re.I)
YR = re.compile(r"\b(13[5-9]\d|14[0-4]\d|1450)\b")
TAF = re.compile(r"Taf(?:el|\.)\s*([IVXL]+[A-Z]?)[^\d]{0,12}No\.?\s*([\d, und\-–]+)")
buf = []
for i, l in enumerate(lines):
    m = pg_re1.match(l) or pg_re2.match(l)
    if m and len(l) < 60: page = int(m.group(1))
    buf.append((page, l))
seen = set()
for i, (pg, l) in enumerate(buf):
    for ym in YR.finditer(l):
        win = " ".join(x for _, x in buf[max(0, i - 2): i + 3]); win = re.sub(r"\s+", " ", win)
        if not KW.search(win):
            continue
        yr = ym.group(1)
        key = (pg, yr, re.sub(r"\W", "", l)[:40])
        if key in seen: continue
        seen.add(key)
        ctx = re.sub(r"\s+", " ", " ".join(x for _, x in buf[max(0, i - 1): i + 2]))
        tf = TAF.search(win)
        src = re.findall(r"\(([^()]{6,70})\)", ctx)
        out.append({"work": "Homeyer 1870 Die Haus- und Hofmarken", "page": pg, "date": yr,
                    "shelfmark": ("Homeyer " + "Taf. " + tf.group(1) + " No. " + tf.group(2).strip(" ,") if tf else "") ,
                    "folio": "", "cited_source": "; ".join(src[:2]), "what": ctx[:260]})
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(len(out))
