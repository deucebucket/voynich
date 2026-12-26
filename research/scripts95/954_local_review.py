#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 95 / font v3, step 4: independent second opinion from a LOCAL vision model (not Claude).

Owner (verbatim): [project hypothesis, see Research Questions in the ledger]

Model: bonsai-9b-ternary (Ternary-Bonsai-2-9B + its vision projector) on a local CPU-only llama.cpp server
(-ngl 0: no GPU memory; address set by LOCAL_LLM_URL).  Sampling: temperature 0.3, top-p 0.8 (the
project's Bonsai setting), thinking off.

For each mastered glyph (unified master, and every per-hand master) the model sees one image: panel A = the master
as the font draws it, panel B = 8 real crops (a random 8 of the 12 best, random order).  It answers in JSON: same
symbol?, missing strokes, extra strokes, rating 1-5.  Three runs per item with three prompt wordings and reshuffled
crops.  Controls (unified masters, 3 runs each): WRONG = the master next to crops of a different glyph (must be rated
low / not same); DAMAGED = the master with one stroke erased (a band across ~30% of its ink; must be flagged
"missing").  Answers are appended to results95/work/local_review_raw.jsonl (resumable); `summary` writes
results95/font_v3/local_model_review.json and sheets/local_model_flagged.png.
Usage: python3 scripts95/954_local_review.py [run] [summary]
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import require  # noqa: E402  (portability: no hard-coded paths)
import base64
import collections
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common95 as K  # noqa: E402

URL = require("bonsai_url")
MODEL = "bonsai-9b-ternary"
RAW = K.WORK / "local_review_raw.jsonl"
MAST = K.WORK / "masters"
RUNS = 3
MAX_LEVEL = 1          # 0 controls, 1 unified masters, 2 hand masters
CONTROL_GLYPHS = ("a", "d", "k", "lig_ch", "y", "t")
PROMPTS = [
    "Panel A (left) is one glyph from a font. Panel B (right) shows 8 handwritten samples of a symbol from an old "
    "manuscript. Compare A with the samples. Is A the same symbol as the samples? Name any stroke the samples have but A "
    "lacks (missing) and any stroke A has that the samples lack (extra). Rate the match 1 (different symbol) to 5 (same "
    "symbol, nothing missing). Reply only with JSON: {\"same_symbol\": true or false, \"missing\": \"...\", \"extra\": \"...\", \"rating\": 1-5}",
    "You are checking a font against real handwriting. Left box A: the font's drawing of a character. Right box B: eight "
    "real examples of a character written by hand. Does the drawing in A reproduce the handwritten character, with every "
    "loop, stem and tail? If a part is absent from A, say which part under \"missing\"; if A has a part the examples do not, "
    "say it under \"extra\" (write \"none\" if nothing). Score 1-5 (5 = faithful copy). JSON only: "
    "{\"same_symbol\": true/false, \"missing\": \"...\", \"extra\": \"...\", \"rating\": n}",
    "Look at the two panels. A = a clean master shape. B = several scanned handwritten instances. Question 1: do A and "
    "the instances show the same letter-form? Question 2: list strokes present in most instances but not in A. "
    "Question 3: list strokes in A not seen in the instances. Question 4: overall similarity from 1 (unrelated) to 5 "
    "(identical form, complete). Answer as JSON with keys same_symbol, missing, extra, rating.",
]


def render_mask(m, box):
    ys, xs = np.nonzero(m)
    p = 8
    c = m[max(0, ys.min() - p):ys.max() + p, max(0, xs.min() - p):xs.max() + p].astype(np.float32)
    s = min(box[0] / c.shape[1], box[1] / c.shape[0])
    g = cv2.resize((255 - c * 255).astype(np.uint8), (max(1, int(c.shape[1] * s)), max(1, int(c.shape[0] * s))), interpolation=cv2.INTER_AREA)
    im = Image.new("L", box, 255)
    im.paste(Image.fromarray(g), ((box[0] - g.shape[1]) // 2, (box[1] - g.shape[0]) // 2))
    return im


def tile(c, box):
    c = c.astype(np.float32) / 255
    return render_mask(c > 0.25, box) if (c > 0.25).any() else Image.new("L", box, 255)


def composite(master, crops, rng):
    W, H = 420, 210
    im = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(im)
    f = ImageFont.load_default(16)
    d.text((8, 4), "A", font=f, fill=0)
    d.text((172, 4), "B", font=f, fill=0)
    im.paste(render_mask(master, (150, 176)), (8, 26))
    d.line([165, 0, 165, H], fill=0, width=2)
    order = rng.permutation(len(crops))[:8]
    for j, i in enumerate(order):
        im.paste(tile(crops[i], (58, 86)), (172 + (j % 4) * 62, 26 + (j // 4) * 92))
    return im


def damage(m, rng):
    """erase one stroke region: a band (horizontal or vertical, whichever crosses more ink) holding ~30% of the ink."""
    ys, xs = np.nonzero(m)
    out = m.copy()
    if rng.random() < 0.5:
        lo = int(np.percentile(ys, rng.choice([5, 35, 65])))
        hi = int(np.percentile(ys, min(100, rng.choice([5, 35, 65]) + 30)))
        out[lo:hi + 1, :] = False
        return out, f"rows {lo}-{hi}"
    lo = int(np.percentile(xs, rng.choice([5, 35, 65])))
    hi = int(np.percentile(xs, min(100, rng.choice([5, 35, 65]) + 30)))
    out[:, lo:hi + 1] = False
    return out, f"cols {lo}-{hi}"


def ask(img, prompt):
    import io
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    body = {"model": MODEL, "max_tokens": 300, "temperature": 0.3, "top_p": 0.8,
            "chat_template_kwargs": {"enable_thinking": False},
            "messages": [{"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()}},
                {"type": "text", "text": prompt}]}]}
    t = time.time()
    r = urllib.request.urlopen(urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=1800)
    d = json.load(r)
    return d["choices"][0]["message"].get("content") or "", round(time.time() - t, 1)


def parse(txt):
    m = re.search(r"\{.*\}", txt, re.S)
    out = dict(same_symbol=None, missing=None, extra=None, rating=None)
    if not m:
        return out
    s = m.group(0)
    try:
        j = json.loads(s)
        out.update({k: j.get(k) for k in out})
    except Exception:
        for k in ("missing", "extra"):
            mm = re.search(rf'"{k}"\s*:\s*"([^"]*)"', s)
            out[k] = mm.group(1) if mm else None
        mm = re.search(r'"rating"\s*:\s*(\d)', s)
        out["rating"] = int(mm.group(1)) if mm else None
        mm = re.search(r'"same_symbol"\s*:\s*(true|false)', s)
        out["same_symbol"] = (mm.group(1) == "true") if mm else None
    try:
        out["rating"] = int(out["rating"]) if out["rating"] is not None else None
    except Exception:
        out["rating"] = None
    return out


def says_missing(v):
    if v is None:
        return False
    v = str(v).strip().lower()
    return bool(v) and not re.fullmatch(r"(none|nothing|no|n/a|na|-|none\.|no strokes? (are )?missing\.?|\[\]|\"\")", v)


def items():
    fs = np.load(K.WORK / "final_shapes.npz")
    soft = json.loads((K.OUT / "build_report.json").read_text())["soft_masters_not_used"]   # the font draws v2 there
    out = []
    names = []
    for p in sorted(MAST.glob("*.json")):
        d = json.loads(p.read_text())
        if d.get("status") != "mastered":
            continue
        key = f"VoynichWorkshop|{d['name']}"
        if key not in fs.files or d["name"] in soft:      # soft master not used in the font
            continue
        z = np.load(MAST / f"{d['name']}.npz")
        names.append(d["name"])
        out.append(dict(id=f"{d['name']}|unified", glyph=d["name"], hand=None, master=fs[key], crops=z["top"]))
        for h in K.HANDS:
            if f"M_h{h}" in z.files and f"top_h{h}" in z.files and f"VoynichWorkshop-Hand{h}|{d['name']}" in fs.files:
                out.append(dict(id=f"{d['name']}|hand{h}", glyph=d["name"], hand=h, master=fs[f"VoynichWorkshop-Hand{h}|{d['name']}"],
                                crops=z[f"top_h{h}"]))
    return out, names


def stage_run():
    its, names = items()
    done = set()
    if RAW.exists():
        for line in RAW.read_text().splitlines():
            r = json.loads(line)
            done.add((r["item"], r["condition"], r["run"]))
    by_glyph = {it["glyph"]: it for it in its if it["hand"] is None}
    # CPU budget: the shared machine runs at load ~90 and one answer takes minutes, so the plan is (in this order)
    # controls on CONTROL_GLYPHS, every unified master x 3, then hand masters x 3 while time allows (resumable).
    jobs = []
    for it in its:
        if it["hand"] is None and it["glyph"] in CONTROL_GLYPHS:
            for run in range(RUNS):
                jobs.append((0, it, "damaged", run))
                jobs.append((0, it, "wrong", run))
    for it in its:
        for run in range(RUNS):
            jobs.append((1 if it["hand"] is None else 2, it, "real", run))
    # the controls came out first: the model rates wrong-glyph pairs high under two of the three wordings, so it is not a
    # usable second opinion (summary: control_gate). Hand masters (level 2, ~210 answers at ~4 min each on the shared CPU)
    # are therefore not run; the unified masters are, for the record.
    jobs = [j for j in jobs if j[0] <= MAX_LEVEL]
    jobs.sort(key=lambda j: (j[0], j[3], j[2], j[1]["id"]))
    jobs = [(it, cond, run) for _, it, cond, run in jobs]
    for it, cond, run in jobs:
        if (it["id"], cond, run) in done:
            continue
        rng = np.random.default_rng(K.SEED + hash((it["id"], cond, run)) % 100000)
        master, crops, note = it["master"], it["crops"], None
        if cond == "wrong":
            other = [n for n in names if n != it["glyph"]]
            o = other[int(rng.integers(len(other)))]
            crops, note = by_glyph[o]["crops"], f"crops of {o}"
        if cond == "damaged":
            master, note = damage(master, rng)
        img = composite(master, crops, rng)
        prompt = PROMPTS[run % len(PROMPTS)]
        try:
            txt, secs = ask(img, prompt)
        except Exception as ex:
            print("error", it["id"], cond, run, ex, flush=True)
            time.sleep(30)
            continue
        rec = dict(item=it["id"], glyph=it["glyph"], hand=it["hand"], condition=cond, run=run, prompt=run % len(PROMPTS),
                   note=note, secs=secs, answer=txt[:1500], parsed=parse(txt))
        with open(RAW, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(it["id"], cond, run, secs, rec["parsed"], flush=True)


def stage_summary():
    recs = [json.loads(l) for l in RAW.read_text().splitlines()] if RAW.exists() else []
    by = collections.defaultdict(list)
    for r in recs:
        by[(r["item"], r["condition"])].append(r)

    def agg(rs):
        rat = [r["parsed"]["rating"] for r in rs if r["parsed"]["rating"] is not None]
        same = [r["parsed"]["same_symbol"] for r in rs if r["parsed"]["same_symbol"] is not None]
        miss = [says_missing(r["parsed"]["missing"]) for r in rs]
        return dict(n_runs=len(rs), ratings=rat, mean_rating=round(float(np.mean(rat)), 2) if rat else None,
                    same_votes=f"{sum(same)}/{len(same)}", runs_saying_missing=sum(miss),
                    agree_same=(len(set(same)) == 1) if same else None,
                    rating_spread=(max(rat) - min(rat)) if rat else None,
                    missing_text=[r["parsed"]["missing"] for r in rs if says_missing(r["parsed"]["missing"])],
                    extra_text=[r["parsed"]["extra"] for r in rs if says_missing(r["parsed"]["extra"])])
    per_item = {}
    for (item, cond), rs in by.items():
        per_item.setdefault(item, {})[cond] = agg(rs)
    real = {k: v["real"] for k, v in per_item.items() if "real" in v}
    flagged = sorted(k for k, v in real.items() if v["runs_saying_missing"] >= 2 or (v["mean_rating"] is not None and v["mean_rating"] <= 2.5))
    any_missing = sorted(k for k, v in real.items() if v["runs_saying_missing"] >= 1)

    def rate(cond, test):
        xs = [test(v[cond]) for v in per_item.values() if cond in v and v[cond]["n_runs"]]
        return (round(float(np.mean(xs)), 3), len(xs)) if xs else (None, 0)
    ctrl = dict(
        damaged_flagged_missing_majority=rate("damaged", lambda a: a["runs_saying_missing"] >= 2),
        damaged_flagged_missing_any=rate("damaged", lambda a: a["runs_saying_missing"] >= 1),
        wrong_rated_low=rate("wrong", lambda a: a["mean_rating"] is not None and a["mean_rating"] <= 2.5),
        wrong_said_not_same_majority=rate("wrong", lambda a: int(a["same_votes"].split("/")[0]) * 2 < int(a["same_votes"].split("/")[1] or 1)),
        real_said_same_majority=rate("real", lambda a: int(a["same_votes"].split("/")[0]) * 2 > int(a["same_votes"].split("/")[1] or 1)),
        mean_rating=dict(real=_mean([v["real"]["mean_rating"] for v in per_item.values() if "real" in v]),
                         damaged=_mean([v["damaged"]["mean_rating"] for v in per_item.values() if "damaged" in v]),
                         wrong=_mean([v["wrong"]["mean_rating"] for v in per_item.values() if "wrong" in v])),
        run_agreement_real=rate("real", lambda a: bool(a["agree_same"])),
        rating_spread_le1_real=rate("real", lambda a: a["rating_spread"] is not None and a["rating_spread"] <= 1))
    gate = dict(damaged_detected=(ctrl["damaged_flagged_missing_majority"][0] or 0) >= 0.7,
                wrong_rejected=(ctrl["wrong_rated_low"][0] or 0) >= 0.7)
    res = dict(model=MODEL, server="llama.cpp CPU-only (-ngl 0), local server",
               sampling=dict(temperature=0.3, top_p=0.8, thinking=False), runs_per_item=RUNS, prompts=PROMPTS,
               n_answers=len(recs), mean_secs=round(float(np.mean([r["secs"] for r in recs])), 1) if recs else None,
               controls=ctrl, control_gate=gate,
               status=("instrument passed controls" if all(gate.values()) else "instrument failed controls; not used"),
               reading=("controls pass: the model's flags can be used as a second opinion" if all(gate.values()) else
                        "instrument failed controls; not used. The model does not reliably reject a wrong glyph (and its "
                        "'missing stroke' text is boilerplate), so its answers on the real masters are not evidence either way "
                        "and are not counted anywhere (flags, vote cards, build); kept for the record only"),
               flagged_real=flagged, any_run_says_missing=any_missing, per_item=per_item)
    K.dump(K.OUT / "local_model_review.json", res)
    if RAW.exists():                                     # every answer, kept with the results
        (K.OUT / "local_model_review_raw.jsonl").write_text(RAW.read_text())
    sheet(flagged, per_item)
    print(json.dumps(dict(n=len(recs), controls=ctrl, gate=gate, flagged=flagged), indent=1)[:3000])


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return round(float(np.mean(xs)), 2) if xs else None


def sheet(flagged, per_item):
    if not flagged:
        return
    its = {it["id"]: it for it in items()[0]}
    f = ImageFont.load_default(14)
    rows = []
    for k in flagged:
        it = its.get(k)
        if it is None:
            continue
        im = composite(it["master"], it["crops"], np.random.default_rng(0)).convert("L")
        row = Image.new("L", (1100, 280), 255)
        row.paste(im, (0, 8))
        d = ImageDraw.Draw(row)
        a = per_item[k]["real"]
        d.text((540, 10), f"{k}: ratings {a['ratings']}, same {a['same_votes']}, missing in {a['runs_saying_missing']} runs", font=f, fill=0)
        y = 34
        for t in a["missing_text"][:3]:
            d.text((540, y), ("missing: " + str(t))[:80], font=f, fill=0)
            y += 20
        for t in a["extra_text"][:2]:
            d.text((540, y), ("extra: " + str(t))[:80], font=f, fill=80)
            y += 20
        rows.append(row)
    H = sum(r.height for r in rows) + 50
    out = Image.new("L", (1100, H), 255)
    ImageDraw.Draw(out).text((10, 10), "Masters flagged by the local vision model (bonsai-9b-ternary, CPU): A = master, B = crops", font=ImageFont.load_default(20), fill=0)
    y = 50
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    (K.OUT / "sheets").mkdir(parents=True, exist_ok=True)
    out.save(K.OUT / "sheets" / "local_model_flagged.png", optimize=True)


if __name__ == "__main__":
    for s in sys.argv[1:] or ["run", "summary"]:
        globals()["stage_" + s]()
