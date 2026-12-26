#!/usr/bin/env python3
"""Issues #188 / #183 / #181: masons' marks from Rziha's plates -> data32/masons_marks/, data32/masons_grids/.

Source: Franz Rziha, "Studien ueber Steinmetz-Zeichen", Mittheilungen der k.k. Central-Commission zur Erforschung
und Erhaltung der Kunst- und historischen Denkmale, N.F. vol. 7 (1881, plates 1-28) and vol. 9 (1883, plates 29-68);
Internet Archive scans of the Getty Research Institute copies (mittheilungenns07kkze, mittheilungenns09kkze).
Book edition: Wien, k.k. Hof- und Staatsdruckerei, 1883 (same text and plates; no separate scan found).
Public domain (author d. 1897; 1881/1883 print).  Data only, no Voynich matching.

Usage: python3 scripts32/322_masons_build.py     (needs curl, pdftoppm, numpy, opencv; big files go to var/masons/)
"""
import cv2, numpy as np, json, subprocess, pathlib, importlib, re, sys, os
BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts32"))
seg = importlib.import_module("321_masons_marks")
VAR = BASE / "var" / "masons"; (VAR / "plates").mkdir(parents=True, exist_ok=True)
seg.VAR = VAR
OUT = BASE / "data32"
CHK, W = 1000, 800
IA = "https://archive.org/download/mittheilungenns%s/mittheilungenns%s.pdf"
VOL = {7: ("07", 1881), 9: ("09", 1883)}
SRC = {7: "https://archive.org/details/mittheilungenns07kkze", 9: "https://archive.org/details/mittheilungenns09kkze"}

# (volume, pdf page) -> (printed plate, place/building heading, style period as printed, pre1450 class)
G = "Gothisch (gothic)"; R = "Romanisch (Romanesque)"; B = "Byzantinisch (Byzantine)"; ROM = "Roemisch (Roman)"
REN = "Renaissance"; SPR = "Spaet-Renaissance (late Renaissance)"
PL = {
 (7,139): (1, "St. Stefans-Dom, Wien (incl. master's mark of the pulpit builder)", G), (7,141): (2, "St. Stefans-Dom, Wien", G),
 (7,143): (3, "St. Stefans-Dom, Wien", G), (7,145): (4, "St. Stefans-Dom, Wien", G), (7,147): (5, "St. Stefans-Dom, Wien", G),
 (7,149): (6, "St. Stefans-Dom, Wien; Liebfrauenkirche, Wiener-Neustadt; Kirche am Hof, Wien", G),
 (7,151): (7, "Minoritenkirche, Wien", G), (7,153): (8, "Kirche Maria Stiegen, Wien", G), (7,155): (9, "Kirche Maria Stiegen, Wien", G),
 (7,157): (10, "Pfarrkirche Perchtholdsdorf bei Wien; St. Barbarakirche, Kuttenberg (Boehmen)", G),
 (7,159): (11, "Prag (Dom zu St. Veit)", G), (7,161): (12, "Prag, Dom zu St. Veit", G), (7,163): (13, "Prag, Teynkirche", G),
 (7,165): (14, "Prag, Brunswick-Saeule an der Karlsbruecke", G), (7,167): (15, "Prag, Pulverthurm und sein Meister", G),
 (7,169): (16, "Brunn (Bruenn), Pfarrkirche St. Jakob", G), (7,171): (17, "Brunn (Bruenn), Pfarrkirche St. Jakob; Augustiner-Kirche", G),
 (7,173): (18, "Kolin (Boehmen), St. Bartholomaeus-Kirche", G),
 (7,175): (19, "verschiedene Bauwerke: St. Peterskirche Laun, St. Nikolaikirche Laun, Krumau, Bruex, Iglau St. Jakob, Hohenfurth, Leitmeritz, Maria Feicht (Kaernten), Kirchthurm Charvatek", G),
 (7,177): (20, "verschiedene Bauwerke: Budweis, Bensen, Petschau (Boehmen)", G), (7,179): (21, "verschiedene Bauwerke: Schloss-Capelle zu Sachsen, Altenburg", G),
 (7,181): (22, "Dom zu Kaschau", G), (7,183): (23, "Dom zu Speyer (altgothische Pfeiler)", G), (7,185): (24, "diverse Bauwerke: St. Theobald, Thann", G),
 (7,187): (25, "St. Ulrichs-Kirche, Augsburg", G), (7,189): (26, "Dom zu Meissen", G), (7,191): (27, "Moritzburg, Halle", G),
 (7,193): (28, "St. Martinskirche, Landshut (Bayern)", G),
 (9,353): (29, "Kloster Maulbronn", G), (9,355): (30, "Nuernberg, Hauptzollamt", G), (9,357): (31, "Dom zu Regensburg", G),
 (9,359): (32, "Dom zu Regensburg", G), (9,361): (33, "Dom zu Regensburg", G), (9,363): (34, "Muenster zu Ulm", G),
 (9,365): (35, "Stiftskirche zu Stuttgart", G), (9,367): (36, "Muenster zu Strassburg", G), (9,369): (37, "St. Stefans-Dom, Wien", G),
 (9,371): (38, "St. Stefans-Dom, Wien", G), (9,373): (39, "St. Stefans-Dom, Wien", G), (9,375): (40, "Prag, Dom zu St. Veit", G),
 (9,377): (41, "Prag, Dom zu St. Veit", G), (9,379): (42, "Prag, Karlsbruecke", G), (9,381): (44, "St. Barbarakirche, Kuttenberg (Boehmen)", G),
 (9,383): (45, "Bruenn: Pfarrkirche St. Jacob, Augustiner-Kirche, Domkirche am Franciscaner-Berg", G),
 (9,385): (46, "Dom zu Regensburg", G), (9,387): (47, "Dom zu Regensburg", G), (9,389): (48, "Muenster zu Ulm", G), (9,391): (49, "Muenster zu Ulm", G),
 (9,393): (50, "verschiedene Bauwerke: Frauenhaus, Strassburg", G), (9,395): (51, "verschiedene Bauwerke: Nuernberg", G),
 (9,397): (52, "Heidelberger Schloss", REN), (9,399): (53, "Koenigliches Schloss, Stuttgart", SPR), (9,401): (54, "Orangerie, Dresden", SPR),
 (9,403): (55, "Frauenkirche, Dresden", SPR), (9,405): (56, "Kreuzkirche, Dresden", SPR), (9,407): (57, "Palast Ricardi, Florenz", REN),
 (9,409): (58, "Barbarossabau, Gelnhausen bei Frankfurt a. M.", R), (9,411): (59, "Hambacher Schloss, Pfalz", R), (9,413): (60, "Dom zu Worms; Dom zu Speyer", R),
 (9,415): (61, "sog. Markomannenthurm, Zvikov (Klingenberg), Boehmen", R), (9,417): (62, "Buckelquaderthurm, Bruck a. d. Leitha", R),
 (9,419): (63, "Pfarrkirche, Botzen (Tirol)", R), (9,421): (64, "Buckelquaderthuerme, Pottendorf", R),
 (9,423): (65, "St. Sala in Acri (now next to St Mark's, Venice); Aja Sophia (Constantinople)", B),
 (9,425): (66, "Servianische Mauer, Palatin, Capitol (Rom); Spalato", ROM), (9,427): (67, "Pompeji; Samothrake", ROM),
}
PRE = {G: ("unverified", "Gothic style heading only; the plate does not date the individual marks. Gothic building campaigns run c. 1200-1550, so pre-1450 is not shown for the marks."),
       R: ("yes", "Romanesque style (before c. 1250) as headed by Rziha; per-building date not given on the plate."),
       B: ("yes", "Byzantine-period marks (Hagia Sophia 532-537; Sala in Acri, 13th c. or earlier) as headed by Rziha."),
       ROM: ("yes", "Roman / Hellenistic-Roman antiquity (Servian wall, Pompeii, Samothrace) as headed by Rziha."),
       REN: ("no", "Renaissance (16th c. buildings) as headed by Rziha; later than 1450."),
       SPR: ("no", "Late Renaissance (c. 1550-1650) as headed by Rziha; later than 1450.")}
LICENCE = "Public domain (Rziha d. 1897; 1881/1883 print). Scan: Internet Archive, Getty Research Institute copy."

def ensure():
    for v, (nn, yr) in VOL.items():
        p = VAR / f"ia{nn}.pdf"
        if not p.exists(): subprocess.run(["curl", "-sL", "-o", str(p), IA % (nn, nn)], check=True)
    for (v, pg) in list(PL) + [(9, 429)]:
        f = VAR / "plates" / f"v{VOL[v][0]}_{pg}.png"
        if not f.exists():
            subprocess.run(["pdftoppm", "-f", str(pg), "-l", str(pg), "-r", "200", "-gray", "-singlefile", "-png", str(VAR / f"ia{VOL[v][0]}.pdf"), str(f)[:-4]], check=True)

def to_svg(mask):
    """binary mask (h x w) -> 1000x1000 svg, glyph fitted to 800x800, centred; filled outline path (evenodd)."""
    h, w = mask.shape; s = W / max(h, w)
    ox, oy = (CHK - w * s) / 2, (CHK - h * s) / 2
    pad = cv2.copyMakeBorder(mask, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=0)
    cs, hier = cv2.findContours(pad, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    d = []
    for c in cs:
        if len(c) < 3 or cv2.contourArea(c) < 6: continue
        c = cv2.approxPolyDP(c, 0.9, True)[:, 0, :].astype(float) - 2
        d.append("M" + "L".join("%.1f %.1f" % (ox + (x + .5) * s, oy + (y + .5) * s) for x, y in c) + "Z")
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CHK} {CHK}" width="{CHK}" height="{CHK}"><path fill="#000" fill-rule="evenodd" d="{"".join(d)}"/></svg>\n'

def to_png(mask, out, px=128):
    h, w = mask.shape; side = max(h, w); s = int(side * 1.25)
    sq = np.zeros((s, s), np.uint8); y0, x0 = (s - h) // 2, (s - w) // 2; sq[y0:y0+h, x0:x0+w] = mask * 255
    a = cv2.resize(sq, (px, px), interpolation=cv2.INTER_AREA)
    rgba = np.zeros((px, px, 4), np.uint8); rgba[..., 3] = a
    cv2.imwrite(str(out), rgba)

def marks():
    d = OUT / "masons_marks"; (d / "svg").mkdir(parents=True, exist_ok=True); (d / "png").mkdir(exist_ok=True)
    items = []; report = []
    for (v, pg), (tf, place, style) in PL.items():
        f = VAR / "plates" / f"v{VOL[v][0]}_{pg}.png"
        g, labels, mk = seg.plate(f)
        mk = [k for k in mk if k["mask"].sum() > 300 and max(k["mask"].shape) >= 40]
        nums = [int(k["label"]["text"]) for k in mk if k["label"] and len(k["label"]["text"]) >= 2]
        med = float(np.median(nums)) if nums else None
        cls, why = PRE[style]
        yr = VOL[v][1]
        for i, k in enumerate(mk, 1):
            nr = None
            if k["label"] and len(k["label"]["text"]) >= 2 and med is not None and abs(int(k["label"]["text"]) - med) <= 25: nr = int(k["label"]["text"])
            mid = f"rziha.t{tf:02d}.{i:02d}"
            m = k["mask"]
            (d / "svg" / f"{mid}.svg").write_text(to_svg(m)); to_png(m, d / "png" / f"{mid}.png")
            items.append(dict(id=mid, name=f"Masons' mark, Rziha Taf. {tf}, no. {i}" + (f" (printed Nr. {nr})" if nr else ""),
                meaning=None, rziha_plate=tf, rziha_index_on_plate=i, rziha_printed_nr_ocr=nr,
                place=place, lodge_or_grid=None, date=dict(text=style + " (style period as headed on plate; no calendar date)", start=None, end=None),
                pre1450=cls, pre1450_basis=why, region="Central Europe", source_volume=f"Mittheilungen der k.k. Central-Commission, N.F. {v} ({yr})",
                source_page_pdf=pg, source_url=SRC[v], licence=LICENCE, svg=f"masons_marks/svg/{mid}.svg", png=f"masons_marks/png/{mid}.png",
                note="Auto-segmented from the plate scan; Nr. is tesseract OCR of the printed number (null if unreadable)."))
        report.append((tf, pg, len(mk), len(nums)))
    return items, report

GRIDS = [("I", 30, 150, 270, 395, "Quadratur: Urspruengsquadrat (diamond), 4 triangles"), ("Ia", 275, 150, 520, 395, "Quadratur, first subdivision"),
 ("Ib", 525, 150, 765, 395, "Quadratur, second subdivision"), ("Ic", 775, 150, 1000, 395, "Quadratur, circle-bound fine grid"),
 ("II", 50, 440, 255, 625, "Triangulatur: equilateral triangle"), ("IIa", 295, 440, 505, 625, "Triangulatur, first subdivision (4 triangles)"),
 ("IIb", 545, 440, 755, 625, "Triangulatur, second subdivision (9 triangles)"), ("IIc", 780, 440, 1000, 640, "Triangulatur, star polygon of triangles"),
 ("III", 0, 715, 222, 955, "Vierpass (quatrefoil of four circles)"), ("IIIa", 222, 715, 442, 955, "Vierpass with inscribed square"),
 ("IIIb", 445, 715, 675, 955, "Vierpass, rotated / eight-fold"), ("IIIc", 0, 950, 440, 1410, "Vierpass, large construction"),
 ("IV", 780, 715, 1010, 955, "Dreipass (trefoil of three circles)"), ("IVa", 615, 945, 1050, 1405, "Dreipass, large construction")]

PALE = {'Ic', 'IIIb', 'IIIc', 'IV', 'IVa'}   # very pale / dense on the scan: lower ink threshold (noisier outlines)

def grids():
    d = OUT / "masons_grids"; (d / "svg").mkdir(parents=True, exist_ok=True); (d / "png").mkdir(exist_ok=True)
    g = cv2.imread(str(VAR / "plates" / "v09_429.png"), 0); H, Wd = g.shape; sc = Wd / 1100
    bg = cv2.resize(cv2.medianBlur(cv2.resize(g, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), 31), (Wd, H))
    dd = cv2.subtract(bg, cv2.GaussianBlur(g, (0, 0), 1.2))
    items = []
    for key, x0, y0, x1, y1, desc in GRIDS:
        keep = None
        for t in (8 if key in PALE else 14,):   # grid lines are pale (sheet shading is removed by the background subtraction)
            c = (dd[int(y0*sc):int(y1*sc), int(x0*sc):int(x1*sc)] > t).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(c, 8)
            k2 = np.zeros_like(c)
            for i in range(1, n):
                if max(st[i][2], st[i][3]) >= 45: k2[lab == i] = 1
            if k2.sum() > 1500: keep = k2; break
        ys, xs = np.nonzero(keep); keep = keep[ys.min():ys.max()+1, xs.min():xs.max()+1]
        keep = cv2.dilate(keep, np.ones((3, 3), np.uint8))
        mid = f"rziha.schluessel.{key}"
        (d / "svg" / f"{mid}.svg").write_text(to_svg(keep)); to_png(keep, d / "png" / f"{mid}.png", 192)
        items.append(dict(id=mid, name=f"Rziha General-Schluessel {key}", meaning=desc, rziha_plate=68, grid_key=key,
            date=dict(text="19th-c. reconstruction of lodge geometry (Rziha 1881/83); not a dated medieval drawing", start=None, end=None), pre1450="unverified",
            pre1450_basis="Rziha's theory of the 14 key figures (Quadratur, Triangulatur, Vierpass, Dreipass); whether lodges used them before 1450 is his claim, not shown here.",
            source_volume="Mittheilungen der k.k. Central-Commission, N.F. 9 (1883)", source_page_pdf=429, source_url=SRC[9], licence=LICENCE,
            svg=f"masons_grids/svg/{mid}.svg", png=f"masons_grids/png/{mid}.png"))
    return items

def merge_sets(sets, mi, gi):
    def conv(its): return [dict(id=i["id"], name=i["name"], svg_path=i["svg"], meaning=i["meaning"] or "", date=i["date"]["text"] + f" [pre1450: {i['pre1450']}]", source=i["source_url"]) for i in its]
    sets = [s for s in sets if s["set_id"] not in ("masons_marks", "masons_grids")]
    sets.append(dict(set_id="masons_marks", name="Masons' marks (Steinmetzzeichen), Rziha 1881/1883 plates", items=conv(mi)))
    sets.append(dict(set_id="masons_grids", name="Masons' lodge grids (Rziha's 14 General-Schluessel)", items=conv(gi)))
    return sets

if __name__ == "__main__":
    ensure()
    mi, rep = marks(); gi = grids()
    cnt = {}
    for i in mi: cnt[i["pre1450"]] = cnt.get(i["pre1450"], 0) + 1
    meta = dict(source="Rziha, Studien ueber Steinmetz-Zeichen (Mittheilungen der k.k. Central-Commission N.F. 7 and 9)", licence=LICENCE, n_marks=len(mi), pre1450_counts=cnt,
                plates_covered=len(rep), per_plate=[dict(plate=a, pdf_page=b, marks=c, numbers_read=d) for a, b, c, d in rep])
    (OUT / "masons_marks" / "index.json").write_text(json.dumps(dict(meta=meta, items=mi), ensure_ascii=False, indent=1))
    (OUT / "masons_grids" / "index.json").write_text(json.dumps(dict(meta=dict(source=meta["source"], licence=LICENCE, n_grids=len(gi)), items=gi), ensure_ascii=False, indent=1))
    sp = OUT / "symbollab_sets.json"
    sp.write_text(json.dumps(merge_sets(json.loads(sp.read_text()), mi, gi), ensure_ascii=False, indent=1))
    print(len(mi), "marks", cnt, len(gi), "grids")
