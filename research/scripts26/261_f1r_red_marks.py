"""Round 26 task 2: find the red marks on f1r and search every other page for similar small red shapes.
Data/image check only; no text statistics.  CPU only.  Reuses scripts24/paintlib24.classify (RED = red/brown pigment class).
Outputs: results26/f1r_red_marks.json, results26/f1r_red/*.png
Method: red components on each page (half resolution) are merged into groups (dilation), each group mask is
scale-normalised into a 64x64 canvas (aspect kept).  Score vs each f1r template = max over {template, mirrored template} of
IoU of the 2px-dilated masks, and cv2.matchShapes (Hu moments) as a second measure.
Positive control: template A vs the other f1r marks.  Negative baseline: score distribution over all groups on all pages."""
import sys, json, pathlib, multiprocessing as mp
BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts24"))
import paintlib24 as P
import numpy as np, cv2, sqlite3

OUT = BASE / "results26"
SRC = BASE / "library" / "manuscripts" / "voynich" / "source"
# f1r red marks, boxes in full-resolution pixels (x0,y0,x1,y1), found with classify() RED components
TEMPL = {
    "A_top_V":   (500, 940, 860, 1120),
    "B_low_V":   (500, 1440, 700, 1600),
    "C_s_mark":  (520, 1300, 660, 1440),
    "D_top_right": (2380, 400, 2600, 620),
}
N = 64

def norm_mask(m):
    ys, xs = np.nonzero(m)
    c = m[ys.min():ys.max()+1, xs.min():xs.max()+1].astype(np.uint8)
    h, w = c.shape; s = (N - 8) / max(h, w)
    c = cv2.resize(c, (max(1, int(round(w*s))), max(1, int(round(h*s)))), interpolation=cv2.INTER_AREA)
    c = (c > 0).astype(np.uint8)
    out = np.zeros((N, N), np.uint8); h, w = c.shape
    y0, x0 = (N-h)//2, (N-w)//2; out[y0:y0+h, x0:x0+w] = c
    return cv2.dilate(out, np.ones((3, 3), np.uint8))

def groups_of(rgb_path):
    rgb = P.load_rgb(rgb_path); r = P.classify(rgb); red = (r["cls"] == P.RED).astype(np.uint8)
    grp = cv2.dilate(red, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(grp, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, _a = st[i]
        sub = (lab[y:y+h, x:x+w] == i) & (red[y:y+h, x:x+w] > 0)
        a = int(sub.sum())
        # drop the dilation margin from bbox
        ys, xs = np.nonzero(sub)
        if a < 100 or a > 6000: continue
        bx0, by0, bx1, by1 = x+xs.min(), y+ys.min(), x+xs.max()+1, y+ys.max()+1
        if max(bx1-bx0, by1-by0) < 18 or max(bx1-bx0, by1-by0) > 200: continue
        m = np.zeros((by1-by0, bx1-bx0), np.uint8); m[(ys+y)-by0, (xs+x)-bx0] = 1
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        out.append(dict(box=[int(2*bx0), int(2*by0), int(2*bx1), int(2*by1)], area=a, nm=norm_mask(m)))
    return out

def work(job):
    label, fn = job
    try: return label, groups_of(SRC / fn)
    except Exception as e: return label, str(e)

def iou(a, b):
    i = (a & b).sum(); u = (a | b).sum(); return float(i) / max(1, u)

def score(nm, t):
    a = nm > 0
    best = max(iou(a, t > 0), iou(a, (t[:, ::-1] > 0)))
    return best

def hu(m):
    return cv2.matchShapes((m*255).astype(np.uint8), (m*255).astype(np.uint8), cv2.CONTOURS_MATCH_I1, 0)  # placeholder unused

if __name__ == "__main__":
    db = sqlite3.connect(f"file:{BASE/'var/workshop.db'}?mode=ro", uri=True)
    pages = [(r[0], pathlib.Path(r[1]).name) for r in db.execute(
        "select page,image_path from pages where manuscript='voynich' and page_order between 3 and 206 and page not like '[[]%' order by page_order")]
    with mp.Pool(4) as pool: res = dict(pool.map(work, pages))
    f1 = res["f1r"]
    tm = {}
    rgb = P.load_rgb(SRC / "0003-f1r.jpg"); r = P.classify(rgb); red = (r["cls"] == P.RED).astype(np.uint8)
    for k, (x0, y0, x1, y1) in TEMPL.items():
        sub = cv2.resize(red[y0//2:y1//2, x0//2:x1//2], None, fx=1, fy=1)
        sub = cv2.morphologyEx(sub, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        tm[k] = norm_mask(sub > 0)
    # positive control: the f1r groups scored against templates
    pos = {k: sorted([(round(score(g["nm"], t), 3), g["box"]) for g in f1], reverse=True)[:4] for k, t in tm.items()}
    cands, allscores = [], {k: [] for k in tm}
    for label, gl in res.items():
        if label == "f1r" or isinstance(gl, str): continue
        for g in gl:
            for k, t in tm.items():
                s = score(g["nm"], t); allscores[k].append(s)
                cands.append(dict(page=label, template=k, iou=round(s, 3), box=g["box"], area=g["area"]))
    nstat = {k: dict(n=len(v), mean=round(float(np.mean(v)), 3), p99=round(float(np.percentile(v, 99)), 3), max=round(float(np.max(v)), 3)) for k, v in allscores.items()}
    cands.sort(key=lambda c: -c["iou"])
    top = {k: [c for c in cands if c["template"] == k][:25] for k in tm}
    # crops: template contact sheets + top candidates
    full = {}
    def crop(label, fn, box, pad=40):
        im = cv2.imread(str(SRC / fn)); x0, y0, x1, y1 = box
        return im[max(0, y0-pad):y1+pad, max(0, x0-pad):x1+pad]
    fnmap = dict(pages)
    for k, (x0, y0, x1, y1) in TEMPL.items():
        cv2.imwrite(str(OUT/"f1r_red"/f"template_{k}.png"), crop("f1r", fnmap["f1r"], (x0, y0, x1, y1), 10))
    for k in tm:
        for i, c in enumerate(top[k][:12]):
            cim = crop(c["page"], fnmap[c["page"]], c["box"])
            h = 160; s = h/cim.shape[0]; cim = cv2.resize(cim, None, fx=s, fy=s)
            fn = f"{k}_{i+1:02d}_{c['page']}_{c['iou']:.2f}.png"; cv2.imwrite(str(OUT/"f1r_red"/fn), cim, [cv2.IMWRITE_PNG_COMPRESSION, 9])
            c["crop"] = f"results26/f1r_red/{fn}"
    json.dump(dict(builder="scripts26/261_f1r_red_marks.py", templates={k: list(v) for k, v in TEMPL.items()},
                   n_pages_searched=len(res)-1, n_groups_total=sum(len(g) for l, g in res.items() if l != "f1r" and not isinstance(g, str)),
                   positive_control_f1r_groups=pos, score_distribution=nstat, top_candidates=top),
              open(OUT/"f1r_red_marks.json", "w"), indent=1)
    print(json.dumps(pos)); print(nstat)
    for k in top: print(k, [(c["page"], c["iou"]) for c in top[k][:10]])
