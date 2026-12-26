"""G=romance harvester: Biblissima IIIF Collections portal (search HTML + manifest detail pages).

Polite (liblib.get, >=1 s per host), resumable (cache in data_library/_cache/romance).
Stage 1: keyword x collection searches -> candidate list (portal 'Date' field filtered client side;
         the portal's date slider param is not exposed, so we filter ourselves).
Stage 2: detail page per candidate -> title / description / rights.
Output: data_library/_parts/romance_raw.json (consumed by romance_build.py)
"""
import sys, re, json, html, pathlib, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib

ROOT = liblib.BASE
CACHE = ROOT / "data_library" / "_cache" / "romance"
CACHE.mkdir(parents=True, exist_ok=True)
PORTAL = "https://iiif.biblissima.fr/collections/"

COLLS = [
    "Gallica (Bibliothèque nationale de France)", "Gallica (Arsenal Library)",
    "Mazarinum (Bibliothèque Mazarine)", "NuBIS (Sorbonne)", "Rosalis (Toulouse)",
    "Rotomagus - Bibliothèque numérique patrimoniale de Rouen", "Cecilia (Albi)",
    "Mémonum (Montpellier 3M)", "PaGella - Patrimoine Grenoblois en ligne",
    "Bibliothèque de l'Agglomération du Pays de Saint-Omer", "BVH - Bibliothèques Virtuelles Humanistes",
    "CBMA - Corpus Burgundiae Medii Aevi", "ENSBA - Bibliothèque numérique des Beaux-Arts de Paris",
    "Mmmonk", "Teca digitale - Biblioteca Medicea Laurenziana", "Ghent University Library",
    "Digital Collections (Leiden University Libraries)", "Biblioteca Nacional de Portugal - Biblioteca Nacional Digital",
    "Patrimonio Digital Complutense", "Europeana Regia", "Arca",
]
QUERIES = [
    "almanach", "calendrier", "calendarium", "calendario", "tables astronomiques", "astronomie", "astronomia",
    "astrologie", "astrologia", "horoscope", "oroscopo", "astrolabe", "tables alphonsines", "tabulae", "computus",
    "comput", "lunaire", "éphémérides", "compte", "comptes", "registre", "notarial", "notaire", "inventaire",
    "livre de comptes", "libro di conti", "ricordanze", "herbier", "erbario", "herbarium", "recettes", "ricettario",
    "médecine", "medicina", "saignée", "phlébotomie", "tacuinum", "poème", "poésie", "rime", "roman", "chanson",
    "Dante", "Roman de la Rose", "traité", "mercator", "marchand", "mercanzia", "cartulaire", "terrier",
    "pratica della mercatura", "abaque", "arithmétique", "algorismus", "volvelle", "sphère", "zodiaque",
]
MAXPAGES = 15


def cached(url, name):
    f = CACHE / name
    if f.exists():
        return f.read_text(encoding="utf-8")
    t = liblib.get(url)
    f.write_text(t, encoding="utf-8")
    return t


def parse(t):
    n = re.search(r'([\d,]+) results', t)
    n = int(n.group(1).replace(',', '')) if n else 0
    out = []
    for blk in re.split(r'<li class="result ', t)[1:]:
        m = re.search(r'data-id="(\w+)".*?data-shelfmark="([^"]*)" data-manifest="([^"]*)"', blk, re.S)
        if not m:
            continue
        d = {"pid": m.group(1), "shelf": html.unescape(m.group(2)), "manifest": m.group(3)}
        for k, v in re.findall(r'<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>', blk, re.S):
            d[k.strip()] = html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
        out.append(d)
    return n, out


def yrs(s):
    return [int(x) for x in re.findall(r'\b(1[0-6]\d\d)\b', s or "")]


def overlaps(d):
    y = yrs(d.get("Date", ""))
    if not y:
        return False
    return min(y) <= 1450 and max(y) >= 1300


def main():
    cand = {}
    stats = {}
    for q in QUERIES:
        key = q
        for p in range(MAXPAGES):
            params = {"q": q}
            if p:
                params["from"] = 20 * p
            url = PORTAL + "search?" + urllib.parse.urlencode(params)
            fn = "s_" + liblib.slug(q, 80) + f"_{p}.html"
            try:
                t = cached(url, fn)
            except liblib.Blocked as e:
                stats[key] = f"blocked {e}"
                break
            except Exception as e:
                stats[key] = f"err {e}"
                break
            n, rows = parse(t)
            if p == 0:
                stats[key] = n
            for d in rows:
                if d.get("Collection") in COLLS and overlaps(d):
                    e = cand.setdefault(d["pid"], d)
                    e.setdefault("hits", []).append(q)
            if n <= 20 * (p + 1) or not rows:
                break
        print(q, stats[key], len(cand), flush=True)
    (CACHE / "cand.json").write_text(json.dumps({"cand": cand, "stats": stats}, ensure_ascii=False))


if __name__ == "__main__":
    main()
