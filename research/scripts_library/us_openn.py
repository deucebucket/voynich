"""us group: OPenn (Penn) TEI harvester. Polite, resumable, data only.

Reads OPenn <repo>_contents.csv listings (open data, robots allows), fetches the
per-item TEI header (data/<name>_TEI.xml) and caches parsed metadata in
data_library/_cache/us_openn.jsonl. Run:  python3 scripts_library/us_openn.py [prefilter...]
"""
import csv, json, re, sys, pathlib, urllib.request
import xml.etree.ElementTree as ET
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib

ROOT = "https://openn.library.upenn.edu/Data/"
CACHE = liblib.BASE / "data_library" / "_cache"
CACHE.mkdir(parents=True, exist_ok=True)
OUT = CACHE / "us_openn.jsonl"
LIST = CACHE / "openn_lists"
LIST.mkdir(exist_ok=True)

# (repo, path-regex) selections, in priority order
SELECT = [
    ("0001", r".*"), ("0054", r".*"), ("0053", r".*"), ("0028", r".*"),
    ("0027", r".*"), ("0025", r".*"), ("0003", r"BMC.*"), ("0021", r".*"), ("0032", r".*"),
    ("0050", r".*"), ("0022", r".*"), ("0042", r".*"), ("0026", r".*"), ("0031", r".*"),
    ("0002", r".*/(mscodex|ms_|ms\d|MSCodex|MSColl|msindic|msroll|msoversize|miscmss).*"),
    ("0023", r".*/lewis_(e_\d+|m_\d+|c|add).*"),
    ("0047", r".*/(harley|sloane|cotton|arundel|add_ms).*"),
    ("0023", r".*/lewis_e_m.*"),
]


def strip(tag):
    return tag.split("}")[-1]


def txt(e):
    return re.sub(r"\s+", " ", "".join(e.itertext())).strip() if e is not None else ""


def parse_tei(xml):
    root = ET.fromstring(xml)
    d = {}
    for e in root.iter():
        e.tag = strip(e.tag)
    md = root.find(".//msDesc")
    if md is None:
        return None
    d["call"] = txt(md.find(".//msIdentifier/idno[@type='call-number']")) or txt(md.find(".//msIdentifier/idno"))
    d["institution"] = txt(md.find(".//msIdentifier/institution"))
    d["repository"] = txt(md.find(".//msIdentifier/repository"))
    ti = md.find(".//msContents/msItem/title")
    d["title"] = txt(ti)
    d["summary"] = txt(md.find(".//msContents/summary"))[:400]
    d["lang"] = "; ".join(txt(x) for x in md.findall(".//textLang"))
    d["scripts"] = []
    od = md.findall(".//origDate")
    d["origdate"] = [{"text": txt(x), **{k: v for k, v in x.attrib.items() if k in ("notBefore", "notAfter", "when", "from", "to")}} for x in od]
    d["place"] = "; ".join(txt(x) for x in md.findall(".//origPlace"))
    d["terms"] = [txt(x) for x in root.findall(".//keywords/term")][:12]
    d["itemtitles"] = [txt(x.find("title")) for x in md.findall(".//msContents/msItem")][:40]
    d["extent"] = txt(md.find(".//extent"))[:150]
    hn = [txt(x)[:150] for x in md.findall(".//handNote")][:3]
    d["hand"] = hn
    d["scripttxt"] = [txt(x)[:100] for x in md.findall(".//scriptNote")][:2]
    d["colophon"] = [txt(x)[:200] for x in md.findall(".//colophon")][:2]
    d["rights"] = txt(root.find(".//publicationStmt/availability")) [:300]
    d["idnos"] = [txt(x) for x in md.findall(".//altIdentifier/idno")][:5]
    return d


def listing(repo):
    p = LIST / f"{repo}.csv"
    if not p.exists():
        p.write_text(liblib.get(f"{ROOT}{repo}_contents.csv"), encoding="utf-8")
    return list(csv.DictReader(open(p, encoding="utf-8")))


def tei_url(path):
    base = path.rstrip("/").split("/")[-1]
    return f"{ROOT}{path}/data/{base}_TEI.xml"


def fetch_tei(path):
    try:
        return liblib.get(tei_url(path), timeout=90)
    except Exception as e:
        # directory listing fallback
        try:
            h = liblib.get(f"{ROOT}{path}/data/")
            m = re.findall(r'href="([^"?/][^"]*\.xml)"', h)
            m = [x for x in m if "TEI" in x or x.lower().startswith("metadata") or x.lower() not in ("marc.xml",)]
            if m:
                return liblib.get(f"{ROOT}{path}/data/{m[0]}", timeout=90)
        except Exception:
            pass
        raise e


def main():
    done = set()
    if OUT.exists():
        for l in open(OUT):
            done.add(json.loads(l)["path"])
    only = sys.argv[1:]
    with open(OUT, "a") as f:
        for repo, rx in SELECT:
            if only and repo not in only:
                continue
            rows = listing(repo)
            sel = [r for r in rows if re.fullmatch(rx, r["path"])]
            print(repo, len(rows), "selected", len(sel), flush=True)
            for r in sel:
                if r["path"] in done:
                    continue
                rec = {"path": r["path"], "repo": repo, "list_title": r["title"]}
                try:
                    rec["tei"] = parse_tei(fetch_tei(r["path"]))
                except liblib.Blocked as e:
                    rec["error"] = "blocked " + str(e)
                except Exception as e:
                    rec["error"] = repr(e)[:150]
                f.write(json.dumps(rec) + "\n")
                f.flush()
                done.add(r["path"])


if __name__ == "__main__":
    main()
