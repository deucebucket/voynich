#!/usr/bin/env python3
"""Round 99: add the Symbol Lab sets 'Alchemical signs (Unicode)', 'Alchemical signs (dated, pre-1450)',
'Alchemical signs (dated, later)' to data32/symbollab_sets.json (replaced in place if already present).
Unicode = data32 alchemical block (Noto Sans Symbols, OFL) + the 7 planet/metal signs from data32/planetary_zodiac."""
import json
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
P = BASE / "data32/symbollab_sets.json"
sets = json.load(open(P))
by = {s["set_id"]: s for s in sets}
METALS = {"u2609", "u263D", "u2640", "u2642", "u2643", "u2644", "u263F"}
uni = [dict(it, id="alchemical_unicode." + it["id"].split(".")[-1]) for it in by["alchemical"]["items"]]
uni += [dict(it, id="alchemical_unicode." + it["id"].split(".")[-1], date=it["date"] + "; used by Unicode for the metal (U+1F700 block notes)")
        for it in by["planetary_zodiac"]["items"] if it["id"].split(".")[-1] in METALS]
new = [dict(set_id="alchemical_unicode", name="Alchemical signs (Unicode)", items=uni,
            note="U+1F700-1F773 + 7 planet/metal signs; Noto Sans Symbols (SIL OFL 1.1); forms compiled from 17th-18th c. tables (round 99)")]
for f in ("symbollab_set_pre1450.json", "symbollab_set_later.json"):
    new.append(json.load(open(BASE / "data99/alchemical_dated" / f)))
ids = {s["set_id"] for s in new}
sets = [s for s in sets if s["set_id"] not in ids] + new
json.dump(sets, open(P, "w"), indent=1, ensure_ascii=False)
print([(s["set_id"], len(s["items"])) for s in new])
