#!/usr/bin/env python3
"""Round 61d step 0 (PREREG61d): build the blinded judging set.

Items: N_FP f/p and N_KT k/t round-28 gallows records (k/t matched to the f/p sample hand by hand; at most
PAGE_CAP per page per class; every f/p record with a flat-bar or hook label is offered first), N_COMP d + staff +
bar/hook composites and N_COMP o + staff + bar/hook composites (real 1:1 d / o crops at native scale, staff and
bar/hook drawn as pen strokes), N_NULL stemmed null-script letters (round-61 pool; a stem by the round-61 rule and
fewer than two enclosed holes), and the named cases (f66r m08/m15/m16; f57v ring 3 positions 3, 8, 9, all four
repeats).  Every item gets a random 4-character code; the key (code -> group, page, EVA, hand, style) is written to
results61d/key.json and is never shown to a judge.  Judge sheets (20 items per sheet, a different random order per
judge, no page or EVA information) go to the packet directory given as argument.

Writes results61d/key.json, results61d/cells.npz (rendered 180x180 cells, gitignored) and <packet>/J1..J3/sheet_NN.png.
CPU only.  Usage: python3 scripts61d/61d0_build.py <packet_dir>"""
import json, sys, time, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np, cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61d as L

T0 = time.time()
def log(*a): print("[%6.0fs]" % (time.time() - T0), *a, flush=True)

ALPH = "ACDEFHJKLMNPRTUVWXY3479"
N_JUDGES = 3


def main():
    packet = Path(sys.argv[1]) if len(sys.argv) > 1 else L.OUT / "packet"
    C610 = L._load("c610_61d", L.BASE / "scripts61/610_crops.py")
    eye, v1 = C610.eye_labels(), C610.v101_codes()
    geo = L.L61.lines22()
    meta = json.load(open(L.BASE / "results28/gallows_meta.json"))["records"]
    for r in meta:
        r["cy"], r["xh"] = geo[r["line"]]
    def style(r):
        e, c = eye.get(r["id"]), v1.get(r["id"])
        s = None
        if e == "bar" or (r["unit"] == "f" and c == "u"): s = "flat"
        if e == "hook" or (r["unit"] == "f" and c == "w"): s = "hook" if s is None else "both"
        return s

    items, patches = [], []
    rng = np.random.default_rng(L.SEED_SEL)
    # ---- f/p
    fp = [r for r in meta if r["unit"] in ("f", "p")]
    order = rng.permutation(len(fp))
    styled = [fp[i] for i in order if style(fp[i])]
    rest = [fp[i] for i in order if not style(fp[i])]
    per_page = Counter(); n_fail = Counter()
    for r in styled + rest:
        if sum(1 for it in items if it["group"] == "fp") >= L.N_FP: break
        if per_page[r["page"]] >= L.PAGE_CAP: continue
        p = L.gallows_native(r)
        if p is None: n_fail["fp"] += 1; continue
        per_page[r["page"]] += 1
        items.append(dict(group="fp", unit=r["unit"], id=r["id"], page=r["page"], line=r["line"], hand=r["hand"],
                          style=style(r), eye=eye.get(r["id"]), v101=v1.get(r["id"]))); patches.append(p)
    hands = Counter(it["hand"] for it in items)
    log("f/p", len(items), dict(hands), "styled", Counter(it["style"] for it in items), "crop failures", n_fail["fp"])
    # ---- k/t, hand-matched
    per_page = Counter()
    for h, need in sorted(hands.items()):
        kt = [r for r in meta if r["unit"] in ("k", "t") and r["hand"] == h]
        got = 0
        for i in rng.permutation(len(kt)):
            if got >= need: break
            r = kt[i]
            if per_page[r["page"]] >= L.PAGE_CAP: continue
            p = L.gallows_native(r)
            if p is None: n_fail["kt"] += 1; continue
            per_page[r["page"]] += 1; got += 1
            items.append(dict(group="kt", unit=r["unit"], id=r["id"], page=r["page"], line=r["line"], hand=r["hand"],
                              style=style(r))); patches.append(p)
        if got < need: log("WARNING hand", h, "k/t short", got, need)
    log("k/t", sum(it["group"] == "kt" for it in items), "crop failures", n_fail["kt"])
    # ---- composites
    al = json.load(open(L.BASE / "results30/work/aligned.json"))["records"]
    crng = np.random.default_rng(L.SEED_COMP)
    for u in ("d", "o"):
        rs = [r for r in al if r["unit"] == u and r["op"] == "1:1"]
        got = 0
        for i in crng.permutation(len(rs)):
            if got >= L.N_COMP: break
            res = L.aligned_native(rs[i])
            if res is None: continue
            kind = "bar" if got % 2 == 0 else "hook"
            p = L.composite_native(res[0], res[1], rs[i]["xh"], crng, kind)
            items.append(dict(group="comp_" + u, core=u, kind=kind, src_page=rs[i]["page"], src_box=rs[i]["box"])); patches.append(p)
            got += 1
        log("composites", u, got)
    # ---- null letters
    NL = C610.null_letters()
    nrng = np.random.default_rng(L.SEED_NULL)
    ok = [q for q in NL if L.L61.find_stems(L.L61.tight(q["mask"])) and L.holes(q["mask"]) < 2]
    log("null pool", len(NL), "stemmed, <2 holes", len(ok))
    per_script = Counter(); got = 0
    for i in nrng.permutation(len(ok)):
        if got >= L.N_NULL: break
        q = ok[i]
        if per_script[q["script"]] >= 2: continue
        per_script[q["script"]] += 1; got += 1
        items.append(dict(group="null", script=q["script"], ch=q["ch"], cp=q["cp"])); patches.append(L.null_native(q["mask"], nrng))
    log("null letters", got, "scripts", len(per_script))
    # ---- named cases
    for oid in ("f66r_m08", "f66r_m15", "f66r_m16"):
        items.append(dict(group="named", name=oid, page="f66r")); patches.append(L.f66r_native(oid))
    for q in json.load(open(L.BASE / "results26/f57v_symbols/positions.json"))["positions"]:
        if q.get("seq_index") is not None and q["seq_index"] + 1 in (3, 8, 9) and q.get("ring_line") == "f57v.3":
            items.append(dict(group="named", name="f57v_ring3_pos%d_rep%d" % (q["seq_index"] + 1, q["repeat"]), page="f57v",
                              code_zl=q["code"], key=q["id"])); patches.append(L.ring_native(q["id"]))
    log("named", sum(it["group"] == "named" for it in items))

    # ---- codes, cells, sheets
    krng = np.random.default_rng(L.SEED_CODE)
    codes = set()
    for it in items:
        while True:
            c = "".join(krng.choice(list(ALPH), 4))
            if c not in codes: codes.add(c); it["code"] = c; break
    cells = np.stack([L.render_cell(p) for p in patches])
    for it, p in zip(items, patches): it["native_hw"] = list(map(int, p.shape))
    np.savez_compressed(L.OUT / "cells.npz", cells=cells, codes=np.array([it["code"] for it in items]))
    per = L.COLS * L.ROWS
    orders = {}
    for j in range(1, N_JUDGES + 1):
        o = np.random.default_rng(L.SEED_JUDGE + j).permutation(len(items))
        orders["J%d" % j] = [items[i]["code"] for i in o]
        d = packet / ("J%d" % j); d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("sheet_*.png"): f.unlink()
        ns = (len(o) + per - 1) // per
        for s in range(ns):
            idx = o[s * per:(s + 1) * per]
            img = L.sheet([cells[i] for i in idx], [items[i]["code"] for i in idx], "sheet %02d of %02d" % (s + 1, ns))
            cv2.imwrite(str(d / ("sheet_%02d.png" % (s + 1))), img)
    json.dump(dict(note="code -> item; NEVER shown to judges.  orders = presentation order per judge (sheet = index // 20 + 1)",
                   seeds=dict(sel=L.SEED_SEL, comp=L.SEED_COMP, null=L.SEED_NULL, code=L.SEED_CODE, judge=L.SEED_JUDGE),
                   counts=dict(Counter(it["group"] for it in items)), items=items, orders=orders),
              open(L.OUT / "key.json", "w"), indent=0, default=str)
    log("items", len(items), dict(Counter(it["group"] for it in items)), "sheets per judge", (len(items) + per - 1) // per)


if __name__ == "__main__":
    main()
