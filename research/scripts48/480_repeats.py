#!/usr/bin/env python3
"""Round 48 Part 0: documented picture repeats and pharmaceutical fragment labels.

Reads the voynich.nu quire pages fetched 2026-11-21 (docs/history/sources/voynich_nu_pharma/*_index.txt,
R. Zandbergen) and the ZL transliteration.  Writes results48/repeats.json:
  links      pharma fragment -> herbal page (tier same / similar)
  herbal_pairs  herbal page <-> herbal page notes
  labels     per pharma fragment: its @Lf/+Lf label words (ZL <!n> comment, or order-assigned)
No text statistic is computed here."""
import collections
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "docs" / "history" / "sources" / "voynich_nu_pharma"
ZL = BASE / "ledger" / "sources" / "voynich_nu_transliterations" / "ZL3b-n.txt"
OUT = BASE / "results48" / "repeats.json"
PAGE = r"f\d+[rv]\d?"
PHARMA = {"f88r", "f88v", "f89r1", "f89r2", "f89v1", "f89v2", "f99r", "f99v", "f100r", "f100v", "f101r", "f101v",
          "f101r1", "f101v1", "f101v2", "f102r1", "f102r2", "f102v1", "f102v2"}


def sections(txt):
    """split a quire page text into {page: text} at the page headers (a page id line followed by the scan link)."""
    lines = txt.split("\n")
    out, cur = collections.OrderedDict(), None
    for i, ln in enumerate(lines):
        s = ln.strip()
        nxt = " ".join(x.strip() for x in lines[i + 1:i + 3])
        if re.fullmatch(PAGE, s) and ">>Link to 2014 scan" in nxt:
            cur = s
            out.setdefault(cur, "")
            continue
        if cur:
            out[cur] += ln + "\n"
    return out


def main():
    links, herbal_pairs, rows = [], [], {}
    for f in sorted(SRC.glob("q*_index.txt")):
        q = f.stem.split("_")[0]
        secs = sections(f.read_text())
        for pg, body in secs.items():
            flat = re.sub(r"\s+", " ", body)
            # pharma fragment rows (fragment numbers per row)
            for m in re.finditer(rf"({PAGE}), row (\d+) ((?:\d+ (?:\* )?)+)", flat):
                rows.setdefault(m.group(1), []).append([int(x) for x in re.findall(r"\d+", m.group(3))])
            for m in re.finditer(rf"Fragment (\d+) (appears to be the same plant as on|shows some similarity with the plant on) ({PAGE})(?: and with the plant on ({PAGE}))?", flat):
                tier = "same" if "same" in m.group(2) else "similar"
                for h in [m.group(3), m.group(4)]:
                    if h:
                        links.append({"pharma_page": pg, "fragment": int(m.group(1)), "herbal_page": h, "tier": tier,
                                      "source": f"https://www.voynich.nu/{q}/index.html", "note": m.group(0)})
            # herbal page notes comparing with another herbal page
            for pat in [rf"same plant as on ({PAGE})", rf"similar to the plant on ({PAGE})(?: and the bottom plant on ({PAGE}))?",
                        rf"leaves similar to those on ({PAGE})", rf"leaves are similar to those on ({PAGE})",
                        rf"flower is similar \(yet dark instead of light\) to that of ({PAGE})", rf"bulbs are very similar to those on ({PAGE})"]:
                for m in re.finditer(pat, flat):
                    for h in m.groups():
                        if h and h != pg and pg not in PHARMA and h not in PHARMA:
                            herbal_pairs.append({"page": pg, "partner": h, "note": m.group(0), "source": f"https://www.voynich.nu/{q}/index.html"})
    # dedupe herbal pairs as unordered
    seen, hp = set(), []
    for p in herbal_pairs:
        k = tuple(sorted([p["page"], p["partner"]]))
        if k not in seen:
            seen.add(k); hp.append(p)
    # fragment numbers per pharma page
    rows = {k: v for k, v in rows.items()}
    frag_pages = {k: [n for r in v for n in r] for k, v in rows.items()}
    # ZL labels
    lab = collections.OrderedDict()
    for line in open(ZL, encoding="utf-8", errors="replace"):
        m = re.match(rf"^<({PAGE})\.(\d+),([@+])(L\w)>\s+(.*)$", line.rstrip("\n"))
        if not m:
            continue
        pg, n, _, lt, rest = m.groups()
        c = re.match(r"<!(\d+)([a-z]?)>", rest)
        frag = int(c.group(1)) if c else None
        raw = re.sub(r"<[^>]*>", "", rest)
        raw = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", raw)          # [a:b] -> first reading
        raw = re.sub(r"[{}]", "", raw)
        raw = re.sub(r"[^a-z.,]", "", raw)
        words = [w for w in re.split(r"[.,]", raw) if w]
        if "," in raw:                                          # uncertain space: also keep the joined form
            words += [w for w in raw.split(".") if "," in w and w.replace(",", "")]
            words = [w.replace(",", "") for w in words]
        lab.setdefault(pg, []).append({"locus": int(n), "type": lt, "frag_comment": frag, "raw": rest, "words": words})
    labels = []
    for pg, items in lab.items():
        if pg not in frag_pages:
            continue
        lf = [x for x in items if x["type"] == "Lf"]
        has_c = any(x["frag_comment"] is not None for x in lf)
        # uncommented labels -> the fragments not covered by a comment, in order, if the counts match
        covered = {x["frag_comment"] for x in lf if x["frag_comment"] is not None}
        free_fr = [n for n in frag_pages[pg] if n not in covered]
        free_lab = [x for x in lf if x["frag_comment"] is None]
        order_ok = len(free_lab) == len(free_fr) and len(free_lab) > 0
        k = 0
        for i, x in enumerate(lf):
            if x["frag_comment"] is not None:
                fr, how = x["frag_comment"], "zl_comment"
            elif order_ok:
                fr, how = free_fr[k], "order_assigned"; k += 1
            else:
                fr, how = None, "unassigned"
            labels.append({"pharma_page": pg, "locus": x["locus"], "fragment": fr, "assigned_by": how, "words": x["words"], "raw": x["raw"]})
    # attach label words to links
    by_frag = collections.defaultdict(list)
    for x in labels:
        if x["fragment"] is not None:
            by_frag[(x["pharma_page"], x["fragment"])].append(x)
    for l in links:
        xs = by_frag.get((l["pharma_page"], l["fragment"]), [])
        if not xs:   # fragment comment may sit on a label of another panel of the same foldout (f101r1/f101v2 naming)
            xs = [x for (p, fr), v in by_frag.items() for x in v if fr == l["fragment"]]
        l["label_words"] = sorted({w for x in xs for w in x["words"]})
        l["label_assigned_by"] = sorted({x["assigned_by"] for x in xs})
        l["label_pages"] = sorted({x["pharma_page"] for x in xs})
    out = {"built_by": "scripts48/480_repeats.py", "issue": [105, 106, 143],
           "note": "voynich.nu notes are Zandbergen's (with Petersen's fragment numbers); 'same' and 'similar' are his tiers.",
           "n_links": len(links), "n_links_same": sum(l["tier"] == "same" for l in links),
           "links": links, "herbal_pairs": hp, "fragment_rows": rows, "labels": labels}
    OUT.parent.mkdir(exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    print(len(links), "links;", out["n_links_same"], "same;", len(hp), "herbal pairs;", len(labels), "fragment labels")
    for l in links:
        print(l["pharma_page"], l["fragment"], l["tier"], l["herbal_page"], l["label_words"], l["label_assigned_by"])
    for p in hp:
        print("HH", p["page"], p["partner"], "|", p["note"])
    print(collections.Counter(x["assigned_by"] for x in labels))
    print({k: len(v) for k, v in frag_pages.items()})


if __name__ == "__main__":
    main()
