# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 100 section 8 (exploratory): X / saltire (primary) and Y / fork (secondary) motifs.
8a: by-eye labels on all Hudd and Rziha marks (pass 1) + blind 20% second pass -> frequencies pre-1450 vs later, kappa;
    plus a mechanical cross-check: a skeleton detector of 4-arm diagonal crossings (saltire junctions) and 3-arm forks.
8c: X-like and Y-like signs on the Voynich side: EVA x, v, @172 and the f57v ring signs in the ZL transliteration
    (counts, pages, word / line position), the same detector on every v2 master, ring crop, data56 trace and alchemical sign,
    and data56 objects whose by-eye description names an X / cross / fork / Y / V.
Shapes and counts only; no meaning is assigned to any glyph or mark."""
import collections, json, re
from pathlib import Path
import numpy as np, cv2
from PIL import Image
import lib100d as D

BASE = D.BASE; OUT = D.OUT
ZL = BASE / "ledger/sources/voynich_nu_transliterations/ZL3b-n.txt"


# ------------------------------------------------------------------ mechanical detector
def junction_arms(sk, r0=6, r1=10):
    """per junction cluster: list of arm angles (deg, 0 = right, ccw), measured on the skeleton ring r0..r1 px out."""
    A = D.crossings(sk); jn = (A >= 3).astype(np.uint8)
    n, lab = cv2.connectedComponents(jn, connectivity=8)
    ys, xs = np.nonzero(sk); out = []
    for i in range(1, n):
        cy, cx = np.argwhere(lab == i).mean(0)
        d = np.hypot(ys - cy, xs - cx); sel = (d >= r0) & (d <= r1)
        if sel.sum() < 3: continue
        ring = np.zeros_like(jn); ring[ys[sel], xs[sel]] = 1
        m, rl = cv2.connectedComponents(ring, connectivity=8)
        angs = []
        for j in range(1, m):
            py, px = np.argwhere(rl == j).mean(0); angs.append(float(np.degrees(np.arctan2(-(py - cy), px - cx)) % 360))
        out.append(sorted(angs))
    return out


def classify(angs, tol=25):
    """4 arms all near the diagonals -> 'saltire'; 4 near the axes -> 'plus'; 3 arms with one near vertical and the other
    two on the opposite side, spread 30-120 deg -> 'fork'.  Else None."""
    def near(a, targets): return min(min(abs(a - t), 360 - abs(a - t)) for t in targets) <= tol
    if len(angs) == 4:
        if all(near(a, (45, 135, 225, 315)) for a in angs): return "saltire"
        if all(near(a, (0, 90, 180, 270)) for a in angs): return "plus"
    if len(angs) == 3:
        for stem in angs:
            if near(stem, (90, 270)):
                arms = [a for a in angs if a != stem]
                opp = (stem + 180) % 360
                dev = [((a - opp + 180) % 360) - 180 for a in arms]
                if all(abs(x) >= 12 for x in dev) and dev[0] * dev[1] < 0 and 30 <= abs(dev[0] - dev[1]) <= 120: return "fork"
    return None


def detect(mask):
    sk = D.skeleton(mask)
    if sk is None: return dict(saltire=0, plus=0, fork=0)
    c = collections.Counter(classify(a) for a in junction_arms(sk))
    return dict(saltire=c["saltire"], plus=c["plus"], fork=c["fork"])


def rgba_mask(p):
    a = np.array(Image.open(p).convert("RGBA")); return (a[..., 3] > 100) & (a[..., :3].mean(-1) < 128)


# ------------------------------------------------------------------ 8a
def kappa(a, b):
    labs = sorted(set(a) | set(b)); n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labs)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def marks_section():
    items = {i["id"]: i for i in json.load(open(OUT / "motif_items.json"))["items"]}
    p1 = {r["id"]: r for r in json.load(open(OUT / "motif_labels_pass1.json"))}
    p2 = {r["id"]: r for r in json.load(open(OUT / "motif_labels_pass2_blind.json"))}
    def period(i):
        if i["corpus"] == "hudd":
            return "undated" if not i.get("year") else ("pre1450" if i["year"] < 1450 else "later")
        v = str(i.get("pre1450")).lower(); return "pre1450" if v in ("yes", "true") else ("later" if v in ("no", "false") else "unverified (Gothic)")
    res = {}
    for corpus in ("hudd", "rziha"):
        for per in ("pre1450", "later", "undated", "unverified (Gothic)", "all"):
            ids = [k for k, i in items.items() if i["corpus"] == corpus and (per == "all" or period(i) == per)]
            if not ids: continue
            row = dict(n=len(ids))
            for mot in ("X", "Y"):
                lab = [p1[k]["has_" + mot] for k in ids]
                yes = [k for k in ids if p1[k]["has_" + mot] == "yes"]
                row[mot] = dict(yes=len(yes), unclear=lab.count("unclear"), share_yes=len(yes) / len(ids),
                                share_yes_or_unclear=(len(yes) + lab.count("unclear")) / len(ids),
                                pos=collections.Counter(p1[k][mot.lower() + "_pos"] for k in yes),
                                context=collections.Counter(p1[k][mot.lower() + "_context"] for k in yes))
                if mot == "X": row[mot]["kind"] = collections.Counter(p1[k]["x_kind"] for k in yes)
            res["%s|%s" % (corpus, per)] = row
    # Fisher-style comparison pre vs later (two-sided, exact via hypergeometric) for X yes
    from math import comb
    def fisher(a, b, c, d):
        n = a + b + c + d; r1 = a + b; c1 = a + c
        p0 = comb(r1, a) * comb(n - r1, c1 - a) / comb(n, c1)
        ps = [comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1) for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1)]
        return float(sum(p for p in ps if p <= p0 * (1 + 1e-9)))
    tests = {}
    for corpus in ("hudd", "rziha"):
        for mot in ("X", "Y"):
            a_ = res.get("%s|pre1450" % corpus); b_ = res.get("%s|later" % corpus)
            if a_ and b_:
                a, b = a_[mot]["yes"], a_["n"] - a_[mot]["yes"]; c, d = b_[mot]["yes"], b_["n"] - b_[mot]["yes"]
                tests["%s %s pre vs later" % (corpus, mot)] = dict(pre="%d/%d" % (a, a + b), later="%d/%d" % (c, c + d), fisher_p=fisher(a, b, c, d))
    agree = {}
    for mot in ("X", "Y"):
        ids = [k for k in p2]
        a = [p1[k]["has_" + mot] for k in ids]; b = [p2[k]["has_" + mot] for k in ids]
        ab = [x == "yes" for x in a]; bb = [x == "yes" for x in b]
        agree[mot] = dict(n=len(ids), raw_agreement_3way=sum(x == y for x, y in zip(a, b)) / len(ids), kappa_3way=kappa(a, b),
                          raw_agreement_yes_vs_rest=sum(x == y for x, y in zip(ab, bb)) / len(ids), kappa_yes_vs_rest=kappa(ab, bb),
                          pass1_yes=sum(ab), pass2_yes=sum(bb), both_yes=sum(x and y for x, y in zip(ab, bb)))
    # mechanical detector on every mark, compared with the by-eye label
    mech = {}; rows = []
    for k, i in items.items():
        p = BASE / ("data31/merchant_marks/marks/%s.png" % k.split(":")[1] if i["corpus"] == "hudd" else "data32/masons_marks/png/%s.png" % k)
        d = detect(rgba_mask(p)); rows.append(dict(id=k, **d))
        mech[k] = d
    det = {}
    for corpus in ("hudd", "rziha"):
        ks = [k for k in items if items[k]["corpus"] == corpus]
        for mot, key in (("X", "saltire"), ("Y", "fork")):
            eye = np.array([p1[k]["has_" + mot] == "yes" for k in ks]); mm = np.array([mech[k][key] > 0 for k in ks])
            det["%s %s" % (corpus, mot)] = dict(eye_yes=int(eye.sum()), detector_yes=int(mm.sum()), both=int((eye & mm).sum()),
                                                kappa=kappa(list(eye), list(mm)))
    return dict(frequencies=res, pre_vs_later=tests, blind_agreement=agree, detector_vs_eye=det), rows


# ------------------------------------------------------------------ 8c Voynich side
def zl_lines():
    out = []
    for ln in ZL.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"<(f\w+)\.(\w+),([^>]*)>\s*(.*)", ln)
        if not m: continue
        page, line, loc, txt = m.groups()
        txt = re.sub(r"<![^>]*>", "", txt); txt = re.sub(r"<[^>]*>", "", txt)
        txt = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", txt)           # first reading of alternatives
        txt = re.sub(r"[{}']", "", txt)
        words = [w for w in re.split(r"[.,]", txt) if w]
        out.append(dict(page=page, line=line, loc=loc, words=words))
    return out


def glyphs_of(w): return re.findall(r"@\d+;|[a-z]", w)


def voynich_text():
    L = zl_lines(); res = {}
    for tgt in ("x", "v", "@172;", "@169;", "@170;", "@171;"):
        occ = []
        for l in L:
            for wi, w in enumerate(l["words"]):
                g = glyphs_of(w)
                for gi, c in enumerate(g):
                    if c != tgt: continue
                    occ.append(dict(page=l["page"], line=l["line"], loc=l["loc"][:2],
                                    word_pos=("alone" if len(g) == 1 else "initial" if gi == 0 else "final" if gi == len(g) - 1 else "medial"),
                                    line_pos=("first" if wi == 0 else "last" if wi == len(l["words"]) - 1 else "inner"), word=w))
        res[tgt] = dict(n=len(occ), pages=collections.Counter(o["page"] for o in occ).most_common(),
                        locus=collections.Counter(o["loc"] for o in occ), word_pos=collections.Counter(o["word_pos"] for o in occ),
                        line_pos=collections.Counter(o["line_pos"] for o in occ), examples=[o["word"] + " (" + o["page"] + "." + o["line"] + ")" for o in occ[:12]])
    ntok = sum(len(glyphs_of(w)) for l in L for w in l["words"])
    res["_total_glyphs"] = ntok
    return res


def voynich_shapes():
    out = {}
    _, ext = D.L99.masters()
    out["v2_masters"] = {m["name"]: detect(m["mask"]) for m in ext}
    ring = D.L99.ring_signs()
    out["f57v_ring_crops"] = {r["id"] + " " + r["code"]: detect(r["mask"]) for r in ring}
    out["f1r_red"] = {r["id"]: detect(r["mask"]) for r in D.L99.f1r_red()}
    d56 = {}
    for f in sorted((BASE / "data56/objects/svg").glob("*.svg")):
        try: d56[f.stem] = detect(D.T.svg_mask(f, 600))
        except Exception: pass
    out["data56_traces"] = d56
    alch = {}
    for i in D.L99.unicode_set(): alch[i["key"] + " " + i["name"]] = detect(D.T.svg_mask(i["svg"], 300))
    for i in D.L99.dated_sets(): alch[i["key"] + " " + str(i["sign"])] = detect(D.L99.ref_mask(i))
    out["alchemical"] = alch
    cat = json.load(open(BASE / "data56/objects/catalogue_eye.json"))["entries"]
    pat = re.compile(r"\b(X|x-shaped|X-shaped|saltire|crossed|crossing|criss-cross|lattice|fork|forked|Y-shaped|Y|V-shaped|V)\b")
    out["data56_described"] = [dict(id=e["id"], page=e["page"], type=e.get("type"), match=sorted(set(pat.findall(e.get("description", "")))),
                                    description=e.get("description")) for e in cat if pat.search(e.get("description", ""))]
    return out


BY_EYE = [
    dict(id="85v-and-86r-foldout_69", page="f85v/f86r foldout (rosettes)", motif="Y",
         note="toothed small ring (data56 bbox [0.13,0.865,0.18,0.905]); inside it a three-stroke figure: three straight strokes "
              "meeting at one point (one up to the right with a small hook, one to the left, one down to the right), i.e. a Y/V "
              "with a third arm; by eye, round 100",
         owner_pairing="alchemical U+1F709 aqua vitae (Unicode form from 1620-1720 tables; Owner flagged the date himself): "
                       "no period form available (no dated pre-1450 aqua vitae or 'V with terminals' sign in data99 or the period sets)"),
    dict(id="f57v ring-3 position 6", page="f57v", motif="X", note="the sign transcribed x in the ring sequence (lambda-like with a bar); 4 repeats"),
    dict(id="f57v ring-3 position 18", page="f57v", motif="Y", note="@172, seen as Y/lambda; 4 repeats"),
]


def summarise_shapes(sh):
    s = {}
    for grp in ("v2_masters", "f57v_ring_crops", "f1r_red", "data56_traces", "alchemical"):
        d = sh[grp]
        s[grp] = dict(n=len(d), with_saltire=sorted(k for k, v in d.items() if v["saltire"]), with_fork=sorted(k for k, v in d.items() if v["fork"]),
                      with_plus=len([k for k, v in d.items() if v["plus"]]))
    s["data56_described"] = dict(n=len(sh["data56_described"]),
                                 by_term=collections.Counter(t for e in sh["data56_described"] for t in e["match"]))
    return s


def main():
    marks, rows = marks_section()
    text = voynich_text()
    shapes = voynich_shapes()
    json.dump(dict(marks=marks, voynich_text=text, voynich_shapes_summary=summarise_shapes(shapes), voynich_by_eye=BY_EYE),
              open(OUT / "xy_motifs.json", "w"), indent=1, default=lambda o: dict(o) if isinstance(o, collections.Counter) else str(o))
    json.dump(dict(mark_detector=rows, voynich_shapes=shapes), open(OUT / "xy_detector_detail.json", "w"), indent=0)
    print(json.dumps(marks["blind_agreement"], indent=1)); print(json.dumps(marks["pre_vs_later"], indent=1))
    print({k: v["n"] for k, v in text.items() if k != "_total_glyphs"})


if __name__ == "__main__":
    main()
