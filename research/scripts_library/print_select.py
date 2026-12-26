"""print group: select IA candidates from cached advancedsearch results (printed astro, MS astro, scholarly)."""
import json, glob, re, sys, pathlib
CACHE = pathlib.Path(sys.argv[1])
SCH_QUERIES = {"cappelli","cappelli2","cappelli3","homeyer","hudd","hill","capelli","steffens","prou","wattenbach","chassant","chassant2","berthelot","thorndike","numerals","paleo_paris","paleo_thompson","giry","bond","kibre"}
AST = re.compile(r"astronom|astrolog|kalend|calend|almanac|almanach|ephemer|sphaer|sphera|spera|theoric|planet|tabul|alphons|alfons|regiomont|monteregio|iudicia|judicia|prognostic|pronostic|nativit|centiloq|ortus|hortus|gart der|fasciculus med|fasciculus de med|fasciculo de med|ketham|volvell|algorism|astrolab|conjunction|coniunction|flores astr|introductor|quadripart|almagest|sacro|bianchin|zacut|stoefl|stöff|lilius|peurbach|purbach|tacuin|aritmetica|abu ma|albumas|alchabit|libellus isag|bonatt|leupold|ailly|firmin|mutatione aeris|medicorum astrol|petrus de abano|ibn ezra|ptolem|mizauld|pitati|gaurico|apian|eber|stade|carelli|dariot|lefevre|lefèvre|finé|firmicus|omar de nat|albubather", re.I)
EXCL = re.compile(r"chronicon|temporum|euclid|elementorum|gerson|thuroczy|psalter|missal|geograph|^\(|^tab|libyae|lotharing|dr_|ptolemy.*(map|tabula)|fasciculus temporu|poeticon|hyginus|hygin|kunst der chiro|justinian|angeli ab aretio|nicolai de shadek|calendarium romanum in quo|canonic|giraldi|gyraldi|ordinarium canon|historicum|eber, paul|cosmographicae", re.I)
MS_ID = re.compile(r"^(jbc\.bj\.uj\.edu\.pl\.NDIGORP|Plimpton|Beinecke|Mellon|FragmentaManuscripta|X510|4684904|4691159|ljs\d|HM\d|NYPLMA|algorismus-1)")
def pool():
    p = {}
    for f in sorted(glob.glob(str(CACHE / "ia_*.json"))):
        k = f.split("ia_")[1][:-5]
        for x in json.load(open(f))["docs"]:
            p.setdefault(x["identifier"], {"q": set(), "x": x})["q"].add(k)
    return p
def year(x):
    y = str(x.get("date") or x.get("year") or "")[:4]
    return int(y) if y.isdigit() else None
def select():
    P = pool(); printed = []; ms = []
    for i, d in P.items():
        x = d["x"]; y = year(x); t = f'{x.get("title")} {x.get("creator")}'
        if d["q"] <= SCH_QUERIES or y is None: continue
        if not AST.search(t) or EXCL.search(t) or i.startswith("dr_"): continue
        if MS_ID.match(i):
            if 1200 <= y <= 1620: ms.append((y, i, x, d["q"]))
        elif 1450 <= y <= 1600:
            printed.append((y, i, x, d["q"]))
    return sorted(printed, key=lambda r: (r[0], r[1])), sorted(ms, key=lambda r: (r[0], r[1]))
if __name__ == "__main__":
    pr, ms = select()
    print(len(pr), len(ms))
