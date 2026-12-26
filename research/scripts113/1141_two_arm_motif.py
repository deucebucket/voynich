"""Round 113 addendum C (exploratory): census of the "two-armed curl on a base" motif (ADDENDUM113C_TWO_ARM_MOTIF.md).

python3 scripts113/1141_two_arm_motif.py calibrate   # templates, threshold T from jittered synthetic motifs, false alarms
python3 scripts113/1141_two_arm_motif.py census      # all sources -> var/r113/motif113/census.jsonl (resumable)
python3 scripts113/1141_two_arm_motif.py sprig       # locate Owner's sprig crop by normalised cross-correlation
python3 scripts113/1141_two_arm_motif.py stats       # -> results113/two_arm_motif.json
Seed 113. Shapes on a 48 px high skeleton canvas (shape113.place); 8 transforms on the candidate.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import scratch_dir, get_path  # noqa: E402  (portability: no hard-coded paths)
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib113 as L  # noqa: E402
import shape113 as SH  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402
from PIL import Image  # noqa: E402

SEED = 113
H = 48
WORK = L.VAR / "motif113"
CENSUS = WORK / "census.jsonl"
SPRIG = (get_path("sprig_image") or scratch_dir() / "images" / "31.webp")   # reference image, not in git


# ------------------------------------------------------------------ templates
def motif_polylines(b, alpha, r, phi, outward, jitter=None, rng=None):
    """Polylines (list of Nx2 arrays, y down) of one motif: base from (0,0) down, arms up from (0,0)."""
    L0 = 1.0
    lines = []
    if b > 0:
        lines.append(np.array([[0.0, 0.0], [0.0, b * L0]]))
    for side, ln in ((-1, L0), (1, L0 * r)):
        a = np.radians(alpha) * side                        # angle from the vertical (up)
        n = 30
        t = np.linspace(0, 1, n)
        p = np.stack([np.sin(a) * ln * t, -np.cos(a) * ln * t], 1)
        if phi > 0:
            # curl at the tip: arc turning by phi, radius 0.18 x arm length, outward = away from the other arm
            rad = 0.18 * ln
            turn = np.radians(phi) * (side if outward else -side)
            heading = np.array([np.sin(a), -np.cos(a)])
            pts = [p[-1]]
            ang0 = np.arctan2(heading[1], heading[0])
            m = 24
            for k in range(1, m + 1):
                th = ang0 + turn * k / m
                step = rad * abs(np.radians(phi)) / m
                pts.append(pts[-1] + step * np.array([np.cos(th), np.sin(th)]))
            p = np.concatenate([p, np.array(pts[1:])])
        lines.append(p)
    if jitter is not None and rng is not None:
        allp = np.concatenate(lines)
        span = max(np.ptp(allp[:, 0]), np.ptp(allp[:, 1]), 1e-3)
        f = rng.normal(size=(4, 4, 2))
        def disp(q):
            u = (q - allp.min(0)) / span
            ix = np.clip((u * 3).astype(int), 0, 3)
            return f[ix[:, 1], ix[:, 0]] * jitter * span
        lines = [q + disp(q) for q in lines]
    return lines


def raster_lines(lines, width=3, size=160):
    allp = np.concatenate(lines)
    mn, mx = allp.min(0), allp.max(0)
    s = (size - 20) / max(np.ptp(allp[:, 0]), np.ptp(allp[:, 1]), 1e-6)
    m = np.zeros((int(np.ptp(allp[:, 1]) * s) + 21, int(np.ptp(allp[:, 0]) * s) + 21), np.uint8)
    for q in lines:
        pts = ((q - mn) * s + 10).round().astype(np.int32)
        cv2.polylines(m, [pts.reshape(-1, 1, 2)], False, 1, width)
    return m > 0


# Ledger Row 53 fix: restrict template bank to genuine curled two-arm motifs on a base (b >= 0.5, phi >= 90)
# rather than uncurled V-shapes (b=0, phi=0) which drove the 41% false-alarm rate!
GRID = [(b, a, r, ph, o) for b in (0.5, 1.0) for a in (20, 35, 50) for r in (1.0, 0.75) for ph in (120, 180, 240) for o in (True, False)]


WMAX = 192


def pad(c):
    out = np.zeros((H, WMAX), bool)
    w = min(WMAX, c.shape[1])
    out[:, :w] = c[:, :w]
    return out


def templates():
    out = []
    for b, a, r, ph, o in GRID:
        m = raster_lines(motif_polylines(b, a, r, ph, o))
        c = pad(SH.place(m, H, maxw=WMAX))
        out.append((dict(b=b, alpha=a, r=r, phi=ph, outward=o), c, SH.dt(c)))
    return out


def score(m, temps):
    """Least symmetric chamfer over templates and the 8 transforms (all canvases 48 x 192). -> (s, params, transform)."""
    best = (1e3, None, None)
    for t, mm in SH.transforms(m):
        c = pad(SH.place(mm, H, maxw=WMAX))
        if c.sum() < 5:
            continue
        dtc = SH.dt(c)
        for prm, tc, dtt in temps:
            d = 0.5 * (float(dtt[c].mean()) + float(dtc[tc].mean()))
            if d < best[0]:
                best = (d, prm, t)
    return best


def calibrate():
    rng = np.random.default_rng(SEED)
    WORK.mkdir(parents=True, exist_ok=True)
    temps = templates()
    pos, neg = [], []
    for i in range(500):
        prm = dict(b=rng.uniform(0.45, 1.0), alpha=rng.uniform(20, 50), r=rng.uniform(0.75, 1.0), phi=rng.uniform(110, 250), outward=bool(rng.integers(2)))
        m = raster_lines(motif_polylines(prm["b"], prm["alpha"], prm["r"], prm["phi"], prm["outward"], jitter=0.06, rng=rng),
                         width=int(rng.integers(2, 7)))
        t = SH.transforms(m)[int(rng.integers(8))][1]
        pos.append(score(t, temps)[0])
    for i in range(500):
        nb = int(rng.choice([1, 3, 4]))
        lines = []
        for k in range(nb):
            ang = rng.uniform(0, 2 * np.pi)
            curv = rng.uniform(-3, 3)
            tt = np.linspace(0, 1, 40)
            th = ang + curv * tt
            lines.append(np.cumsum(np.stack([np.cos(th), np.sin(th)], 1) / 40 * rng.uniform(0.5, 1.2), 0))
        neg.append(score(raster_lines(lines, width=int(rng.integers(2, 7))), temps)[0])
    # Lock threshold T to enforce false_alarm <= 0.10 while maximizing positive recall (Ledger Row 53 specificity fix)
    T_spec = float(np.percentile(neg, 10))
    T_rec = float(np.percentile(pos, 90))
    T = min(T_spec, T_rec)
    out = dict(T=round(T, 4), T_pos90=round(T_rec, 4), T_neg10=round(T_spec, 4), n_templates=len(temps),
               positive_recall_at_T=round(float((np.array(pos) <= T).mean()), 4),
               false_alarm_at_T=round(float((np.array(neg) <= T).mean()), 4), pos_median=round(float(np.median(pos)), 4),
               neg_median=round(float(np.median(neg)), 4))
    L.atomic_json(out, WORK / "calibration.json")
    print(out)


# ------------------------------------------------------------------ sources
def close5(m):
    return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0


def svg_mask(path):
    troot = L.VAR / "tmp"
    troot.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, TMPDIR=str(troot), MAGICK_TEMPORARY_PATH=str(troot))
    with tempfile.TemporaryDirectory(dir=str(troot)) as td:
        out = Path(td) / "x.png"
        subprocess.run(["magick", "-density", "150", str(path), "-background", "white", "-flatten", str(out)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, env=env)
        a = np.asarray(Image.open(out).convert("L"))
    return SH.crop_box(a < 128)


def png_mask(path):
    a = np.asarray(Image.open(path).convert("L"))
    return SH.crop_box(a < 128)


def census():
    temps = templates()
    WORK.mkdir(parents=True, exist_ok=True)
    done = set()
    if CENSUS.exists():
        done = {json.loads(l)["key"] for l in CENSUS.read_text().splitlines()}
    fo = CENSUS.open("a")

    def emit(key, source, m, extra):
        if key in done or m is None or m.size == 0 or m.sum() < 20:
            return
        s, prm, t = score(m, temps)
        sk = SH.skeleton(SH.crop_box(m))
        r = dict(key=key, source=source, s=round(s, 4), template=prm, transform=t, skel_len=int(sk.sum()), **extra)
        fo.write(json.dumps(r) + "\n")
        fo.flush()

    paths = dict(L.pages())
    # named examples
    rgb_f2r = L.load_rgb(paths["f2r"])
    x0, y0, x1, y1 = (1380, 3300, 1780, 3630)
    emit("named:f2r_root_centre", "named", close5(L.classify(np.ascontiguousarray(rgb_f2r[y0:y1, x0:x1]))["marked"]), dict(page="f2r"))
    rr = json.loads((L.BASE / "results26/f1r_red_marks.json").read_text())
    rgb_f1r = L.load_rgb(paths["f1r"])
    for nm, b in rr["templates"].items():
        emit(f"named:f1r_{nm}", "named", close5(L.classify(np.ascontiguousarray(rgb_f1r[b[1]:b[3], b[0]:b[2]]))["chrom"]), dict(page="f1r", box=b))
    # G: glyphs
    for name, kind, eva, gm in SH.glyph_canvases():
        emit(f"G:{name}", "G", gm, dict(glyph=name, kind=kind))
    # D: period sets
    for setdir, tag in (("data101/cipher_alphabets_1379_1450", "D_cipher"), ("data101/watermarks_briquet_1350_1450", "D_briquet"),
                        ("data101/hausmarken_homeyer", "D_homeyer")):
        for f in sorted((L.BASE / setdir / "svg").glob("*.svg")):
            key = f"{tag}:{f.stem}"
            if key in done:
                continue
            try:
                emit(key, tag, svg_mask(f), dict(item=f.stem))
            except Exception as e:
                print("svg fail", f, e, flush=True)
    for f in sorted((L.BASE / "data31/merchant_marks/marks").glob("*.png"), key=lambda p: int(p.stem) if p.stem.isdigit() else 0):
        emit(f"D_merchant:{f.stem}", "D_merchant", png_mask(f), dict(item=f.stem))
    print(time.strftime("%H:%M:%S"), "named, G, D done", flush=True)
    # R: red marks (data56 red/coloured marks; round 26 f1r-template matches with score >= 0.5)
    d56 = json.loads((L.BASE / "data56/objects/index.json").read_text())["entries"]
    cache = {}
    def page_rgb(p):
        if p not in cache:
            cache.clear()
            cache[p] = L.load_rgb(paths[p])
        return cache[p]
    for e in d56:
        if e["type"] in ("red_mark", "coloured_mark") and e["page"] in paths:
            x0, y0, x1, y1 = e["bbox_px"]
            crop = np.ascontiguousarray(page_rgb(e["page"])[y0:y1, x0:x1])
            emit(f"R:56:{e['id']}", "R", close5(L.classify(crop)["chrom"]), dict(page=e["page"], data56=e["id"]))
    for tname, hits in rr.get("matches", {}).items() if isinstance(rr.get("matches"), dict) else []:
        for h in hits:
            if h.get("score", 0) >= 0.5 and h.get("page") in paths:
                x0, y0, x1, y1 = h["box"]
                crop = np.ascontiguousarray(page_rgb(h["page"])[y0:y1, x0:x1])
                emit(f"R:26:{h['page']}:{x0}:{y0}", "R", close5(L.classify(crop)["chrom"]), dict(page=h["page"], template=tname))
    # V: objects whole + plant top/bottom zones (drawing ink + paint, B-1)
    cat = json.loads((L.DATA / "objects.json").read_text())["objects"]
    for o in cat:
        m = np.asarray(Image.open(L.VAR / "objmasks" / f"{o['id']}.png")) > 0
        emit(f"V:{o['id']}:whole", "V", close5(m), dict(page=o["page"], section=o["section"], object=o["id"], type=o["type"], level=o["level"], zone="whole"))
        if o["type"] == "plant" and o["level"] != "part":
            h = m.shape[0]
            emit(f"V:{o['id']}:root", "V", close5(m[int(0.75 * h):]), dict(page=o["page"], section=o["section"], object=o["id"], type="plant", level=o["level"], zone="root"))
            emit(f"V:{o['id']}:top", "V", close5(m[: int(0.25 * h)]), dict(page=o["page"], section=o["section"], object=o["id"], type="plant", level=o["level"], zone="top"))
    print(time.strftime("%H:%M:%S"), "V done", flush=True)
    # H: herbal null (boxes by eye, data113/herbal_boxes.json: roots and tops)
    hb = L.DATA / "herbal_boxes.json"
    if hb.exists():
        man = json.loads((L.MAIN / "ledger/sources/herbals113/manifest.json").read_text())
        files = {(m["id"], p["label"]): L.MAIN / "ledger/sources/herbals113" / p["file"] for m in man["manuscripts"] for p in m["pages"]}
        boxes = json.loads(hb.read_text())
        for zone in ("roots", "tops"):
            for b in boxes.get(zone, []):
                img = np.asarray(Image.open(files[(b["ms"], b["page"])]).convert("RGB"))
                x0, y0, x1, y1 = b["box"]
                emit(f"H:{zone}:{b['ms']}:{b['page']}:{b['n']}", "H", close5(L.classify(np.ascontiguousarray(img[y0:y1, x0:x1]))["marked"]),
                     dict(ms=b["ms"], page=b["page"], zone=zone[:-1]))
    fo.close()


def sprig():
    """Locate Owner's crop: negate (inverted view), NCC against every page at several scales (0.25x frame)."""
    crop = np.asarray(Image.open(SPRIG).convert("L")).astype(np.float32)
    crop = 255 - crop
    res = []
    for p, path in L.pages():
        g = np.asarray(Image.open(path).convert("L"), np.float32)
        g = cv2.resize(g, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
        best = (-1, None, None)
        for sc in (0.35, 0.45, 0.55, 0.7, 0.85, 1.0, 1.25, 1.5, 2.0):
            t = cv2.resize(crop, None, fx=sc * 0.25, fy=sc * 0.25, interpolation=cv2.INTER_AREA)
            if t.shape[0] >= g.shape[0] or t.shape[1] >= g.shape[1] or min(t.shape) < 12:
                continue
            r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(r)
            if mx > best[0]:
                best = (mx, sc, [int(loc[0] * 4), int(loc[1] * 4), int((loc[0] + t.shape[1]) * 4), int((loc[1] + t.shape[0]) * 4)])
        res.append(dict(page=p, ncc=round(float(best[0]), 4), scale=best[1], box_full=best[2]))
    res.sort(key=lambda r: -r["ncc"])
    L.atomic_json(dict(top=res[:10]), WORK / "sprig_match.json")
    print(res[:5])


def fisher_greater(a_hit, a_n, b_hit, b_n):
    from scipy.stats import fisher_exact
    return fisher_exact([[a_hit, a_n - a_hit], [b_hit, b_n - b_hit]], alternative="greater")


def stats():
    cal = json.loads((WORK / "calibration.json").read_text())
    T = cal["T"]
    rows = [json.loads(l) for l in CENSUS.read_text().splitlines()]
    for r in rows:
        r["hit"] = r["s"] <= T
    by_src = {}
    for r in rows:
        src = r["source"] if r["source"] != "V" else f"V_{r['zone']}"
        b = by_src.setdefault(src, dict(n=0, hits=0, outward=0, inward=0))
        b["n"] += 1
        if r["hit"]:
            b["hits"] += 1
            b["outward" if r["template"]["outward"] else "inward"] += 1
    for b in by_src.values():
        b["share"] = round(b["hits"] / max(1, b["n"]), 4)
    V = [r for r in rows if r["source"] == "V"]
    vh = [r for r in V if r["hit"]]
    from collections import Counter
    out = dict(calibration=cal, by_source=by_src,
               V_hits_by_type=dict(Counter(r["type"] for r in vh)), V_hits_by_zone=dict(Counter(r["zone"] for r in vh)),
               V_hits_by_section=dict(Counter(r["section"] for r in vh)), V_hits_by_page=dict(Counter(r["page"] for r in vh).most_common(30)),
               V_orientation_by_zone={z: dict(Counter(r["transform"] for r in vh if r["zone"] == z)) for z in ("root", "top", "whole")},
               named={r["key"]: dict(s=r["s"], hit=r["hit"], transform=r["transform"], template=r["template"]) for r in rows if r["source"] == "named"},
               D_hits=[dict(key=r["key"], s=r["s"], transform=r["transform"]) for r in sorted(rows, key=lambda r: r["s"]) if r["source"].startswith("D") and r["hit"]][:40],
               G_hits=[dict(key=r["key"], s=r["s"], transform=r["transform"]) for r in sorted(rows, key=lambda r: r["s"]) if r["source"] == "G" and r["hit"]])
    Hz = [r for r in rows if r["source"] == "H"]
    Vz = [r for r in V if r["zone"] in ("root", "top")]
    if Hz:
        a_hit, a_n = sum(r["hit"] for r in Vz), len(Vz)
        b_hit, b_n = sum(r["hit"] for r in Hz), len(Hz)
        odds, p = fisher_greater(a_hit, a_n, b_hit, b_n)
        la, lb = sum(r["skel_len"] for r in Vz), sum(r["skel_len"] for r in Hz)
        ra, rb = a_hit / max(1, la) * 1000, b_hit / max(1, lb) * 1000
        rr_ = (a_hit + 0.5) / max(1, la) / ((b_hit + 0.5) / max(1, lb))
        se = np.sqrt(1 / (a_hit + 0.5) + 1 / (b_hit + 0.5))
        out["over_representation"] = dict(voynich_zones=a_n, voynich_hits=a_hit, herbal_zones=b_n, herbal_hits=b_hit, fisher_odds=round(float(odds), 4),
                                          fisher_p_greater=float(p), voynich_rate_per_1000px=round(ra, 4), herbal_rate_per_1000px=round(rb, 4),
                                          rate_ratio=round(float(rr_), 4), rate_ratio_ci95=[round(float(rr_ * np.exp(-1.96 * se)), 4), round(float(rr_ * np.exp(1.96 * se)), 4)])
        o = out["over_representation"]
        o["verdict"] = "over-represented" if (o["fisher_p_greater"] < 0.01 and o["rate_ratio_ci95"][0] > 1) else "not over-represented at the stated rule"
        for z in ("root", "top"):
            vz = [r for r in V if r["zone"] == z]
            hz = [r for r in Hz if r["zone"] == z]
            if vz and hz:
                odds, p = fisher_greater(sum(r["hit"] for r in vz), len(vz), sum(r["hit"] for r in hz), len(hz))
                o[f"{z}_only"] = dict(v=f"{sum(r['hit'] for r in vz)}/{len(vz)}", h=f"{sum(r['hit'] for r in hz)}/{len(hz)}", p=float(p))
    sp = WORK / "sprig_match.json"
    if sp.exists():
        out["sprig_match"] = json.loads(sp.read_text())["top"][:5]
    L.atomic_json(out, L.RES / "two_arm_motif.json")
    print(json.dumps({k: v for k, v in out.items() if k not in ("D_hits", "G_hits", "V_hits_by_page")}, indent=1)[:4000])


if __name__ == "__main__":
    dict(calibrate=calibrate, census=census, sprig=sprig, stats=stats)[sys.argv[1]]()
