#!/usr/bin/env python3
"""Round 26 / issue #181: locate and crop the rare ring symbols on f57v (and f66r margin).

Unwraps the f57v rings to polar strips (outer edge up, reading left to right) around a fitted
centre, segments ink, assigns segments to the 17-symbol ring-3 sequence with hand-checked tables,
and writes positions.json + crops.npz (upright, deskewed crops). Needs numpy, scipy, opencv.
Usage: f57v_symbols_extract.py [outdir]   (default results26/f57v_symbols)
"""
import sys, json, pathlib
import numpy as np, cv2
BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else BASE/'results26/f57v_symbols'
OUT.mkdir(parents=True, exist_ok=True)
IMG57 = BASE/'library/manuscripts/voynich/source/0114-f57v.jpg'
IMG66 = BASE/'library/manuscripts/voynich/source/0119-f66r.jpg'
K = 3028/1200
CX, CY = 684*K, 580*K            # ring centre (full-res px), fitted by ring-line straightness
R0, R1, W = 150*K, 520*K, 6000   # unwrap radii, angular samples
SEQ = "o l d r v x k m f @169 v t r @170 @171 y c @172".split()
PAD = 4
# Hand-checked column spans (strip coordinates) of ink groups on the ring-3 strip, in order (from a first
# segmentation pass; numbering used by table()).
SEGS = [[0, 41], [52, 119], [138, 193], [221, 278], [280, 315], [339, 463], [492, 534], [579, 629], [657, 718], [747, 790], [797, 866], [914, 952], [988, 1034], [1055, 1107], [1138, 1203], [1235, 1368], [1373, 1465], [1468, 1520], [1523, 1554], [1566, 1644], [1654, 1702], [1732, 1779], [1791, 1907], [1934, 1972], [2016, 2028], [2041, 2052], [2084, 2144], [2162, 2199], [2206, 2241], [2254, 2305], [2325, 2383], [2404, 2451], [2462, 2525], [2547, 2562], [2566, 2669], [2697, 2892], [2908, 2950], [2952, 2995], [3002, 3014], [3030, 3085], [3118, 3177], [3188, 3306], [3335, 3369], [3397, 3421], [3472, 3511], [3644, 3677], [3717, 3754], [3772, 3793], [3798, 3845], [3854, 3865], [3867, 3878], [3879, 3892], [3897, 3942], [3948, 3963], [3977, 4025], [4028, 4045], [4046, 4059], [4063, 4126], [4149, 4292], [4300, 4391], [4402, 4509], [4530, 4605], [4608, 4619], [4647, 4699], [4732, 4751], [4758, 4802], [4828, 4844], [4845, 5017], [5032, 5158], [5164, 5237], [5238, 5251], [5252, 5263], [5266, 5302], [5337, 5385], [5392, 5609], [5655, 5707], [5727, 5738], [5740, 5860], [5865, 5961], [5964, 6041], [6052, 6119], [6138, 6193], [6221, 6278], [6280, 6315], [6339, 6463], [6492, 6534]]

def polar():
    im = cv2.imread(str(IMG57)); H = int(R1-R0)
    th = np.linspace(0, 2*np.pi, W, endpoint=False); r = np.arange(H)+R0
    mx = (CX+np.outer(r, np.cos(th))).astype(np.float32); my = (CY+np.outer(r, np.sin(th))).astype(np.float32)
    return cv2.remap(im, mx, my, cv2.INTER_CUBIC)

def strip_of(p, y0, y1):
    g = cv2.cvtColor(p, cv2.COLOR_BGR2GRAY)[y0:y1][::-1]
    return np.concatenate([g, g[:, :600]], 1).copy()

def line_rows(m, rtop, rbot, win=150):
    """Per-column row of the two ring lines (dashed circles), from windowed row-profile peaks, interpolated."""
    xs, tops, bots = [], [], []
    for x0 in range(0, m.shape[1], win):
        pr = m[:, x0:x0+win].sum(1)
        xs.append(x0+win/2); tops.append(rtop[0]+int(np.argmax(pr[rtop[0]:rtop[1]]))); bots.append(rbot[0]+int(np.argmax(pr[rbot[0]:rbot[1]])))
    k = np.ones(5)/5
    sm = lambda a: np.convolve(np.pad(np.median(np.stack([np.roll(a, s) for s in (-1, 0, 1)]), 0), 2, mode='edge'), k, 'valid')
    c = np.arange(m.shape[1])
    return np.interp(c, xs, sm(np.array(tops, float))), np.interp(c, xs, sm(np.array(bots, float)))

def inkmask(g, thr=22, rtop=(40, 70), rbot=(130, 170)):
    bg = cv2.GaussianBlur(g, (0, 0), 25)
    m = ((bg.astype(np.float32)-g) > thr).astype(np.uint8)
    tl, bl = line_rows(m, rtop, rbot)
    rows = np.arange(m.shape[0])[:, None]
    m[(np.abs(rows-tl[None]) <= 4) | (np.abs(rows-bl[None]) <= 4)] = 0
    m[(rows < tl[None]-14) | (rows > bl[None]+14)] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((11, 1), np.uint8))
    m[(rows < tl[None]-14) | (rows > bl[None]+14)] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)      # drop thin, long ring-line leftovers
    for i in range(1, n):
        if st[i, cv2.CC_STAT_HEIGHT] <= 7 and st[i, cv2.CC_STAT_WIDTH] >= 22 and (abs(st[i, cv2.CC_STAT_TOP]-tl[st[i, cv2.CC_STAT_LEFT]]) < 18 or abs(st[i, cv2.CC_STAT_TOP]-bl[st[i, cv2.CC_STAT_LEFT]]) < 18):
            m[lab == i] = 0
    return m

def segments(m):
    ink = np.convolve((m.sum(0) > 0).astype(int), np.ones(9), 'same') > 0
    segs, s = [], None
    for x, v in enumerate(ink):
        if v and s is None: s = x
        if not v and s is not None:
            if x-s > 8: segs.append((s, x))
            s = None
    return segs

CUTS = {67: [107], 74: [85, 150]}   # hand-set cut (cols from segment start) where valley search fails: R3 @171 | y

def split(m, seg, n, si=None):
    a, b = seg
    if si in CUTS:
        e = [a]+[a+c for c in CUTS[si]]+[b]; return [(e[i], e[i+1]) for i in range(len(e)-1)]
    col = np.convolve(m[:, a:b].sum(0).astype(float), np.ones(5)/5, 'same'); cuts = []
    for i in range(1, n):
        lo = max(int(len(col)*(i/n-0.2)), 5); hi = max(min(int(len(col)*(i/n+0.2)), len(col)-5), lo+1)
        cuts.append(a+lo+int(np.argmin(col[lo:hi])))
    e = [a]+cuts+[b]
    return [(e[i], e[i+1]) for i in range(n)]

def box_of(m, a, b):
    ys = np.where(m[:, a:b].any(1))[0]; xs = np.where(m[:, a:b].any(0))[0]
    return (a+int(xs.min()), int(ys.min()), a+int(xs.max())+1, int(ys.max())+1)

def table():
    """(repeat, seq_index) -> [(segment, part, nparts), ...] on the ring-3 strip (segment numbers from segments())."""
    T = {}
    def put(rep, name, *items):
        T[(rep, name)] = list(items)
    base = {1: dict(o=9, l=10, d=11, r=12, v=13, x=14), 2: dict(o=27, l=28, d=29, r=30, v=31, x=32),
            3: dict(o=45, l=46, d=48, r=52, v=54, x=57), 4: dict(o=72, l=73)}
    for rep, dd in base.items():
        for s, i in dd.items(): put(rep, s+('0' if s in 'vr' else ''), (i, 0, 1))
    # k m f @169 v t r @170 @171 y c @172  (v,r first occurrence = 'v0','r0'; second = 'v1','r1')
    put(1, 'k', (15, 0, 2)); put(1, 'm', (15, 1, 2)); put(1, 'f', (16, 0, 1)); put(1, '@169', (17, 0, 1)); put(1, 'v1', (18, 0, 1))
    put(1, 't', (19, 0, 1)); put(1, 'r1', (20, 0, 1)); put(1, '@170', (21, 0, 1)); put(1, '@171', (22, 0, 1)); put(1, 'y', (23, 0, 1))
    put(1, 'c', (24, 0, 1), (25, 0, 1)); put(1, '@172', (26, 0, 1))
    put(2, 'k', (33, 0, 1), (34, 0, 2)); put(2, 'm', (34, 1, 2)); put(2, 'f', (35, 0, 2)); put(2, '@169', (35, 1, 2)); put(2, 'v1', (36, 0, 1))
    put(2, 't', (37, 0, 1)); put(2, 'r1', (39, 0, 1)); put(2, '@170', (40, 0, 1)); put(2, '@171', (41, 0, 1)); put(2, 'y', (42, 0, 1))
    put(2, 'c', (43, 0, 1)); put(2, '@172', (44, 0, 1))
    put(3, 'k', (58, 0, 2)); put(3, 'm', (58, 1, 2)); put(3, 'f', (59, 0, 1)); put(3, '@169', (60, 0, 2)); put(3, 'v1', (60, 1, 2))
    put(3, 't', (61, 0, 1)); put(3, 'r1', (63, 0, 1)); put(3, '@170', (64, 0, 1), (65, 0, 1)); put(3, '@171', (67, 0, 2))
    put(3, 'y', (67, 1, 2)); put(3, 'c', (68, 0, 1)); put(3, '@172', (69, 0, 1))
    put(4, 'd', (74, 0, 3)); put(4, 'r0', (74, 1, 3)); put(4, 'v0', (74, 2, 3)); put(4, 'x', (75, 0, 1))
    put(4, 'k', (77, 0, 2)); put(4, 'm', (77, 1, 2)); put(4, 'f', (78, 0, 1)); put(4, '@169', (79, 0, 2)); put(4, 'v1', (79, 1, 2))
    put(4, 't', (80, 0, 1)); put(4, 'r1', (81, 0, 1)); put(4, '@170', (82, 0, 1), (83, 0, 1)); put(4, '@171', (84, 0, 1)); put(4, 'y', (85, 0, 1))
    put(4, 'c', (7, 0, 1)); put(4, '@172', (8, 0, 1))
    return T

def seq_index(name):
    code = name.rstrip('01') if name[0] != '@' else name
    n = {'v0': 4, 'v1': 10, 'r0': 3, 'r1': 12}
    if name in n: return n[name]
    return SEQ.index(code) if code not in ('v', 'r') else None

def crop_pack(g, m, box, pad=PAD):
    x0, y0, x1, y1 = box; x0 -= pad; y0 -= pad; x1 += pad; y1 += pad
    y0 = max(y0, 0); y1 = min(y1, g.shape[0]); x0 = max(x0, 0)
    gc = g[y0:y1, x0:x1]; mc = m[y0:y1, x0:x1].copy()
    # keep only ink components overlapping the inner (unpadded) box so neighbours are excluded
    inner = np.zeros_like(mc); inner[pad:mc.shape[0]-pad, pad:mc.shape[1]-pad] = 1
    n, lab = cv2.connectedComponents(mc)
    keep = np.zeros_like(mc)
    for i in range(1, n):
        if ((lab == i) & (inner > 0)).any(): keep |= (lab == i).astype(np.uint8)
    return gc, keep

def main():
    p = polar(); Y1 = 640
    # --- ring 3 (strip B) ---
    g = strip_of(p, 430, Y1); m = inkmask(g)
    segs = SEGS; T = table(); pos = []; store = {}
    def to_page(c, r, y1):
        ang = 2*np.pi*(c % W)/W; R = R0+(y1-1-r)
        return CX+R*np.cos(ang), CY+R*np.sin(ang), float(np.degrees(ang) % 360)
    for (rep, name), items in T.items():
        boxes = []
        for si, part, n in items:
            a, b = segs[si]
            if n > 1: a, b = split(m, (a, b), n, si)[part]
            boxes.append(box_of(m, a, b))
        bx = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
        gc, mc = crop_pack(g, m, bx); cx, cy, ang = to_page((bx[0]+bx[2])/2, (bx[1]+bx[3])/2, 640-0+0)
        sid = seq_index(name); code = name if name[0] == '@' else name.rstrip('01')
        key = f'f57v.3|r{rep}|{sid}'
        # page bbox: corners of strip box mapped to page, axis-aligned hull
        pts = [to_page(c, r, 640) for c in (bx[0], bx[2]) for r in (bx[1], bx[3])]
        pos.append(dict(id=key, folio='f57v', ring_line='f57v.3', repeat=rep, seq_index=sid, code=code,
                        strip_bbox=list(map(int, bx)), page_bbox=[int(min(q[0] for q in pts)), int(min(q[1] for q in pts)),
                        int(max(q[0] for q in pts)), int(max(q[1] for q in pts))], page_center=[int(cx), int(cy)],
                        angle_deg=round(ang, 1), rotation_cw_deg=round((ang+90) % 360, 1)))
        store[key] = (gc, mc)
    # --- extras on rings 4 and 5 (strips C, D); windows chosen by eye, bbox refined from ink ---
    def extra(ring, y0, y1, rt, rb, c0, c1, code, line, label):
        ge = strip_of(p, y0, y1); me = inkmask(ge, rtop=rt, rbot=rb)
        sub = me[:, c0:c1]; ys = np.where(sub.any(1))[0]; xs = np.where(sub.any(0))[0]
        bx = (c0+int(xs.min()), int(ys.min()), c0+int(xs.max())+1, int(ys.max())+1)
        gc, mc = crop_pack(ge, me, bx); cx, cy, ang = to_page((bx[0]+bx[2])/2, (bx[1]+bx[3])/2, y1)
        pts = [to_page(c, r, y1) for c in (bx[0], bx[2]) for r in (bx[1], bx[3])]
        key = f'{line}|{code}'
        pos.append(dict(id=key, folio='f57v', ring_line=line, repeat=None, seq_index=None, code=code, strip_bbox=list(map(int, bx)),
                        page_bbox=[int(min(q[0] for q in pts)), int(min(q[1] for q in pts)), int(max(q[0] for q in pts)), int(max(q[1] for q in pts))],
                        page_center=[int(cx), int(cy)], angle_deg=round(ang, 1), rotation_cw_deg=round((ang+90) % 360, 1)))
        store[key] = (gc, mc)
    extra('C', 290, 430, (20, 45), (112, 138), 2370, 2450, '@172', 'f57v.4', 'ring4')
    extra('D', 110, 300, (65, 90), (148, 172), 4490, 4600, '@170', 'f57v.5', 'ring5')
    extra('D', 110, 300, (65, 90), (148, 172), 5735, 5910, '@171', 'f57v.5', 'ring5')
    # --- f66r left margin column (upright glyphs, page coordinates, hand windows) ---
    im = cv2.imread(str(IMG66), 0); bg = cv2.GaussianBlur(im, (0, 0), 25)
    def margin(code, line, win):
        x0, y0, x1, y1 = win; d = (bg.astype(np.float32)-im)[y0:y1, x0:x1]; mm = (d > 14).astype(np.uint8)
        mm = cv2.morphologyEx(mm, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); ys = np.where(mm.any(1))[0]; xs = np.where(mm.any(0))[0]
        bx = (x0+int(xs.min()), y0+int(ys.min()), x0+int(xs.max())+1, y0+int(ys.max())+1)
        full = (bg.astype(np.float32)-im > 14).astype(np.uint8)
        gc, mc = crop_pack(im, full, bx)
        key = f'{line}|{code}'
        pos.append(dict(id=key, folio='f66r', ring_line=line, repeat=None, seq_index=None, code=code, strip_bbox=None, page_bbox=list(map(int, bx)),
                        page_center=[int((bx[0]+bx[2])/2), int((bx[1]+bx[3])/2)], angle_deg=None, rotation_cw_deg=0.0))
        store[key] = (gc, mc)
    margin('@169', 'f66r.24', (285, 840, 345, 895)); margin('@172', 'f66r.38', (310, 1840, 385, 1905))
    json.dump(dict(centre_px=[CX, CY], unwrap=dict(R0=R0, R1=R1, W=W, strip_rows='430:640 flipped (outer edge up)'), seq=SEQ, positions=pos),
              open(OUT/'positions.json', 'w'), indent=1)
    np.savez_compressed(OUT/'crops.npz', **{k+'|g': v[0] for k, v in store.items()}, **{k+'|m': v[1] for k, v in store.items()})
    # debug overlay of ring-3 boxes
    big = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
    for d in pos:
        if d['ring_line'] == 'f57v.3':
            x0, y0, x1, y1 = d['strip_bbox']; cv2.rectangle(big, (x0, y0), (x1, y1), (0, 0, 255), 1)
            cv2.putText(big, d['code'], (x0, y0-3 if d['seq_index'] % 2 else y1+12), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 0, 0), 1)
    cv2.imwrite(str(OUT/'_debug_ring3_boxes.png'), big)
    print(len(pos), 'occurrences')

if __name__ == '__main__':
    main()
