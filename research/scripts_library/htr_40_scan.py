"""Scan downloaded HTR transcriptions (PAGE xml, ALTO xml, CATMuS jsonl.gz, other jsonl/csv) for
(1) rum-abbreviation characters (U+A75D, U+A75C, U+A775, U+A776), r-rotunda (U+A75B/A75A),
(2) ASCII digit '4' tokens, (3) planet signs (U+2609-260D, U+263D-2647, alchemical block U+1F700-1F77F)
and zodiac signs (U+2648-2653). Writes per-dataset stats (stats.json in each dataset dir),
data_library/htr_dataset_stats.csv and data_library/htr_hits_index.csv (evenly sampled to <= CAP rows
per dataset+feature; full counts are in the stats). Run with -I (isolated)."""
import sys, os, re, csv, json, gzip, random, pathlib, collections, unicodedata
from lxml import etree
BASE = pathlib.Path(__file__).resolve().parent.parent
ROOT = BASE / "data_library/texts/htr"
CAP = 4000
RUM = {"ꝝ": "rum_A75D", "Ꝝ": "rum_A75C", "ꝵ": "rum_A775", "ꝶ": "rum_A776"}
RROT = {"ꝛ": "r_rotunda_A75B", "Ꝛ": "r_rotunda_A75A"}
PLANET = {chr(c) for c in list(range(0x2609, 0x260e)) + list(range(0x263d, 0x2648)) + list(range(0x1F700, 0x1F780))}
ZOD = {chr(c) for c in range(0x2648, 0x2654)}
D4 = re.compile(r"[0-9]*4[0-9]*")
NUMTOK = re.compile(r"(?<![A-Za-z])\.?[ivxlcdm]+\.?(?![A-Za-z])")  # unused (roman numerals not scanned)
random.seed(20261128)
cat = {}
try:
    cat = json.load(open(BASE / "data_library/_cache/htr/dataset_meta.json"))
except Exception:
    pass

class Acc:
    def __init__(self, ds):
        self.ds = ds; self.lines = 0; self.chars = 0; self.docs = set(); self.feat = collections.Counter()
        self.featlines = collections.Counter(); self.special = collections.Counter()
        self.hits = collections.defaultdict(list); self.seen = collections.Counter()
        self.n_with_coords = 0; self.n_iiif = 0; self.abbr_lines = 0; self.digit_lines = 0
    def line(self, doc, lid, text, date, imgref="", box=None):
        self.lines += 1; self.chars += len(text); self.docs.add(doc)
        for ch in text:
            if ord(ch) > 0x7e and not ch.isalpha() or ch in "".join(RUM) + "".join(RROT) or 0x300 <= ord(ch) <= 0x36f or 0xe000 <= ord(ch) <= 0xf8ff or 0xa720 <= ord(ch) <= 0xa7ff:
                self.special[ch] += 1
        if any(0x300 <= ord(ch) <= 0x36f or 0xa720 <= ord(ch) <= 0xa7ff or 0xe000 <= ord(ch) <= 0xf8ff or 0x1dc0 <= ord(ch) <= 0x1dff or ch in "\u0127\u0180\u00b7\u204a\u2020\u00af\u2e17" for ch in text): self.abbr_lines += 1
        found = {}
        for ch in set(text):
            if ch in RUM: found.setdefault(RUM[ch], ch)
            elif ch in RROT: found.setdefault(RROT[ch], ch)
            elif ch in PLANET: found.setdefault("planet_sign", ch)
            elif ch in ZOD: found.setdefault("zodiac_sign", ch)
        m = [t for t in D4.findall(text) if t]
        if m: found["digit4_token"] = ",".join(m[:4])
        for f, mt in found.items():
            self.featlines[f] += 1
            self.feat[f] += text.count(mt) if len(mt) == 1 else len(m)
            self.seen[f] += 1
            rec = (self.ds, doc, lid, f, mt if len(mt) > 1 else f"U+{ord(mt):04X} {mt}", imgref, box, date, text[:140])
            lst = self.hits[f]
            if len(lst) < CAP: lst.append(rec)
            else:
                j = random.randrange(self.seen[f])
                if j < CAP: lst[j] = rec
def lname(t): return t.rsplit("}", 1)[-1]
def parse_xml(acc, path, date, doc_prefix):
    try:
        ctx = etree.iterparse(str(path), events=("end",), recover=True, huge_tree=True)
    except Exception:
        return
    img = ""; fmt = None
    doc = doc_prefix
    try:
        for ev, el in ctx:
            n = lname(el.tag)
            if n == "Page" and el.get("imageFilename"):
                img = el.get("imageFilename")
            elif n == "fileName" and el.text:
                img = img or el.text.strip()
            elif n == "TextLine":
                if "HPOS" in el.attrib or el.get("HEIGHT"):  # ALTO
                    txt = " ".join(s.get("CONTENT", "") for s in el if lname(s.tag) == "String")
                    box = None
                    try: box = "%d,%d,%d,%d" % (float(el.get("HPOS")), float(el.get("VPOS")), float(el.get("WIDTH")), float(el.get("HEIGHT")))
                    except Exception: pass
                    lid = el.get("ID", "")
                else:  # PAGE
                    txt = ""; box = None
                    for c in el:
                        if lname(c.tag) == "TextEquiv":
                            for u in c:
                                if lname(u.tag) == "Unicode" and u.text: txt = u.text; break
                            if txt: break
                    for c in el:
                        if lname(c.tag) == "Coords" and c.get("points"):
                            try:
                                pts = [tuple(map(float, p.split(","))) for p in c.get("points").split()]
                                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                                box = "%d,%d,%d,%d" % (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
                            except Exception: pass
                    lid = el.get("id", "")
                if txt: acc.line(doc, lid, txt, date, img, box)
                el.clear()
    except etree.XMLSyntaxError:
        pass
def iiif_region(img, box):
    m = re.match(r"(https?://.*?)/(?:full|\d+,\d+,\d+,\d+|square)/[^/]+/\d+/[^/]+\.\w+$", img or "")
    if m and box: return m.group(1) + "/" + box + "/full/0/default.jpg"
    return ""
def main():
    meta = json.load(open(BASE / "data_library/_cache/htr/dataset_meta.json")) if (BASE / "data_library/_cache/htr/dataset_meta.json").exists() else {}
    only = set(sys.argv[1:])
    stats_rows = []; hit_rows = []
    for d in sorted(ROOT.iterdir()):
        if not d.is_dir() or (only and d.name not in only): continue
        acc = Acc(d.name); date = meta.get(d.name, {}).get("date", "")
        if d.name == "catmus_medieval":
            for fn in d.glob("*.jsonl.gz"):
                for l in gzip.open(fn, "rt", encoding="utf-8"):
                    r = json.loads(l)
                    c = r.get("century"); dt = f"{(c-1)*100+1}-{c*100}" if c else ""
                    acc.line(r["shelfmark"], f"{r['shard'].split('/')[-1][:-8]}#{r['row']}", r["text"], dt)
        else:
            for fn in d.glob("*_lines.jsonl.gz"):
                for l in gzip.open(fn, "rt", encoding="utf-8"):
                    r = json.loads(l)
                    if r.get("line_augmentation", "original") != "original": continue
                    if "transcriptions" in r and "bounding_boxes" in r:
                        for i, (t, b) in enumerate(zip(r["transcriptions"], r["bounding_boxes"])):
                            acc.line(r["img_url"], f"{r['row']}:{i}", t, date, r["img_url"], "%d,%d,%d,%d" % (b[0], b[1], b[2]-b[0], b[3]-b[1]))
                        continue
                    c = r.get("century"); dt = f"{(c-1)*100+1}-{c*100}" if c else date
                    box = None
                    lc = r.get("line_coords")
                    if lc:
                        xs = [q[0] for q in lc]; ys = [q[1] for q in lc]; box = "%d,%d,%d,%d" % (min(xs), min(ys), max(xs)-min(xs), max(ys)-min(ys))
                    acc.line(r.get("shelfmark") or r.get("filename", ""), str(r.get("line_id", r["row"])), r["text"], dt, r.get("filename", ""), box)
            has_xml = any(q.suffix.lower() == ".xml" and q.name.lower() not in ("mets.xml", "metadata.xml") and "__MACOSX" not in q.parts for q in d.rglob("*.xml"))
            for p in sorted(d.rglob("*")):
                if p.is_dir() or "__MACOSX" in p.parts: continue
                s = p.suffix.lower()
                rel = str(p.relative_to(d))
                if s == ".xml" and "." in p.name[:-4] and (p.parent / (p.name[:-4].split(".")[0] + ".xml")).exists(): continue  # variant (e.g. .chocomufin.xml) of a base file
                if s == ".txt" and p.with_suffix(".xml").exists(): continue
                if p.parent.name.lower() == "alto" and (p.parent.parent / "page").exists(): continue
                if s in (".xml", ".alto", ".page"):
                    if p.name.lower() in ("mets.xml", "metadata.xml") or p.stat().st_size > 60e6: continue
                    parse_xml(acc, p, date, rel)
                elif s in (".txt",) and not has_xml and "readme" not in p.name.lower() and "licen" not in p.name.lower():
                    for i, l in enumerate(open(p, encoding="utf-8", errors="replace")):
                        l = l.rstrip("\n")
                        if l: acc.line(rel, str(i + 1), l, date)
        spec = collections.Counter({k: v for k, v in acc.special.items()})
        st = dict(dataset=d.name, lines=acc.lines, chars=acc.chars, docs=len(acc.docs),
                  lines_rum_A75D=acc.featlines["rum_A75D"], lines_rum_A75C=acc.featlines["rum_A75C"],
                  lines_rum_other=acc.featlines["rum_A775"] + acc.featlines["rum_A776"],
                  lines_r_rotunda_A75B=acc.featlines["r_rotunda_A75B"] + acc.featlines["r_rotunda_A75A"],
                  lines_digit4=acc.featlines["digit4_token"], lines_abbrev_marker_chars=acc.abbr_lines, lines_planet_sign=acc.featlines["planet_sign"],
                  lines_zodiac_sign=acc.featlines["zodiac_sign"], date_range=date,
                  top_special_chars=" ".join(f"{c}(U+{ord(c):04X}):{n}" for c, n in spec.most_common(25)))
        (d / "stats.json").write_text(json.dumps(st, ensure_ascii=False, indent=1))
        stats_rows.append(st)
        for f, lst in acc.hits.items():
            for rec in lst:
                ds, doc, lid, ft, mt, img, box, dt, txt = rec
                hit_rows.append(dict(dataset=ds, document_page_id=doc, line_id=lid, matched_feature=ft, match=mt,
                                     image_ref=img, region_xywh=box or "", iiif_region=iiif_region(img, box), date=dt, line_text=txt))
        print(d.name, acc.lines, dict(acc.featlines), flush=True)
    out = BASE / "data_library"
    sfile = out / "htr_dataset_stats.csv"; hfile = out / "htr_hits_index.csv"
    if only:  # merge with existing
        old = list(csv.DictReader(open(sfile, encoding="utf-8"))) if sfile.exists() else []
        stats_rows = [r for r in old if r["dataset"] not in only] + stats_rows
        oldh = list(csv.DictReader(open(hfile, encoding="utf-8"))) if hfile.exists() else []
        hit_rows = [r for r in oldh if r["dataset"] not in only] + hit_rows
    if stats_rows:
        with open(sfile, "w", newline="", encoding="utf-8") as f:
            fn = list(stats_rows[-1].keys()) + [k for r in stats_rows for k in r if k not in stats_rows[-1]]; w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(fn)), restval=''); w.writeheader(); w.writerows(stats_rows)
    with open(hfile, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["dataset", "document_page_id", "line_id", "matched_feature", "match", "image_ref", "region_xywh", "iiif_region", "date", "line_text"]); w.writeheader(); w.writerows(hit_rows)
if __name__ == "__main__": main()
