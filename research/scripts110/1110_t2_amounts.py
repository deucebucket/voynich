#!/usr/bin/env python3
"""Round 110 T2: pools of real amount tokens for the planted Version-B control (prereg PREREG110_FOLLOWUPS.md, T2; #438).

Sources: data63/units63.json (provenance and licences in data63/SOURCES.md).
 ROM  Raine (ed.), Wills and Inventories ... Archdeaconry of Richmond (Surtees 26, 1853): runs of
      (Roman numeral, denomination in li/s/d/ob) pairs joined into one token, e.g. iij s iiij d -> 'iijsiiijd'.
 ARA  Raine (ed.), The Durham Household Book 1530-1534 (Surtees 18, 1844): runs of Arabic amounts with
      denominations ('4d', '2s', or a digit token followed by li/s/d/ob) joined, e.g. '13s 4d' -> '13s4d'.
 ABBR Forme of Cury (c. 1390), The good huswifes jewell (1587), The widowes treasure (1588): 'count + measure'
      phrases written as the Latin apothecary abbreviation + Roman count (Cappelli 1899): 'two ounces' -> 'uncij',
      'halfe a pound' -> 'libss', 'a handfull' -> 'manj'.
One token = the amount of one entry or phrase, written as one word; units = characters.
-> results110/t2_pools.json  {family: {token: attested count}}
"""
import re, json, pathlib, collections

BASE = pathlib.Path(__file__).resolve().parent.parent
RES = BASE / "results110"
ROMAN = re.compile(r"^(?=[ivxlcm])m{0,3}(cm|cd|d?c{0,4})(xc|xl|l?x{0,4})(ix|iv|v?i{0,4}|v?i{0,3}j)$")
DEN = ("li", "s", "d", "ob")
ARA_ATT = re.compile(r"^(\d{1,4})(li|s|d|ob)$")
COUNT = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "foure": 4, "four": 4, "fiue": 5, "five": 5, "sixe": 6, "six": 6,
         "seuen": 7, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleuen": 11, "eleven": 11, "twelue": 12, "twelve": 12}
MEASURE = {  # English measure (spelling variants) -> Latin apothecary abbreviation (Cappelli 1899)
    "lib": ("pound", "pounde", "pounds", "poundes", "pownde", "li"),
    "unc": ("ounce", "ounces", "ounce", "unce", "unces", "ounse", "ounses", "vnce", "vnces"),
    "dr": ("dram", "drams", "dramme", "drammes", "dragme", "dragmes", "drachme", "drachmes"),
    "scr": ("scruple", "scruples"),
    "man": ("handful", "handfull", "handfuls", "handfulls", "handfuls", "handfulles"),
    "pug": ("pinch", "pinches", "pugil", "pugill"),
    "gr": ("grain", "graine", "graines", "grains", "grayne", "graynes"),
    "coch": ("spoonful", "spoonfull", "spoonefull", "spoonefuls", "spoonfuls", "sponefull", "spoonefulles"),
}
M_OF = {w: ab for ab, ws in MEASURE.items() for w in ws}


def roman_j(v):
    """minuscule Roman numeral with final j (15th-c. convention): 3 -> 'iij', 13 -> 'xiij', 1 -> 'j'."""
    out = ""
    for n, s in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
                 (10, "x"), (9, "ix"), (5, "v"), (4, "iiij"), (1, "i")):
        while v >= n:
            out += s
            v -= n
    return out[:-1] + "j" if out.endswith("i") else out


def rom_pool(units):
    c = collections.Counter()
    for u in units:
        t, i = u["t"], 0
        while i < len(t) - 1:
            run = ""
            while i < len(t) - 1 and ROMAN.match(t[i]) and t[i + 1] in DEN:
                run += t[i] + t[i + 1]
                i += 2
            if run:
                c[run] += 1
            else:
                i += 1
    return c


def ara_pool(units):
    c = collections.Counter()
    for u in units:
        t, i = u["t"], 0
        while i < len(t):
            run = ""
            while i < len(t):
                if ARA_ATT.match(t[i]):
                    run += t[i]
                    i += 1
                elif t[i].isdigit() and len(t[i]) <= 4 and i + 1 < len(t) and t[i + 1] in DEN:
                    run += t[i] + t[i + 1]
                    i += 2
                else:
                    break
            if run:
                c[run] += 1
            else:
                i += 1
    return c


def abbr_pool(units):
    c = collections.Counter()
    for u in units:
        t = u["t"]
        for i in range(len(t) - 1):
            w, nx = t[i], t[i + 1]
            if w in ("halfe", "half", "di") and nx in ("a", "an") and i + 2 < len(t) and t[i + 2] in M_OF:
                c[M_OF[t[i + 2]] + "ss"] += 1
            elif nx in M_OF and (w in COUNT or (w.isdigit() and 0 < int(w) < 40)):
                v = COUNT.get(w) or int(w)
                c[M_OF[nx] + roman_j(v)] += 1
    return c


def main():
    docs = {d["id"]: d for d in json.load(open(BASE / "data63" / "units63.json"))["docs"]}
    pools = {"ROM": rom_pool(docs["richmond_inventories"]["units"]),
             "ARA": ara_pool(docs["durham_accounts"]["units"]),
             "ABBR": abbr_pool(sum((docs[k]["units"] for k in ("forme_of_cury", "good_huswife_1587", "widowes_treasure_1588")), []))}
    out = {"sources": {"ROM": "richmond_inventories (Raine 1853, Surtees 26)", "ARA": "durham_accounts (Raine 1844, Surtees 18)",
                       "ABBR": "forme_of_cury (c.1390), good_huswife_1587, widowes_treasure_1588 -> Latin apothecary abbreviation + Roman count"},
           "pools": {k: dict(v.most_common()) for k, v in pools.items()},
           "summary": {k: {"types": len(v), "tokens": sum(v.values()),
                           "by_length": {n: sum(x for w, x in v.items() if len(w) == n) for n in sorted({len(w) for w in v})},
                           "top10": v.most_common(10)} for k, v in pools.items()}}
    RES.mkdir(exist_ok=True)
    json.dump(out, open(RES / "t2_pools.json", "w"), indent=1)
    for k, s in out["summary"].items():
        print(k, s["types"], "types", s["tokens"], "tokens; by length", s["by_length"], "; top", s["top10"])


if __name__ == "__main__":
    main()
