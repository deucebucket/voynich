#!/usr/bin/env python3
"""Round 101, set cipher_alphabets_1379_1450: cipher signs of 14th-century papal-curia keys (1363-1379) as printed in Aloys Meister,
Die Geheimschrift im Dienste der päpstlichen Kurie (Paderborn: Schöningh, 1906), archive.org item
diegeheimschrift00meis (Getty Research Institute copy).

Input: 500 dpi grey renders of PDF pages (pdftoppm -r 500 -gray -png -f P -l P diegeheimschrift00meis.pdf DIR/p),
for PDF pages 29, 32, 187-191.  Output (a work dir, not committed): <out>/svg/*.svg, <out>/review/*.png (crop masks
for the by-eye check) and <out>/extraction.json (bbox, page, plaintext column, problems).  1018 builds the set from it.
Each cipher sign is cut from the cipher row; its plaintext value is the letter printed above it by Meister
(nearest letter column).  Signs are Meister's printed sorts (his typeset rendering of the keys), not facsimiles.
Usage: 1017_meister_ciphers.py <renders_dir> <out_work_dir>
"""
import sys, json, pathlib
import cv2, numpy as np

R = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
(OUT / "svg").mkdir(parents=True, exist_ok=True); (OUT / "review").mkdir(parents=True, exist_ok=True)
TH = 150
PAGES = {}

def page(p):
    if p not in PAGES:
        PAGES[p] = cv2.imread(str(R / f"p-{p:03d}.png"), 0)
    return PAGES[p]

def comps(p, y0, y1, x0=0, x1=None, top_max=None):
    g = page(p); x1 = x1 or g.shape[1]
    ink = (g[y0:y1, x0:x1] < TH).astype(np.uint8)
    n, l, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    out = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if a < 12: continue
        if top_max is not None and y0 + y > top_max: continue
        out.append(dict(x0=x0 + x, x1=x0 + x + w, y0=y0 + y, y1=y0 + y + h, mask=(l[y:y + h, x:x + w] == k), a=a))
    return out

def cluster(cs, gap):
    cs = sorted(cs, key=lambda c: c["x0"]); cl = []
    for c in cs:
        if cl and c["x0"] <= max(d["x1"] for d in cl[-1]) + gap: cl[-1].append(c)
        else: cl.append([c])
    return cl

def bbox(cl):
    return min(c["x0"] for c in cl), max(c["x1"] for c in cl), min(c["y0"] for c in cl), max(c["y1"] for c in cl)

def render(cl, p):
    X0, X1, Y0, Y1 = bbox(cl); pad = 10
    m = np.zeros((Y1 - Y0 + 2 * pad, X1 - X0 + 2 * pad), np.uint8)
    for c in cl:
        m[c["y0"] - Y0 + pad:c["y1"] - Y0 + pad, c["x0"] - X0 + pad:c["x1"] - X0 + pad] |= c["mask"].astype(np.uint8)
    return m * 255, (X0, Y0, X1, Y1)

def save(m, name):
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    rev = 255 - m
    cv2.imwrite(str(OUT / "review" / f"{name}.png"), rev)
    cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)   # lossless run-length vertices
    d = []
    for c in cs:
        if cv2.contourArea(c) < 4 and len(c) < 4: continue
        ap = c[:, 0, :]
        d.append("M" + "L".join(f"{p[0]},{p[1]}" for p in ap) + "Z")
    H, W = m.shape
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
           f'<path fill="#000" fill-rule="evenodd" d="{"".join(d)}"/></svg>\n')
    (OUT / "svg" / f"{name}.svg").write_text(svg)
    return len(svg)

def letters_of(p, y0, y1, x0=0, x1=None, top_max=None):
    cl = cluster(comps(p, y0, y1, x0, x1, top_max), 25)
    return [((bbox(c)[0] + bbox(c)[1]) / 2, c) for c in cl]

def pair(p, lrow, crow, labels, keep=None, gap=6):
    """lrow/crow = (y0, y1, x0, x1, top_max). Returns [(label, cluster)] (None cluster if no sign under the label)."""
    L = letters_of(p, *lrow)
    assert len(L) == len(labels), (p, lrow, len(L), len(labels))
    cx = np.array([x for x, _ in L]); pitch = np.median(np.diff(cx)) if len(cx) > 1 else 200
    groups = {i: [] for i in range(len(L))}; stray = []
    for c in cluster(comps(p, *crow), gap):
        X0, X1, _, _ = bbox(c); m = (X0 + X1) / 2; i = int(np.argmin(abs(cx - m)))
        if abs(cx[i] - m) > 0.55 * pitch: stray.append(m); continue
        groups[i].extend(c)
    out = []
    for i, lab in enumerate(labels):
        if keep is not None and lab not in keep: continue
        out.append((lab, groups[i] or None))
    return out, stray

def singles(p, row, gap=12):
    return cluster(comps(p, *row), gap)

def near(p, row, nth, gap=6, sgap=6):
    """The sign printed right after the nth '=' in a bracketed variant note '[... q = SIGN ...]'."""
    cl = cluster(comps(p, *row), gap)
    eq = [i for i, c in enumerate(cl) if len(c) == 2 and all((d["y1"] - d["y0"]) * 3 < (d["x1"] - d["x0"]) for d in c)]
    if sgap == gap: return cl[eq[nth] + 1]
    X0, X1, _, _ = bbox(cl[eq[nth] + 1])          # re-split the picked cluster with a tighter gap (drops a touching ']')
    inside = [c for c in comps(p, *row) if c["x0"] >= X0 and c["x1"] <= X1]
    return [min(inside, key=lambda c: c["x0"])]   # sign is one component; the italic ']' overlaps it in x

AZ20 = list("abcdefghilmnopqrstux")
def band(p, i):
    g = page(p); on = (g < 140).sum(1) > 2; bands = []; y = 0
    while y < len(on):
        if on[y]:
            y0 = y
            while y < len(on) and on[y]: y += 1
            bands.append([y0, y])
        y += 1
    mb = []
    for b in bands:
        if mb and b[0] - mb[-1][1] < 8: mb[-1][1] = b[1]
        else: mb.append(b)
    a, b = mb[i]; return (a - 2, b + 2)

def row(p, i, x0=0, x1=None, top_max=None):
    a, b = band(p, i); return (a, b, x0, x1, top_max)

PRINTED = lambda pdf: pdf - 16      # verified: PDF 187 = printed p. 171, PDF 29 = p. 13
items = []; problems = []

def add(key, kind, label, cl, p, note=None):
    if cl is None:
        problems.append(f"{key} {label}: no sign found under the plaintext column"); return
    m, bb = render(cl, p)
    name = f"{key}.{kind}_{label}".replace(" ", "")
    size = save(m, name)
    items.append(dict(id=name, key=key, kind=kind, plaintext=label, pdf_page=p, printed_page=PRINTED(p),
                      bbox_500dpi=[int(v) for v in bb], svg_bytes=size, note=note))

# ---------------- Lavinde 1379 (Meister 1906, pp. 171-175) ----------------
def key_alpha(key, p, li, ci, labels, keep=None, lx=(0, None), cx=(0, None), ctop=None):
    pr, stray = pair(p, row(p, li, *lx), row(p, ci, cx[0], cx[1], ctop), labels, keep)
    if stray: problems.append(f"{key}: {len(stray)} cipher clusters not under any plaintext column at x={['%d' % s for s in stray]}")
    for lab, cl in pr: add(key, "pt", lab, cl, p)

def key_nulls(key, p, bi, xmin=0, y0=None, min_h=0):
    r = list(row(p, bi, xmin))
    if y0: r[0] = y0
    j = 0
    for cl in singles(p, tuple(r)):
        X0, X1, Y0, Y1 = bbox(cl)
        if max(Y1 - Y0, X1 - X0) < min_h: problems.append(f"{key} null: dropped a {X1-X0}x{Y1-Y0} px mark at x={X0} (print mark, not a sign)"); continue
        j += 1; add(key, "null", str(j), cl, p)

key_alpha("lavinde1379.k01", 187, 12, 13, AZ20)
key_nulls("lavinde1379.k01", 187, 15)
key_alpha("lavinde1379.k02", 187, 18, 19, AZ20)
key_nulls("lavinde1379.k02", 187, 21)
key_alpha("lavinde1379.k03", 187, 24, 25, list("abcdefghiklmnopqrstu"))
key_alpha("lavinde1379.k03", 187, 27, 28, ["x", "y", "z", "et", "con", "etc"])
# key 4: only l, m, n are written with non-letter signs (rest are plain letters, o/p shifted)
b = band(188, 3); mid = (b[0] + b[1]) // 2
pr, _ = pair(188, (b[0], mid, 0, None, None), (mid, b[1], 0, None, None), list("abcdefghiklmnopqrstuxy"), keep={"l", "m", "n"})
for lab, cl in pr: add("lavinde1379.k04", "pt", lab, cl, 188)
key_alpha("lavinde1379.k05", 188, 5, 6, AZ20)
key_nulls("lavinde1379.k05", 188, 8)
add("lavinde1379.k06", "pt", "q", near(188, row(188, 11), 0), 188, "variant of key 5: '[Wie Nr. 5; nur q = ...]'")
key_alpha("lavinde1379.k08", 188, 18, 19, AZ20 + ["y"])
key_nulls("lavinde1379.k08", 188, 21)
add("lavinde1379.k09", "pt", "n", near(188, row(188, 24), 0), 188, "variant of key 1: '[... nur n = ... und r = ...]'")
add("lavinde1379.k09", "pt", "r", near(188, row(188, 24), 1), 188, "variant of key 1")
key_alpha("lavinde1379.k12", 189, 4, 5, AZ20)
key_nulls("lavinde1379.k12", 189, 7)
key_alpha("lavinde1379.k13", 189, 9, 10, list("abcdefghiklmnopqrstuxyz"))
key_alpha("lavinde1379.k14", 189, 26, 27, list("abcdefghiklmnopqrstuxy"))
key_nulls("lavinde1379.k14", 189, 28, 990)
add("lavinde1379.k15", "pt", "y", near(189, row(189, 31), 0), 189, "addition to key 12: '[Wie Nr. 12 und dazu noch y = ... und z = ...]'")
add("lavinde1379.k15", "pt", "z", near(189, row(189, 31), 1), 189, "addition to key 12")
add("lavinde1379.k17", "pt", "y", near(190, row(190, 2), 0), 190, "addition to key 1: '[Wie Nr. 1 und dazu y = ... und z = ...]'")
add("lavinde1379.k17", "pt", "z", near(190, row(190, 2), 1, sgap=1), 190, "addition to key 1")
key_nulls("lavinde1379.k22", 190, 18, 1060, min_h=25)
key_alpha("lavinde1379.k23", 190, 21, 22, list("abcdefghiklmnopqrstuxyz") + ["sign7", "signcon", "signR"])
key_nulls("lavinde1379.k23", 190, 23, 1100, min_h=25)
key_alpha("lavinde1379.k24", 190, 25, 26, list("abcdefghilmnopqrstuxyz"))
key_nulls("lavinde1379.k25", 190, 30, 1070)
key_alpha("lavinde1379.k26", 191, 3, 4, list("aeiou"), lx=(1300, None), cx=(1300, 2100), ctop=760)
key_nulls("lavinde1379.k27", 191, 19, 950, y0=2770, min_h=25)

# ---------------- 14th-c. vowel system with H-arm signs (Meister 1906, p. 13) ----------------
def stacked(key, p, y0, y1, x0, x1, labels, lower=None, letter_h=48, lower_letters=(), upper_x1=None, lower_extra=None, upper_none=()):
    cs = comps(p, y0, y1, x0, x1)
    top = min(c["y0"] for c in cs if c["a"] > 200)
    lets = [c for c in cs if c["y0"] < top + letter_h * 0.6 or (c["y1"] - c["y0"] < 20 and c["y1"] < top + 10)]
    sig = [c for c in cs if c not in lets and (upper_x1 is None or c["x1"] <= upper_x1)]
    L = cluster(lets, 25); cx = np.array([(bbox(c)[0] + bbox(c)[1]) / 2 for c in L])
    assert len(L) == len(labels), (key, len(L), labels, [(bbox(c)[0], bbox(c)[1], bbox(c)[2], bbox(c)[3]) for c in L], top)
    pitch = np.median(np.diff(cx))
    g = {i: [] for i in range(len(L))}
    for c in sig:
        m = (c["x0"] + c["x1"]) / 2; i = int(np.argmin(abs(cx - m)))
        if abs(cx[i] - m) < 0.55 * pitch: g[i].append(c)
    merged = [labels[i] for i, c in enumerate(L) if max(d["y1"] - d["y0"] for d in c) > 75]   # letter+sign printed as one blob
    for i, lab in enumerate(labels):
        if lab in merged:
            problems.append(f"{key} upper {lab}: sign is printed touching the plaintext letter; not separable, skipped"); continue
        if lab in upper_none:
            problems.append(f"{key} upper {lab}: no upper-row sign in Meister (ink there is the top of the lower-row letter); skipped"); continue
        if g[i]: add(key, "upper", lab, g[i], p)
        else: problems.append(f"{key} upper {lab}: no separate sign found")
    if lower:
        ly0, ly1 = lower
        grp = {i: [] for i in range(len(L))}
        lc = comps(p, ly0, ly1, x0, x1)
        if lower_extra:                      # (y0, y1, x0, x1): a lower-row sign that rises into the upper band
            lc = [c for c in lc if c["x0"] < lower_extra[2]] + comps(p, *lower_extra)
        for c in cluster(lc, 6):
            m = (bbox(c)[0] + bbox(c)[1]) / 2; i = int(np.argmin(abs(cx - m)))
            if abs(cx[i] - m) < 0.55 * pitch: grp[i].extend(c)
        for i, lab in enumerate(labels):
            if lab in lower_letters:
                problems.append(f"{key} lower {lab}: Meister prints a plain letter here (letter substitution), not a sign; skipped"); continue
            if grp[i]: add(key, "lower", lab, grp[i], p)
            else: problems.append(f"{key} lower {lab}: nothing printed in lower row")
    return cx

stacked("vatarmc78n6.14c", 29, 2426, 2540, 950, 1800, list("aeiou"), lower=(2565, 2638))
# ---------------- Petrus de Gratia, archbishop of Naples, letter-book 1363-1364 (Meister 1906, p. 16) ----------------
stacked("petrus1363.p25", 32, 660, 783, 740, 1240, list("aeiou"), lower=(815, 881))
stacked("petrus1363.p36", 32, 885, 1008, 740, 1240, list("aeiou"), lower=(1041, 1106))
stacked("petrus1363.p99", 32, 1322, 1444, 740, 1840, list("aeioulmnrs"), lower=(1448, 1542), lower_letters=("l", "r"),
        upper_x1=1700, lower_extra=(1420, 1542, 1700, 1840), upper_none=("r",))

(OUT / "extraction.json").write_text(json.dumps(dict(items=items, problems=problems), indent=1, ensure_ascii=False))
print(len(items), "items;", len(problems), "problems")
for q in problems: print(" -", q)
