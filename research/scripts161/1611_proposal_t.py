#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 161 (Proposal T, Wave 5f): the published Timm & Schinner generator on the held-out R107_v2 battery
(Arm 1) and real line-faithful inventories (DALME FLOR / HP) and the DBNL Antidotarium Nicolai (Arm 2).

Prereg: scripts161/PREREG161_PROPOSAL_T_TS_CODE_REAL_LEDGERS.md (locked before any Voynich number).
Data:   python3 scripts161/1610_fetch_controls.py   (raw -> data161/raw/, git-ignored)
Run:    python3 scripts161/1611_proposal_t.py [--smoke]   (--smoke = controls only, results161/smoke_161.json)
Order:  controls -> results161/controls_161.json; stops if any gate fails; then results161/eval_161.json.
No meanings are assigned; numbers against controls only.
"""
from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import collections
import html
import importlib
import importlib.util
import json
import math
import multiprocessing as mp
import pathlib
import random
import re
import shutil
import subprocess
import sys
import time
import unicodedata

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
ROOT = main_root()
WT = code_root()           # R154/R157 import convention (checkout = origin/main)
sys.path.insert(0, str(WT / "scripts154"))
M4 = importlib.import_module("1541_m4_lexicalized_barcode")
L107, R119, R150 = M4.L107, M4.R119, M4.R150
L10 = M4.L10
import lib104  # noqa: E402  (on sys.path via lib107)
import common83 as C83  # noqa: E402


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, str(path))
    m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m
    sp.loader.exec_module(m)
    return m


R156 = _load("r156", BASE / "scripts156" / "1561_arm2_qo_ordinal.py")
R158 = _load("r158", BASE / "scripts158" / "1581_page_top_vs_mid_l1.py")

OUT = BASE / "results161"
WORK = OUT / "work"
RAW = BASE / "data161" / "raw"
OUT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)
JAR = RAW / "SelfCitationTextgenerator" / "executable" / "text-generator.jar"
SHIPPED_CONF = RAW / "SelfCitationTextgenerator" / "executable" / "conf.properties"
SHIPPED_OUT = RAW / "SelfCitationTextgenerator" / "executable" / "generate" / "generated_text.txt"
SPLIT_SEED = 11901
M4C_D = 5.0678
M5C_D = 4.0592
TS_SEEDS = list(range(1611, 1641))
TS_LINES = 1937
PAGE_LEN = 29
PF = R158.M1
NPROC = 14
N_SEEDS = 30


# ============================================================================ helpers
def zfin(x):
    return isinstance(x, (int, float)) and math.isfinite(x)


def summ(obs, null):
    null = np.asarray([v for v in null if zfin(v)], float)
    if not len(null) or not zfin(obs):
        return {"obs": obs, "null_mean": None, "null_sd": None, "z": None, "ratio": None, "n": int(len(null))}
    mu, sd = float(null.mean()), float(null.std(ddof=1)) if len(null) > 1 else 0.0
    return {"obs": float(obs), "null_mean": mu, "null_sd": sd, "z": (obs - mu) / sd if sd > 0 else None,
            "ratio": obs / mu if mu else None, "n": int(len(null))}


def p2(z):
    return math.erfc(abs(z) / math.sqrt(2)) if zfin(z) else None


def holm(d):
    ks = [k for k in d if d[k] is not None]
    ps = sorted((d[k], k) for k in ks)
    out, run = {k: None for k in d}, 0.0
    m = len(ps)
    for i, (p, k) in enumerate(ps):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


def pool():
    return mp.get_context("fork").Pool(NPROC)


def renumber(run, tag):
    return [dict(t, u=list(t["u"])) for t in run]


# ============================================================================ Arm 1: run the published jar
def ts_classes():
    cdir = WORK / "classes"
    if not (cdir / "TSHarness.class").exists():
        cdir.mkdir(exist_ok=True)
        subprocess.run(["javac", "-d", str(cdir), "-cp", str(JAR), str(HERE / "TSHarness.java")], check=True)
    return cdir


def run_ts(seed, lines=TS_LINES):
    rd = WORK / f"ts_{seed}_{lines}"
    out_tsv = rd / "out.tsv"
    if not out_tsv.exists():
        if rd.exists():
            shutil.rmtree(rd)
        (rd / "generate").mkdir(parents=True)
        conf = SHIPPED_CONF.read_text(encoding="utf8")
        conf = re.sub(r"(?m)^method\.random\.pseudo\.seed=.*$", f"method.random.pseudo.seed={seed}", conf)
        conf = re.sub(r"(?m)^text\.lines_to_create=.*$", f"text.lines_to_create={lines}", conf)
        conf = re.sub(r"(?m)^save\.path=.*$", "save.path=./generate/", conf)
        (rd / "conf.properties").write_text(conf, encoding="utf8")
        subprocess.run(["java", "-cp", f".:{ts_classes()}:{JAR}", "TSHarness", "out.tsv"], cwd=rd, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    rows = [l.split("\t", 1) for l in out_tsv.read_text(encoding="utf8").splitlines()]
    saved = [l for l in (rd / "generate" / "generated_text.txt").read_text(encoding="utf8").splitlines()
             if not l.startswith("#")]
    integrity = [r[1] for r in rows] == saved
    return rows, integrity


def ts_tokens(rows):
    n = len(rows)
    page_init = {0}
    lip = 1
    for i in range(1, n):
        lip += 1
        if lip == PAGE_LEN or i == n - 1:
            lip = 0
            if i + 1 < n:
                page_init.add(i + 1)
    assert all(rows[i][0] == "P" for i in page_init), "page-initial line not paragraph-initial"
    toks, pg_no, par_no = [], -1, -1
    for i, (flag, text) in enumerate(rows):
        if i in page_init:
            pg_no += 1
        if flag == "P":
            par_no += 1
        ws = text.split()
        pg = f"f{1001 + pg_no // 2}{'rv'[pg_no % 2]}"
        for j, w in enumerate(ws):
            toks.append({"w": w, "u": L10.tokenize(w, version="10b"), "pg": pg, "ln": f"ts{i}", "li": j == 0,
                         "lf": j == len(ws) - 1, "pi": flag == "P" and j == 0, "brk": False, "cu": "B", "hd": "3",
                         "se": "stars", "par": f"tsp{par_no}", "lt": "paragraph", "ok": True,
                         "sa": None if j == len(ws) - 1 else "certain"})
    return toks


# ============================================================================ extra structural metrics
def is_qo(t):
    return t["u"][0] == "qo"


def extras(run):
    """S1 q-prefix, S3 line-1 {p,f} ratio, exact-repeat descriptives on one running text."""
    n = len(run)
    qo = np.array([is_qo(t) for t in run])
    li = np.array([bool(t["li"]) for t in run])
    out = {"qo_share": float(qo.mean()),
           "qo_ls_ratio": float(qo[li].mean() / qo[~li].mean()) if qo[~li].mean() > 0 else float("nan")}
    lines = L107.lines_of(run)
    pi_line = [bool(run[ix[0]]["pi"]) for ix in lines]
    kk = [sum(any(u in PF for u in run[i]["u"]) for i in ix) for ix in lines]
    nn = [len(ix) for ix in lines]
    a = np.array(pi_line)
    out["l1_pf_ratio"] = float(R158.ratio(np.array(kk), np.array(nn), a, ~a))
    same = sum(1 for ix in lines for i, j in zip(ix[:-1], ix[1:]) if run[i]["w"] == run[j]["w"])
    pairs = sum(len(ix) - 1 for ix in lines)
    out["adj_repeat_per_1000"] = 1000.0 * same / max(pairs, 1)
    sp, tot = 0, 0
    for a_ix, b_ix in zip(lines[:-1], lines[1:]):
        if run[a_ix[0]]["pg"] != run[b_ix[0]]["pg"]:
            continue
        for k, i in enumerate(b_ix):
            if k < len(a_ix):
                tot += 1
                sp += run[i]["w"] == run[a_ix[k]]["w"]
    out["same_pos_prev_line_share"] = sp / max(tot, 1)
    return out


def arr_view(run):
    pages = {v: i for i, v in enumerate(dict.fromkeys(t["pg"] for t in run))}
    pid = np.array([pages[t["pg"]] for t in run])
    order = np.argsort(pid, kind="stable")
    return pid, order


def lag_profile(run, seed, n=200):
    """R156 S4 lag profile (lags 2..12, same page) of the qo- indicator; z per lag vs within-page shuffles."""
    pid, order = arr_view(run)
    assert np.all(np.diff(pid[order]) >= 0)
    m = np.array([is_qo(t) for t in run])[order]
    pid = pid[order]
    r = R156.s4_counts(m, pid)
    rng = np.random.default_rng(seed)
    nul = np.array([R156.s4_counts(m[R156.block_perm(pid, rng)], pid) for _ in range(n)])
    mu, sd = nul.mean(0), nul.std(0, ddof=1)
    z = (r - mu) / np.where(sd > 0, sd, np.nan)
    z2 = float(z[0])
    det = bool(np.isfinite(z2) and z2 >= 3 and int(np.nanargmax(z)) == 0)
    return {"z_by_lag": [None if not np.isfinite(v) else round(float(v), 3) for v in z], "z_lag2": z2,
            "lag2_obs": float(r[0]), "lag2_null_mean": float(mu[0]), "lag2_null_sd": float(sd[0]),
            "lag2_ratio": float(r[0] / mu[0]) if mu[0] > 0 else None, "detected": det}


def l1_test(run, seed, n=500):
    lines = L107.lines_of(run)
    pg = np.array([hash(run[ix[0]]["pg"]) for ix in lines])
    a = np.array([bool(run[ix[0]]["pi"]) for ix in lines])
    k = np.array([sum(any(u in PF for u in run[i]["u"]) for i in ix) for ix in lines])
    nn = np.array([len(ix) for ix in lines])
    o = np.lexsort((np.arange(len(pg)), pg))
    pg, a, k, nn = pg[o], a[o], k[o], nn[o]
    obs = R158.ratio(k, nn, a, ~a)
    rng = np.random.default_rng(seed)
    nul = []
    for _ in range(n):
        pl = a[R158.block_perm(pg, rng)]
        nul.append(R158.ratio(k, nn, pl, ~pl))
    s = summ(obs, nul)
    s["p"] = float((1 + np.sum(np.array(nul) >= obs)) / (1 + len(nul))) if zfin(obs) else None
    s["detected"] = bool(zfin(obs) and obs > 1 and s["p"] < 0.01)
    return s


# ============================================================================ line trio (C1, cpl, C10+)
def wo_res(run):
    run = [L107.set_w(dict(t, u=list(t["u"]))) for t in run]
    cls = L107.pos_class(run)
    key = lambda i, t: (t["pg"], cls[i], t["u"][0], t["u"][-1])  # noqa: E731
    sh = [L107.shuffle_groups(run, key, 107450 + s) for s in range(30)]
    out = {}
    for d in (1, 2):
        r0 = L10.word_mi(run, d, within="line", top_k=50)
        out[f"wo_res{d}"] = float(r0 - np.mean([L10.word_mi(x, d, within="line", top_k=50) for x in sh]))
    return out


def trio(run, cpl_null=100):
    run = [L107.set_w(dict(t, u=list(t["u"]))) for t in run]
    out = {"closure": float(lib104.closure_ratio(run)), "cpl": float(C83.line_metrics(run, n_null=cpl_null)["cpl"])}
    out.update(wo_res(run))
    out["n_tokens"] = len(run)
    out["n_lines"] = len(L107.lines_of(run))
    return out


def shuffle_within(run, keyfn, seed):
    return L107.shuffle_groups([L107.set_w(dict(t, u=list(t["u"]))) for t in run], keyfn, seed)


# ============================================================================ Arm 2: parse controls
def norm_words(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c)).replace("j", "i").replace("v", "u")
    return re.findall(r"[a-z0-9]+", s)


def mk_run(pages, tag):
    """pages: list of list-of-(line_words, para_initial) -> tokens."""
    toks, li = [], 0
    for p_i, lines in enumerate(pages):
        for (ws, pi) in lines:
            li += 1
            for j, w in enumerate(ws):
                toks.append({"w": w, "u": list(w), "pg": f"{tag}{p_i}", "ln": f"{tag}l{li}", "li": j == 0,
                             "lf": j == len(ws) - 1, "pi": bool(pi and j == 0), "brk": False, "cu": None,
                             "hd": None, "se": tag, "par": f"{tag}p{p_i}", "lt": "paragraph", "ok": True})
    return toks


def parse_flor():
    pages, seen = [], set()
    for f in sorted((RAW / "ftp").glob("*_verbatim.txt")):
        cur, blank = [], True
        for raw in f.read_text(encoding="utf8").splitlines():
            s = raw.strip()
            if re.fullmatch(r"\(f\.[^)]*\)", s):
                if cur:
                    pages.append(cur)
                cur, blank = [], True
                continue
            if re.fullmatch(r"\(Column \d+\)", s) or not s:
                blank = True
                continue
            s = s.replace("(indent)", " ").replace("???", " ").replace("|", "")
            s = s.replace("(", " ").replace(")", " ")
            ws = norm_words(s)
            if ws:
                cur.append((ws, blank or not cur))
                blank = False
        if cur:
            pages.append(cur)
    out = []
    for p in pages:
        k = tuple(" ".join(w) for w, _ in p)
        if k not in seen:
            seen.add(k)
            out.append(p)
    return out


def tei_text(tei):
    t = re.sub(r"<note\b.*?</note>", " ", tei, flags=re.S)
    t = re.sub(r"<del\b.*?</del>", "", t, flags=re.S)
    t = re.sub(r"<choice>\s*<abbr>.*?</abbr>\s*<expan>(.*?)</expan>\s*</choice>", r"\1", t, flags=re.S)
    t = re.sub(r"<pc\b[^>]*>.*?</pc>", "", t, flags=re.S)
    t = re.sub(r"<[^>]+>", "", t)
    return html.unescape(t)


def parse_hp():
    pages, seen, meta = [], set(), []
    for f in sorted((RAW / "dalme_hp").glob("*.json")):
        rec = json.load(open(f, encoding="utf8"))
        nf = 0
        for fo in sorted(rec["folios"], key=lambda x: x.get("pageOrder") or 0):
            if not fo.get("tei"):
                continue
            cur, blank = [], True
            for raw in tei_text(fo["tei"]).split("\n"):
                ws = norm_words(raw)
                if not ws:
                    blank = True
                    continue
                cur.append((ws, blank or not cur))
                blank = False
            k = tuple(" ".join(w) for w, _ in cur)
            if cur and k not in seen:
                seen.add(k)
                pages.append(cur)
                nf += 1
        meta.append({"record": rec["label"], "uuid": rec["uuid"], "folios_used": nf, "date": rec["meta"].get("Date")})
    return pages, meta


def parse_dbnl():
    x = (RAW / "dbnl" / "_ant004wsva01.xml").read_text(encoding="utf8")
    secs = re.findall(r'<div type="section"([^>]*)>(.*?)(?=<div type="section"|</body>)', x, flags=re.S)
    out = {"la": [], "nl": []}
    for attrs, body in secs:
        m = re.search(r'lang="(\w+)"', attrs)
        if not m or m.group(1) not in out:
            continue
        body = re.sub(r"<note\b.*?</note>", " ", body, flags=re.S)
        body = re.sub(r"<head\b.*?</head>", " ", body, flags=re.S)
        body = html.unescape(re.sub(r"<[^>]+>", "", body))
        clauses = [norm_words(c) for c in re.split(r"[.;:\u00b6]", body)]
        clauses = [c for c in clauses if len(c) >= 2]
        if clauses:
            out[m.group(1)].append([(c, i == 0) for i, c in enumerate(clauses)])
    return out


def reflow(words, pages_tpl, rng):
    """Reflow a word stream onto lines/pages drawn from a template corpus's line-length and lines-per-page lists."""
    llens = [len(ws) for p in pages_tpl for ws, _ in p]
    plens = [len(p) for p in pages_tpl]
    need = sum(llens)
    start = rng.randrange(0, max(1, len(words) - need - 1))
    i, pages = start, []
    while i - start < need and i < len(words):
        cur = []
        for _ in range(rng.choice(plens)):
            k = rng.choice(llens)
            cur.append((words[i:i + k], not cur))
            i += k
            if i - start >= need or i >= len(words):
                break
        pages.append([c for c in cur if c[0]])
    return pages


HP_N = 17489   # Addendum A fix 1: HP scored at the voynich_EVAL size


def page_subsample(pages, n_tok, seed):
    rng = random.Random(seed)
    idx = list(range(len(pages)))
    rng.shuffle(idx)
    take, s = [], 0
    for k in idx:
        take.append(k)
        s += sum(len(ws) for ws, _ in pages[k])
        if s >= n_tok:
            break
    return [pages[k] for k in sorted(take)]


def voy_subsample(n_tok, seed):
    voy = L107.voynich()
    order = list(dict.fromkeys(t["pg"] for t in voy))
    cnt = collections.Counter(t["pg"] for t in voy)
    rng = random.Random(seed)
    sh = order[:]
    rng.shuffle(sh)
    take, s = set(), 0
    for p in sh:
        take.add(p)
        s += cnt[p]
        if s >= n_tok:
            break
    return [t for t in voy if t["pg"] in take]


# ============================================================================ parallel jobs (fork; caches warm)
G = {}


def job_battery(args):
    kind, payload = args
    if kind == "ts":
        rows, ok = run_ts(payload)
        run = ts_tokens(rows)
        bat = L107.battery(run, [])
        ex = extras(run)
        lag = lag_profile(run, 16100 + payload)
        l1 = l1_test(run, 16150 + payload, n=200)
        cb = R150.eval_r144_r145_r148(run, seed=1611)
        r121 = R150.eval_r121_leaf_turn(run, n_perm=300, seed=16190 + payload)
        return {"seed": payload, "integrity": ok, "n_tokens": len(run), "n_lines": len(L107.lines_of(run)),
                "n_pages": len({t["pg"] for t in run}), "battery": bat, "extras": ex, "lag": lag, "l1": l1,
                "cross_battery": cb, "r121": r121}
    raise ValueError(kind)


def job_trio(args):
    tag, run, extra = args
    r = trio(run)
    r["tag"] = tag
    r.update(extra or {})
    return r


def job_closure_null(args):
    tag, run, seed = args
    sh = shuffle_within(run, lambda i, t: t["pg"], seed)
    r = trio(sh, cpl_null=30)
    r["tag"] = tag
    return r


def job_boot_cpl(args):
    pages, seed = args
    rng = random.Random(seed)
    pick = [rng.randrange(len(pages)) for _ in pages]
    run = mk_run([pages[k] for k in pick], "bt")
    return float(C83.line_metrics([L107.set_w(t) for t in run], n_null=30)["cpl"])


def page_shuffle(run, seed):
    return shuffle_within(run, lambda i, t: t["pg"], seed)


def plant_lag2(run, seed):
    rng = random.Random(seed)
    run = page_shuffle(run, seed)
    lines = L107.lines_of(run)
    pos = {}
    for ix in lines:
        for k, i in enumerate(ix):
            pos[i] = (ix, k)
    bypage = collections.defaultdict(list)
    for i, t in enumerate(run):
        if is_qo(t):
            bypage[t["pg"]].append(i)
    qos = [i for i, t in enumerate(run) if is_qo(t)]
    rng.shuffle(qos)
    for i in qos:
        if rng.random() >= 0.3 or not is_qo(run[i]):
            continue
        ix, k = pos[i]
        if k + 2 >= len(ix):
            continue
        j = ix[k + 2]
        cands = [q for q in bypage[run[i]["pg"]] if q not in ix and is_qo(run[q])]
        if not cands:
            continue
        q = rng.choice(cands)
        run[j], run[q] = dict(run[j], u=run[q]["u"], w=run[q]["w"]), dict(run[q], u=run[j]["u"], w=run[j]["w"])
    return run


def plant_l1(run, seed):
    rng = random.Random(seed)
    run = page_shuffle(run, seed)
    lines = L107.lines_of(run)
    pil = collections.defaultdict(list)
    for ix in lines:
        if run[ix[0]]["pi"]:
            pil[run[ix[0]]["pg"]].extend(ix)
    for ix in lines:
        if run[ix[0]]["pi"]:
            continue
        for i in ix:
            if any(u in PF for u in run[i]["u"]) and rng.random() < 0.5:
                c = [j for j in pil[run[i]["pg"]] if not any(u in PF for u in run[j]["u"])]
                if c:
                    j = rng.choice(c)
                    run[i], run[j] = dict(run[i], u=run[j]["u"], w=run[j]["w"]), dict(run[j], u=run[i]["u"], w=run[i]["w"])
    return run


def r121_synth(run, seed, copy):
    rng = random.Random(seed)
    us = [list(t["u"]) for t in run]
    rng.shuffle(us)
    toks = []
    for k in range(0, len(us) - 119, 120):
        pg_no = k // 120
        pg = f"f{1001 + pg_no // 2}{'rv'[pg_no % 2]}"
        for j in range(120):
            toks.append({"u": us[k + j], "pg": pg, "ln": f"{pg}_{j // 10}", "li": j % 10 == 0, "lf": j % 10 == 9,
                         "pi": j == 0, "brk": False, "cu": "B", "hd": "3", "se": "stars"})
    if copy:
        byp = collections.defaultdict(list)
        for i, t in enumerate(toks):
            byp[t["pg"]].append(i)
        for pg, ix in byp.items():
            if pg.endswith("v") and pg[:-1] + "r" in byp:
                src = byp[pg[:-1] + "r"]
                for i in rng.sample(ix, int(0.2 * len(ix))):
                    toks[i]["u"] = list(toks[rng.choice(src)]["u"])
    return toks


def job_ctrl(args):
    kind, seed = args
    er = G["er"]
    if kind in ("nc_line", "nc_sec"):
        key = (lambda i, t: t["ln"]) if kind == "nc_line" else (lambda i, t: t["se"])
        sh = shuffle_within(er, key, seed)
        r = trio(sh)
        z = {m: (r[m] - G["eval_bat"][m]) / G["sd_half"][m] for m in ("closure", "cpl", "wo_res1", "wo_res2")}
        return {"kind": kind, "seed": seed, **r, "z": z,
                "c10p_met": bool(abs(z["wo_res1"]) <= 2 and abs(z["wo_res2"]) <= 2),
                "line_met": bool(abs(z["closure"]) <= 2 and abs(z["cpl"]) <= 2)}
    if kind in ("pc_lag2", "nc_lag2"):
        run = plant_lag2(er, seed) if kind == "pc_lag2" else page_shuffle(er, seed)
        return {"kind": kind, "seed": seed, **lag_profile(run, seed)}
    if kind in ("pc_l1", "nc_l1"):
        run = plant_l1(er, seed) if kind == "pc_l1" else page_shuffle(er, seed)
        return {"kind": kind, "seed": seed, **l1_test(run, seed)}
    if kind in ("pc_r121", "nc_r121"):
        run = r121_synth(er, seed, kind == "pc_r121")
        r = R150.eval_r121_leaf_turn(run, n_perm=300, seed=seed)
        r["detected"] = bool(r["turn_whole"] > 1.05 and r["turn_p"] <= 0.02)
        return {"kind": kind, "seed": seed, **r}
    raise ValueError(kind)


# ============================================================================ Arm 2 gate
def ref_stats(rows):
    out = {}
    for m in ("closure", "cpl", "wo_res1", "wo_res2"):
        v = np.array([r[m] for r in rows if zfin(r[m])], float)
        out[m] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)), "n": int(len(v))}
    return out


def ledger_gate(x, ref):
    z = {m: (x[m] - ref[m]["mean"]) / ref[m]["sd"] if ref[m]["sd"] > 0 and zfin(x[m]) else None
         for m in ("closure", "cpl", "wo_res1")}
    band = bool(zfin(x["cpl"]) and 1.10 <= x["cpl"] <= 1.30)
    match = bool(band and z["closure"] is not None and abs(z["closure"]) <= 3)   # Addendum A fix 2
    return z, band, match


# ============================================================================ main
def main():
    smoke = "--smoke" in sys.argv
    t0 = time.time()
    print("=== ROUND 161: PROPOSAL T ===", flush=True)
    r119 = json.load(open(WT / "results119" / "r107v2_wave3_ac.json"))
    sd_half = r119["split_design"]["sd_half"]
    canon, _, _ = R119.build_equal_token_bifolium_split(seed=SPLIT_SEED)
    R119.install_split(canon)
    fr, fl = L107.half("fit")
    er, el = L107.half("eval")
    G.update(er=er, sd_half=sd_half)
    L107.page_meta()
    # ---- data parse (no metrics yet)
    flor = parse_flor()
    hp, hp_meta = parse_hp()
    dbnl = parse_dbnl()
    corp = {"FLOR": flor, "HP": hp}
    sizes = {k: sum(len(ws) for p in v for ws, _ in p) for k, v in corp.items()}
    nlines = {k: sum(len(p) for p in v) for k, v in corp.items()}
    hp_subs = [page_subsample(hp, HP_N, 16800 + s) for s in range(N_SEEDS)]
    ref_n = {"FLOR": sizes["FLOR"], "HP": HP_N}
    tpl = {"FLOR": flor, "HP": hp_subs[0]}
    print(f"  FLOR {sizes['FLOR']} tok / {nlines['FLOR']} lines / {len(flor)} pages; HP {sizes['HP']} tok / "
          f"{nlines['HP']} lines / {len(hp)} pages; DBNL la {len(dbnl['la'])} nl {len(dbnl['nl'])} recipes", flush=True)

    # ---- harness integrity: shipped seed 19 must reproduce the published output
    rd = WORK / "ts_19_1200"
    if not (rd / "out.tsv").exists():
        if rd.exists():
            shutil.rmtree(rd)
        (rd / "generate").mkdir(parents=True)
        shutil.copy(SHIPPED_CONF, rd / "conf.properties")
        subprocess.run(["java", "-cp", f".:{ts_classes()}:{JAR}", "TSHarness", "out.tsv"], cwd=rd, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shipped_ok = (rd / "generate" / "generated_text.txt").read_bytes() == SHIPPED_OUT.read_bytes()
    _, h19 = run_ts(19, 1200)

    # ---- controls
    fit_bat = L107.battery(fr, fl)
    eval_bat = L107.battery(er, el)
    G["eval_bat"] = eval_bat
    sanity = R119.eval_against_target(fit_bat, eval_bat, sd_half)
    pc_own = bool(sanity["n_constraints_met"] == 14 and sanity["D"] <= 1.20)
    print(f"  PC-OWN-HALF {sanity['n_constraints_met']}/14 D={sanity['D']} -> {pc_own}", flush=True)

    jobs = [("nc_line", 16300 + s) for s in range(N_SEEDS)] + [("nc_sec", 16330 + s) for s in range(N_SEEDS)]
    jobs += [("pc_lag2", 16400 + s) for s in range(N_SEEDS)] + [("nc_lag2", 16400 + s) for s in range(N_SEEDS)]
    jobs += [("pc_l1", 16430 + s) for s in range(N_SEEDS)] + [("nc_l1", 16430 + s) for s in range(N_SEEDS)]
    jobs += [("pc_r121", 16460 + s) for s in range(N_SEEDS)] + [("nc_r121", 16460 + s) for s in range(N_SEEDS)]
    with pool() as P:
        cres = P.map(job_ctrl, jobs, chunksize=1)
    by = collections.defaultdict(list)
    for r in cres:
        by[r["kind"]].append(r)
    rate = lambda k, f: float(np.mean([bool(r[f]) for r in by[k]]))  # noqa: E731
    fam = {
        "NC-SHUF-LINE": {"c10p_FPR": rate("nc_line", "c10p_met"), "line_FPR": rate("nc_line", "line_met")},
        "NC-SHUF-SECTION": {"c10p_FPR": rate("nc_sec", "c10p_met"), "line_FPR": rate("nc_sec", "line_met")},
        "PC-LAG2": {"power": rate("pc_lag2", "detected")}, "NC-LAG2": {"FPR": rate("nc_lag2", "detected")},
        "PC-L1PF": {"power": rate("pc_l1", "detected")}, "NC-L1PF": {"FPR": rate("nc_l1", "detected")},
        "PC-R121": {"power": rate("pc_r121", "detected")}, "NC-R121": {"FPR": rate("nc_r121", "detected")},
    }
    fam["NC-SHUF-SECTION"]["pass"] = bool(fam["NC-SHUF-SECTION"]["c10p_FPR"] <= 0.05 and fam["NC-SHUF-SECTION"]["line_FPR"] <= 0.05)
    fam["NC-SHUF-LINE"]["pass"] = bool(fam["NC-SHUF-LINE"]["line_FPR"] <= 0.05)   # Addendum A fix 2
    fam["NC-SHUF-LINE"]["c10p_gate_note"] = "C10+ FPR > 0.05 -> C10+ INSTRUMENT_BLIND as a pass criterion (Addendum A)"
    fam["NC-SHUF-LINE"]["c10p_certified"] = bool(fam["NC-SHUF-LINE"]["c10p_FPR"] <= 0.05)
    for k in ("PC-LAG2", "PC-L1PF", "PC-R121"):
        fam[k]["pass"] = bool(fam[k]["power"] >= 0.80)
    for k in ("NC-LAG2", "NC-L1PF", "NC-R121"):
        fam[k]["pass"] = bool(fam[k]["FPR"] <= 0.05)
    print("  ", {k: v for k, v in fam.items()}, flush=True)

    # ---- Arm 2 references, PC-ARM2, NC-PROSE (controls)
    tj = []
    for cname, n in ref_n.items():
        for s in range(N_SEEDS):
            tj.append((f"ref_{cname}", voy_subsample(n, 16120 + s), {"seed": 16120 + s}))
            tj.append((f"pc_{cname}", voy_subsample(n, 16150 + s), {"seed": 16150 + s}))
    prose = {lang: [list(t["u"]) for t in L10.load_corpus(lang, version="10b")] for lang in ("latin_bede", "italian_prose")}
    k = 0
    for lang, us in prose.items():
        words = ["".join(u) for u in us]
        for cname, tp in tpl.items():
            for s in range(N_SEEDS):
                rng = random.Random(16500 + k)
                k += 1
                tj.append((f"prose_{lang}_{cname}", mk_run(reflow(words, tp, rng), "pr"), {"seed": 16500 + k}))
    with pool() as P:
        tres = P.map(job_trio, tj, chunksize=1)
    tby = collections.defaultdict(list)
    for r in tres:
        tby[r["tag"]].append(r)
    refs = {c: ref_stats(tby[f"ref_{c}"]) for c in corp}
    arm2_ctrl = {}
    for c in corp:
        pcm = [ledger_gate(r, refs[c])[2] for r in tby[f"pc_{c}"]]
        arm2_ctrl[f"PC-ARM2_{c}"] = {"power": float(np.mean(pcm)), "pass": bool(np.mean(pcm) >= 0.80),
                                     "cpl_in_band": float(np.mean([1.10 <= r["cpl"] <= 1.30 for r in tby[f"pc_{c}"]]))}
        for lang in prose:
            pm = [ledger_gate(r, refs[c])[2] for r in tby[f"prose_{lang}_{c}"]]
            arm2_ctrl[f"NC-PROSE_{lang}_{c}"] = {"FPR": float(np.mean(pm)), "pass": bool(np.mean(pm) <= 0.10),
                                                 "mean_cpl": float(np.nanmean([r["cpl"] for r in tby[f"prose_{lang}_{c}"]])),
                                                 "mean_closure": float(np.nanmean([r["closure"] for r in tby[f"prose_{lang}_{c}"]])),
                                                 "mean_wo_res1": float(np.nanmean([r["wo_res1"] for r in tby[f"prose_{lang}_{c}"]]))}
    print("  ARM2 controls", arm2_ctrl, flush=True)
    data_gate = {c: bool(sizes[c] >= 2000 and nlines[c] >= 300) for c in corp}

    gates = {"harness_shipped_seed19_identical": bool(shipped_ok and h19), "PC-OWN-HALF": pc_own}
    gates.update({k: v["pass"] for k, v in fam.items()})
    gates.update({k: v["pass"] for k, v in arm2_ctrl.items() if data_gate[k.split("_")[-1]]})
    ctrl = {"all_passed": all(gates.values()), "gates": gates, "families": fam, "arm2_controls": arm2_ctrl,
            "arm2_refs": refs, "pc_own_half": sanity, "data": {"sizes": sizes, "lines": nlines,
            "pages": {c: len(v) for c, v in corp.items()}, "hp_records": hp_meta, "data_gate": data_gate,
            "dbnl_recipes": {k: len(v) for k, v in dbnl.items()}},
            "raw_control_runs": {k: v for k, v in by.items()}, "elapsed_sec": round(time.time() - t0, 1)}
    (OUT / ("smoke_161.json" if smoke else "controls_161.json")).write_text(json.dumps(ctrl, indent=1, default=str))
    print("  GATES:", gates, flush=True)
    if smoke:
        print(f"smoke done in {time.time()-t0:.0f}s (controls only)")
        return
    if not ctrl["all_passed"]:
        raise SystemExit("Round 161 controls FAILED: refusing to evaluate Voynich / controls")
    print("=== ALL CONTROLS PASS ===", flush=True)

    # ======================================================== Arm 1 evaluation
    with pool() as P:
        ts = P.map(job_battery, [("ts", s) for s in TS_SEEDS], chunksize=1)
    assert all(r["integrity"] for r in ts)
    mv = L107.mean_vec([r["battery"] for r in ts])
    ev = R119.eval_against_target(mv, eval_bat, sd_half)
    per_seed = [R119.eval_against_target(r["battery"], eval_bat, sd_half)["D"] for r in ts]
    ev["per_seed_D"] = {"mean": float(np.mean(per_seed)), "sd": float(np.std(per_seed, ddof=1)),
                        "min": float(np.min(per_seed)), "max": float(np.max(per_seed)), "values": per_seed}
    nolab = [m for m in L107.METRICS if m not in ("lab_o_ex", "lab_att")]

    def d24(zs):
        v = [min(abs(zs[m]), 10.0) if zs.get(m) is not None else 10.0 for m in nolab]
        return float(np.sqrt(np.mean(np.square(v))))

    e154 = json.load(open(WT / "results154" / "eval_154.json"))["arms"]["M4c_plus_phrase_order"]
    e157 = json.load(open(WT / "results157" / "eval_157a.json"))["arms"]["M5c_plus_register"]
    d24s = {"TS": d24(ev["z_scores"]), "M4c": d24(e154["z_scores"]), "M5c": d24(e157["z_scores"])}
    # stars-B EVAL subset, descriptive
    stars_pages = {t["pg"] for t in er if t["se"] == "stars" and t["cu"] == "B"}
    sb = L107.battery([t for t in er if t["pg"] in stars_pages], [t for t in el if t["pg"] in stars_pages])
    ev_stars = R119.eval_against_target(mv, sb, sd_half)

    # Voynich EVAL references for S1/S3/descriptives; sd over 60 random equal-token page halves
    v_ex = extras(er)
    halves = [h for s in L107.SPLIT_SEEDS for h in L107.page_split(s)]
    hx = [extras(h[0]) for h in halves]
    sd_ex = {m: float(np.std([h[m] for h in hx], ddof=1)) for m in v_ex}
    v_lag = lag_profile(er, 16099)
    v_l1 = l1_test(er, 16149)
    v_cb = R150.eval_r144_r145_r148(er, seed=1611)
    ts_ex = {m: float(np.mean([r["extras"][m] for r in ts])) for m in v_ex}
    ts_ex_sd = {m: float(np.std([r["extras"][m] for r in ts], ddof=1)) for m in v_ex}
    z_ex = {m: (ts_ex[m] - v_ex[m]) / sd_ex[m] if sd_ex[m] > 0 else None for m in v_ex}
    sb_vals = [r["cross_battery"]["slot_balance"] for r in ts]
    lag_det = float(np.mean([r["lag"]["detected"] for r in ts]))
    r121_ok = [bool(r["r121"]["turn_whole"] > 1.05 and r["r121"]["turn_p"] <= 0.02 and r["r121"]["facing_p"] > 0.05)
               for r in ts]
    S = {"S1_q_prefix": bool(abs(z_ex["qo_share"]) <= 3 and abs(z_ex["qo_ls_ratio"]) <= 3),
         "S2_slot_balance": bool(np.mean(sb_vals) >= 0.65),
         "S3_line1_pf": bool(abs(z_ex["l1_pf_ratio"]) <= 3),
         "S4_r121": bool(np.mean(r121_ok) >= 0.5),
         "S5_lag2_rhythm": bool(lag_det >= 0.5)}
    ph = holm({"S1a_qo_share": p2(z_ex["qo_share"]), "S1b_qo_ls_ratio": p2(z_ex["qo_ls_ratio"]),
               "S3_l1_pf": p2(z_ex["l1_pf_ratio"]),
               "S4_r121_turn_p_median": float(np.median([r["r121"]["turn_p"] for r in ts])),
               "S5_lag2_p_median": float(np.median([p2(r["lag"]["z_lag2"]) or 1.0 for r in ts]))})
    n_fail_s14 = sum(not S[k] for k in ("S1_q_prefix", "S2_slot_balance", "S3_line1_pf", "S4_r121"))
    c10p_cert = fam["NC-SHUF-LINE"]["c10p_certified"]
    n_cert = ev["n_constraints_met"] - (0 if c10p_cert else int(ev["constraints_met"]["C10+"]))
    ev["n_constraints_met_c10p_forced_unmet"] = int(n_cert)
    if ev["D"] < M4C_D and n_cert >= 12 and S["S2_slot_balance"] and S["S5_lag2_rhythm"]:
        v1 = "TS_COMPETITIVE"
    else:
        v1 = "TS_PARTIAL_OR_FAIL"
    arm1 = {"verdict": v1, "eval": ev, "D24": d24s, "eval_vs_starsB_descriptive": ev_stars,
            "checks": S, "n_failed_S1_S4": n_fail_s14, "D_ge_M4c": bool(ev["D"] >= M4C_D), "p_holm": ph,
            "extras": {"voynich_eval": v_ex, "sd_halves": sd_ex, "ts_mean": ts_ex, "ts_sd": ts_ex_sd, "z": z_ex},
            "slot_balance": {"ts_mean": float(np.mean(sb_vals)), "ts_sd": float(np.std(sb_vals, ddof=1)),
                             "voynich_eval": v_cb["slot_balance"], "ts_cross_mean": {k: float(np.mean([r["cross_battery"][k] for r in ts])) for k in ts[0]["cross_battery"]},
                             "voynich_eval_cross": v_cb},
            "lag2": {"ts_detect_rate": lag_det, "ts_z_lag2_mean": float(np.mean([r["lag"]["z_lag2"] for r in ts])),
                     "ts_z_by_lag_mean": [float(np.mean([r["lag"]["z_by_lag"][i] or 0 for r in ts])) for i in range(11)],
                     "voynich_eval": v_lag},
            "line1_pf": {"ts_ratio_mean": float(np.mean([r["l1"]["obs"] for r in ts])),
                         "ts_detect_rate": float(np.mean([r["l1"]["detected"] for r in ts])), "voynich_eval": v_l1},
            "r121": {"ts_pass_rate": float(np.mean(r121_ok)),
                     "ts_turn_mean": float(np.mean([r["r121"]["turn_whole"] for r in ts])),
                     "ts_facing_mean": float(np.mean([r["r121"]["facing_whole"] for r in ts])),
                     "ts_turn_p_median": float(np.median([r["r121"]["turn_p"] for r in ts])),
                     "ts_facing_p_median": float(np.median([r["r121"]["facing_p"] for r in ts]))},
            "per_seed": [{k: r[k] for k in ("seed", "n_tokens", "n_lines", "n_pages", "extras", "lag", "l1", "r121")} |
                         {"slot_balance": r["cross_battery"]["slot_balance"]} for r in ts],
            "ts_battery_mean_vector": mv}
    print(f"=== ARM 1: {v1}  D={ev['D']} ({ev['n_constraints_met']}/14, {ev['n_metrics_met']}/26) D24={d24s} "
          f"checks={S} ===", flush=True)

    # ======================================================== Arm 2 evaluation
    flor_run = mk_run(flor, "FLOR")
    hp_runs = [mk_run(sp, f"HP{s}_") for s, sp in enumerate(hp_subs)]
    jobs = [("FLOR", flor_run, None)] + [("HP", r, {"sub": s}) for s, r in enumerate(hp_runs)]
    nj = [("null_FLOR", flor_run, 16200 + s) for s in range(N_SEEDS)] + \
         [("null_HP", hp_runs[s], 16200 + s) for s in range(N_SEEDS)]
    bj = [(flor, 16700 + b) for b in range(200)]
    with pool() as P:
        obs_all = P.map(job_trio, jobs, chunksize=1)
        nul = P.map(job_closure_null, nj, chunksize=1)
        boots = P.map(job_boot_cpl, bj, chunksize=2)
    hp_obs = [r for r in obs_all if r["tag"] == "HP"]
    obs = [obs_all[0], {m: float(np.median([r[m] for r in hp_obs])) for m in ("closure", "cpl", "wo_res1", "wo_res2", "n_tokens", "n_lines")}]
    arm2 = {}
    for i, c in enumerate(corp):
        x = obs[i]
        z, band, match = ledger_gate(x, refs[c])
        ps = holm({m: p2(z[m]) for m in z})
        bt = np.array(boots if c == "FLOR" else [r["cpl"] for r in hp_obs], float)
        ci = [float(np.nanpercentile(bt, 2.5)), float(np.nanpercentile(bt, 97.5))]
        ci_out = bool(ci[0] > 1.30 or ci[1] < 1.10)
        div = bool(not match and (any(z[m] is not None and abs(z[m]) > 3 and ps[m] < 0.01 for m in ("closure", "wo_res1"))
                                  or (not band and ci_out)))
        v = ("DEFERRED" if not data_gate[c] else "REAL_LEDGER_MATCH" if match else
             "REAL_LEDGER_DIVERGES" if div else "REAL_LEDGER_INCONCLUSIVE")
        nn = [r for r in nul if r["tag"] == f"null_{c}"]
        arm2[c] = {"verdict": v, "obs": x, "z_vs_voynich": z, "p_holm": ps, "cpl_in_band": band,
                   "cpl_boot_ci95": ci, "voynich_ref": refs[c], "ref_n_tokens": ref_n[c],
                   "hp_subsample_values": ([{m: r[m] for m in ("closure", "cpl", "wo_res1", "wo_res2", "n_tokens")} for r in hp_obs] if c == "HP" else None),
                   "own_shuffle_null": {m: summ(x[m], [r[m] for r in nn]) for m in ("closure", "cpl", "wo_res1", "wo_res2")},
                   "full_corpus_tokens": sizes[c], "full_corpus_lines": nlines[c]}
        print(f"  ARM2 {c}: {v} obs={ {k: round(x[k], 4) for k in ('closure', 'cpl', 'wo_res1')} } z={z} cpl CI={ci}", flush=True)
    vs = {arm2[c]["verdict"] for c in corp}
    v2 = vs.pop() if len(vs) == 1 else "REAL_LEDGER_MIXED"

    # ======================================================== Arm 2b DBNL descriptive
    prof = {}
    for lang in ("la", "nl"):
        if len(dbnl[lang]) < 50:
            prof[lang] = {"verdict": "DEFERRED", "n_recipes": len(dbnl[lang])}
            continue
        run = mk_run(dbnl[lang], f"an{lang}")
        cb = R150.eval_r144_r145_r148(run, seed=1611)
        prof[lang] = {"verdict": "RECIPE_FACET_PROFILE", "n_recipes": len(dbnl[lang]), "n_tokens": len(run),
                      "cross_battery": cb}
    prof["voynich_eval_cross"] = v_cb
    out = {"round": "161_proposal_t", "arm1": arm1, "arm2a": {"verdict": v2, "corpora": arm2},
           "arm2b": prof, "rugg": "UNIMPLEMENTABLE_WITHOUT_INVENTION",
           "harness": {"shipped_seed19_identical": shipped_ok, "ts_jar": str(JAR.relative_to(BASE)),
                       "ts_lines_to_create": TS_LINES, "seeds": TS_SEEDS},
           "m4c_reference_D": M4C_D, "m5c_reference_D": M5C_D, "elapsed_sec": round(time.time() - t0, 1)}
    (OUT / "eval_161.json").write_text(json.dumps(out, indent=1, default=str))
    print(f"=== ROUND 161: ARM1 {v1} | ARM2a {v2} | ARM2b {[prof[k].get('verdict') for k in ('la', 'nl')]} "
          f"({time.time()-t0:.0f}s) ===")


if __name__ == "__main__":
    main()
