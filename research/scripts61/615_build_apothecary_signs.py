#!/usr/bin/env python3
"""Round 61, step 615: handwritten apothecary / weight sign reference set (shapes only).

Cuts signs from cached images of real manuscripts and from Cappelli's hand-drawn tables, binarises each crop
and writes data61/apothecary_hand/{png,svg,index.json,symbollab_set.json,sheet.png}.
Raw images are cached once in data61/apothecary_hand/_raw (untrusted data; network only when a file is missing).
  Wellcome Collection MS.683 (mid 15th c., Italy) and MS.542 (early 15th c., England): IIIF full-size images, Public Domain Mark.
  Cappelli, Lexicon abbreviaturarum (Leipzig 1901), Internet Archive lexiconabbreviat00capp, pp. 419, 423-425 (hand-drawn imitations).
Boxes are in full-resolution image pixels of the cached file ("box"), or in the 1452-px-wide viewing scale for Cappelli pages
(converted with CAPK).
"""
import json, sys, time, urllib.request
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts45"))
from lib45 import mask_to_path, svg_wrap
D = BASE / "data61" / "apothecary_hand"; RAW = D / "_raw"
for s in ("png", "svg"): (D / s).mkdir(parents=True, exist_ok=True)
RAW.mkdir(parents=True, exist_ok=True)
UA = "research-symbol-library/1.0 (low volume)"

def fetch(url, dest):
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size > 0: return dest
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r: dest.write_bytes(r.read())
    time.sleep(1.0); return dest

W = "https://iiif.wellcomecollection.org/image/%s.JP2/full/full/0/default.jpg"
SRC = {  # key: (cached file, source url, manuscript, licence, page_url base)
 "w683_36r": ("w683_0081_full.jpg", W % "b18403931_ms_683_0081"),
 "w542_84r": ("w542_0181_full.jpg", W % "b19608767_MS_542_0181"),
}
CAP = "https://archive.org/download/lexiconabbreviat00capp/page/n%d_w1600.jpg"
for n in (476, 480, 481, 482): SRC["cap%d" % n] = ("capp_n%d.jpg" % n, CAP % n)

WMS683 = dict(manuscript="London, Wellcome Collection, MS.683 (Latin medical recipes, North-East Italy)", date_text="mid 15th century (catalogue)",
              pre1450="partly", licence="Public Domain Mark 1.0 (Wellcome Collection)", page_url="https://wellcomecollection.org/works/t37je3ma/items",
              iiif="https://iiif.wellcomecollection.org/image/b18403931_ms_683_0081.JP2")
WMS542 = dict(manuscript="London, Wellcome Collection, MS.542 (Miscellanea Medica XVI, English textura hand)", date_text="early 15th century (catalogue)",
              pre1450="yes", licence="Public Domain Mark 1.0 (Wellcome Collection)", page_url="https://wellcomecollection.org/works/v5knje8b/items",
              iiif="https://iiif.wellcomecollection.org/image/b19608767_MS_542_0181.JP2")
CAPK = 1734 / 1452.0
def capd(n, pg, date, pre):
    return dict(manuscript="Cappelli, Lexicon abbreviaturarum (Leipzig 1901), p. %s: HAND-DRAWN imitation of a medieval MS form, not a photograph" % pg,
                date_text=date, pre1450=pre, licence="public domain (Cappelli d. 1949; 1901 print), via Internet Archive",
                page_url="https://archive.org/details/lexiconabbreviat00capp/page/n%d" % n, iiif=CAP % n)

# id, sign, name, src key, box (x0,y0,x1,y1), extra, note
ITEMS = [
 ("w683_36r_libra_a", "libra", "libra (lb with bar through the stem)", "w683_36r", (700, 850, 820, 935), WMS683, "f. 36r (Wellcome pencil foliation 36), left col., line 3 ('aa lb ss' of oils)"),
 ("w683_36r_libra_b", "libra", "libra (lb with bar through the stem)", "w683_36r", (2370, 4555, 2440, 4625), WMS683, "f. 36r, right col., 'an lb s' in a plaster recipe"),
 ("w683_36r_libra_d", "libra", "libra (lb with bar through the stem)", "w683_36r", (2080, 4745, 2145, 4815), WMS683, "f. 36r, right col., last line, 'lb s' (half pound)"),
 ("w683_36r_zform_a", "other", "z-form (uncia or drachma, scribe does not visibly distinguish)", "w683_36r", (1450, 860, 1520, 975), WMS683, "f. 36r, left col., 'oli de absinthio z iii'; z-form with long tail"),
 ("w683_36r_zform_b", "other", "z-form (uncia or drachma, scribe does not visibly distinguish)", "w683_36r", (1340, 1140, 1400, 1220), WMS683, "f. 36r, left col., 'z ij' before 'tere'"),
 ("w683_36r_zform_c", "other", "z-form (uncia or drachma, scribe does not visibly distinguish)", "w683_36r", (2930, 4655, 3000, 4735), WMS683, "f. 36r, right col., 'zj' after 'dragaganti'"),
 ("w542_84r_zform_a", "other", "z-form (uncia or drachma, undetermined), textura hand", "w542_84r", (3095, 1635, 3175, 1760), WMS542, "f. 84r (pencil 84), 'Cuminum z.j.' (cumin, one z-unit)"),
 ("w542_84r_zform_b", "other", "z-form (uncia or drachma, undetermined), textura hand", "w542_84r", (1190, 1870, 1285, 1960), WMS542, "f. 84r, 'quart. s. salis z.j. vel s.'"),
 ("w542_84r_zform_d", "other", "z-form (uncia or drachma, undetermined), textura hand", "w542_84r", (2450, 3970, 2530, 4045), WMS542, "f. 84r, 'hermodactili z.ij.'"),
 ("cap419_dramma_xv", "drachma", "una dramma (drachma), Cappelli gloss 'Gewicht, abbr. med.'", "cap476", (40, 1025, 112, 1105), capd(476, "419", "XV (Cappelli)", "partly"), "Cappelli p. 419, left col."),
 ("cap419_dramma_xvf", "drachma", "dramma (drachma), Cappelli gloss 'Gewicht, abbr. med.'", "cap476", (30, 1145, 140, 1285), capd(476, "419", "XV f. = second half of 15th c. (Cappelli)", "partly"), "Cappelli p. 419, left col.; with flanking dots"),
 ("cap425_scrupolo_xv", "scrupulus", "scrupolo (scrupulus), Cappelli gloss 'Gewicht'", "cap482", (60, 775, 125, 840), capd(482, "425", "XV (Cappelli)", "partly"), "Cappelli p. 425, left col."),
 ("cap423_libbre_xvf", "libra", "libbre (libra), Cappelli gloss 'Gewicht'", "cap480", (735, 1615, 815, 1740), capd(480, "423", "XV f. (Cappelli)", "partly"), "Cappelli p. 423, right col."),
 ("cap424_oncia_xv", "uncia", "oncia (uncia), Cappelli gloss 'Gewicht'", "cap481", (95, 2000, 155, 2110), capd(481, "424", "XV (Cappelli)", "partly"), "Cappelli p. 424, left col."),
 ("cap424_unciae_xvf", "uncia", "unciae (uncia), Cappelli gloss 'Gewicht'", "cap481", (95, 2125, 180, 2280), capd(481, "424", "XV f. (Cappelli)", "partly"), "Cappelli p. 424, left col., with dot"),
 ("cap424_uncia_viii", "uncia", "uncia, Cappelli gloss 'Gewicht' (early form)", "cap481", (95, 1725, 220, 1850), capd(481, "424", "VIII (Cappelli)", "yes"), "Cappelli p. 424, left col.; 8th-century form, much earlier than the 15th-century forms"),
]

def binarise(g, x0, y0, x1, y1, is_cap):
    """Otsu on the box plus a margin; keep the components whose centroid is in the box and that are not specks."""
    mg = 0 if is_cap else 30
    X0, Y0 = max(0, x0 - mg), max(0, y0 - mg); X1, Y1 = min(g.shape[1], x1 + mg), min(g.shape[0], y1 + mg)
    reg = g[Y0:Y1, X0:X1].astype(np.float32)
    if not is_cap:   # flatten parchment/paper tone and stains
        bg = cv2.GaussianBlur(reg, (0, 0), 20)
        reg = np.clip(reg / np.maximum(bg, 1) * 200, 0, 255)
    reg = cv2.GaussianBlur(reg, (0, 0), 0.8).astype(np.uint8)
    t, _ = cv2.threshold(reg, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    _, b = cv2.threshold(reg, t * (1.0 if is_cap else 1.0), 255, cv2.THRESH_BINARY_INV)
    if not is_cap: b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(b, 8)
    ins = [i for i in range(1, n) if x0 - X0 <= cen[i][0] <= x1 - X0 and y0 - Y0 <= cen[i][1] <= y1 - Y0]
    keep = np.zeros_like(b)
    if not ins: return keep
    big = max(st[i, 4] for i in ins)
    for i in ins:
        edge = st[i, 0] <= 0 or st[i, 1] <= 0 or st[i, 0] + st[i, 2] >= b.shape[1] or st[i, 1] + st[i, 3] >= b.shape[0]
        if st[i, 4] >= 0.25 * big and not (edge and not is_cap): keep[lab == i] = 255
    return keep

def main():
    items = []; tiles = []
    imcache = {}
    for iid, sign, name, key, box, meta, note in ITEMS:
        fn, url = SRC[key]; f = fetch(url, RAW / fn)
        if key not in imcache: imcache[key] = cv2.imread(str(f), 0)
        g = imcache[key]; is_cap = key.startswith("cap")
        if is_cap: box = tuple(int(round(v * CAPK)) for v in box)
        x0, y0, x1, y1 = box
        m = binarise(g, x0, y0, x1, y1, is_cap)
        if m.sum() == 0: print("EMPTY", iid); continue
        pad = 6; ys, xs = np.where(m > 0)
        mm = np.pad(m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], pad)
        png = 255 - mm
        cv2.imwrite(str(D / "png" / (iid + ".png")), png)
        (D / "svg" / (iid + ".svg")).write_text(svg_wrap(mask_to_path(m)))
        if meta["iiif"].startswith("https://iiif.wellcome"): iurl = "%s/%d,%d,%d,%d/full/0/default.jpg" % (meta["iiif"], x0, y0, x1 - x0, y1 - y0)
        else: iurl = meta["iiif"]
        items.append(dict(id=iid, sign=sign, name=name, manuscript=meta["manuscript"], folio=note.split(",")[0] if note.startswith("f.") else "printed page (see manuscript field)",
                          date_text=meta["date_text"], pre1450=meta["pre1450"], image_url=iurl, page_url=meta["page_url"], licence=meta["licence"],
                          box=[x0, y0, x1, y1], note=note))
        tiles.append((iid, sign, png))
    (D / "index.json").write_text(json.dumps(items, indent=1, ensure_ascii=False))
    ss = dict(set_id="apothecary_handwritten", name="Apothecary signs (handwritten)", items=[
        dict(id="apothecary_handwritten.%s" % it["id"], name=it["name"], svg_path="../data61/apothecary_hand/svg/%s.svg" % it["id"],
             meaning={"libra": "libra (pound)", "uncia": "uncia (ounce)", "drachma": "drachma (dram)", "scrupulus": "scrupulus (scruple)"}.get(it["sign"], "ounce or dram (z-form, undetermined)"),
             date="%s [pre1450: %s]" % (it["date_text"], it["pre1450"]), source=it["page_url"]) for it in items])
    (D / "symbollab_set.json").write_text(json.dumps(ss, indent=1, ensure_ascii=False))
    # contact sheet
    cw, ch = 200, 230; cols = 6; rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("L", (cols * cw, rows * ch), 255); dr = ImageDraw.Draw(sh)
    for k, (iid, sign, png) in enumerate(tiles):
        im = Image.fromarray(png); s = min(150 / im.size[0], 150 / im.size[1], 3.0)
        im = im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.LANCZOS)
        cx, cy = (k % cols) * cw, (k // cols) * ch
        sh.paste(im, (cx + (cw - im.size[0]) // 2, cy + 8 + (160 - im.size[1]) // 2))
        dr.text((cx + 6, cy + 175), iid[:30], fill=0); dr.text((cx + 6, cy + 192), sign, fill=0)
        dr.rectangle([cx, cy, cx + cw - 1, cy + ch - 1], outline=170)
    sh.save(D / "sheet.png")
    print(len(items), "items")

if __name__ == "__main__": main()
