#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 146 (#123b) shared utilities: load f116v, data45 sets, data32 abbrev/masons, data31 Hudd,
coherent world scripts, and Voynich glyph sets; evaluate size-matched coherent D_reg distances."""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import importlib.util
import json
import pickle
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = main_root()
WT = code_root()
OUT = WT / "results146"
OUT.mkdir(parents=True, exist_ok=True)
CACHE_146 = ROOT / "var/r146/reps_cache.pkl"

sys.path.insert(0, str(WT / "scripts130"))
import common130 as C130  # noqa: E402

sys.path.insert(0, str(WT / "scripts136"))
import common136 as C136  # noqa: E402

sys.path.insert(0, str(WT / "scripts45"))
import lib45 as L45  # noqa: E402

# Visually audited exclusions on f116v_extracted_glyphs_sheet.jpg
F116V_NOISE_IDX = {2, 8, 10, 12, 18, 19, 43, 59, 65, 76, 82, 83, 94, 96, 97, 100, 107, 109, 116, 122, 124, 126}
F116V_CROSS_IDX = {45, 48, 49, 55, 67, 69, 80, 85, 93}

EUROPEAN_TARGETS = [
    "f116v_letters_only",
    "f116v_all_clean",
    "cappelli_abbrev_signs",
    "abbrev_all",
    "gothic_textura_fonts",
    "gothic_fraktur_fonts",
    "neumes_square_greciliae",
    "neumes_adiastematic",
    "masons_pre1450",
    "merchants_pre1450",
]

# Scripts excluded from the unrelated world-script null pool when scoring European sets
EURO_EXCLUDE_FROM_NULL = set(EUROPEAN_TARGETS) | {"latin_lower", "latin_upper"}


def load_alpha_or_gray_mask(path: Path) -> np.ndarray:
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if im is None:
        raise FileNotFoundError(path)
    if im.ndim == 3 and im.shape[2] == 4:
        return (im[:, :, 3] > 128)
    gray = im if im.ndim == 2 else cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    # Detect white-on-black vs black-on-white (f116v crops are 255=ink on 0=bg!)
    if path.parent.name == "f116v_crops":
        return (gray > 128)
    return (gray < 180)


def load_svg_mask(path: Path, size: int = 128) -> np.ndarray:
    g = L45.raster_svg(path.read_text(encoding="utf-8"), size=size)
    return (g < 180)


def build_all_reference_sets(max_per_set: int = 160, seed: int = 146) -> dict[str, list[tuple[str, dict]]]:
    """Return dict: set_name -> list of (glyph_id, C130 rep dict). Cached in var/r146/reps_cache.pkl."""
    if CACHE_146.exists():
        with open(CACHE_146, "rb") as fh:
            return pickle.load(fh)
    rng = np.random.default_rng(seed)
    sets: dict[str, list[tuple[str, dict]]] = {}

    def pack(items: list[tuple[str, np.ndarray]]) -> list[tuple[str, dict]]:
        if len(items) > max_per_set:
            idxs = sorted(rng.choice(len(items), size=max_per_set, replace=False))
            items = [items[i] for i in idxs]
        out = []
        for gid, m in items:
            m_b = (np.asarray(m) > 0)
            if m_b.sum() < 8:
                continue
            out.append((gid, C130.make_rep(m_b)))
        return out

    # 1. f116v same-codex 15th-c. cursiva/bastarda
    meta_f = json.load(open(OUT / "f116v_glyphs_meta.json"))
    f_all, f_let = [], []
    for idx, row in enumerate(meta_f):
        if idx in F116V_NOISE_IDX:
            continue
        m = load_alpha_or_gray_mask(OUT / "f116v_crops" / row["file"])
        f_all.append((row["id"], m))
        if idx not in F116V_CROSS_IDX:
            f_let.append((row["id"], m))
    sets["f116v_all_clean"] = pack(f_all)
    sets["f116v_letters_only"] = pack(f_let)

    # 2. data45 SVG sets (Cappelli, Gothic textura/Fraktur, Square & Adiastematic neumes)
    capp_raw = []
    for name in [
        "cappelli_abbrev_signs",
        "gothic_textura_fonts",
        "gothic_fraktur_fonts",
        "neumes_square_greciliae",
        "neumes_adiastematic",
    ]:
        svgs = sorted((ROOT / "data45" / name / "svg").glob("*.svg"))
        raw = [(p.stem, load_svg_mask(p)) for p in svgs]
        if name == "cappelli_abbrev_signs":
            capp_raw = raw
        sets[name] = pack(raw)

    # 3. Unicode scribal abbreviations + combined abbrev_all
    u_abbrev = []
    for p in sorted((ROOT / "data32/scribal_abbreviation/png").glob("*.png")):
        u_abbrev.append((f"uni_{p.stem}", load_alpha_or_gray_mask(p)))
    sets["abbrev_all"] = pack(capp_raw + u_abbrev)

    # 4. Pre-1450 Rziha masons' marks & pre-1450 Hudd merchants' marks (RGBA alpha masks!)
    m_idx = json.load(open(ROOT / "data32/masons_marks/index.json"))
    m_items = m_idx["marks"] if isinstance(m_idx, dict) and "marks" in m_idx else m_idx.get("items", m_idx)
    mas_raw = []
    for it in m_items:
        p4 = it.get("pre1450")
        if p4 is True or str(p4).lower() == "yes":
            rel = it.get("png") or (it.get("files", {}) or {}).get("png")
            if rel:
                p = ROOT / "data32/masons_marks" / rel if not (ROOT / "data32" / rel).exists() else ROOT / "data32" / rel
                if p.exists():
                    mas_raw.append((str(it.get("id", p.stem)), load_alpha_or_gray_mask(p)))
    if mas_raw:
        sets["masons_pre1450"] = pack(mas_raw)

    h_idx = json.load(open(ROOT / "data31/merchant_marks/index.json"))
    hud_raw = []
    for it in h_idx["marks"]:
        if it.get("pre1450") is True:
            p = ROOT / "data31/merchant_marks" / it["files"]["png"]
            if p.exists():
                hud_raw.append((f"hudd_{it['hudd_no']}", load_alpha_or_gray_mask(p)))
    if hud_raw:
        sets["merchants_pre1450"] = pack(hud_raw)

    # 5. Coherent world scripts via Round 136 loader (keep scripts with >= 20 glyphs)
    alphs = C136.load_ordered_alphabets()
    for sc_name, pairs in sorted(alphs.items()):
        if len(pairs) < 20:
            continue
        raw = [(f"{sc_name}_{i}_{ch}", m) for i, (ch, m) in enumerate(pairs)]
        sets[sc_name] = pack(raw)

    CACHE_146.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE_146, "wb") as fh:
        pickle.dump(sets, fh)
    return sets


def pairwise_dreg_matrix(q_reps: list[tuple[str, dict]], t_reps: list[tuple[str, dict]]) -> np.ndarray:
    M = np.zeros((len(q_reps), len(t_reps)), dtype=np.float32)
    for i, (_, rq) in enumerate(q_reps):
        for j, (_, rt) in enumerate(t_reps):
            M[i, j] = C130.d_reg_pair(rq, rt)
    return M


def size_matched_m_k(M: np.ndarray, k: int = 20, n_draws: int = 50, seed: int = 146) -> tuple[float, float]:
    """Mean nearest-neighbor D_reg across n_draws random subsets of size k from target columns."""
    rng = np.random.default_rng(seed)
    nt = M.shape[1]
    kk = min(k, nt)
    if kk == nt:
        return float(np.mean(np.min(M, axis=1))), 0.0
    vals = np.empty(n_draws, dtype=float)
    for d in range(n_draws):
        sub = rng.choice(nt, size=kk, replace=False)
        vals[d] = float(np.mean(np.min(M[:, sub], axis=1)))
    return float(vals.mean()), float(vals.std())


def warp_mask(mask: np.ndarray, angle_deg: float, dilate_erode: int = 0) -> np.ndarray:
    m = (mask.astype(np.uint8) > 0).astype(np.uint8)
    h, w = m.shape
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle_deg, 1.0)
    rot = (cv2.warpAffine(m, M, (w, h)) > 0).astype(np.uint8)
    ker = np.ones((2, 2), np.uint8)
    if dilate_erode > 0:
        rot = cv2.dilate(rot, ker, iterations=1)
    elif dilate_erode < 0:
        er = cv2.erode(rot, ker, iterations=1)
        if er.sum() >= 10:
            rot = er
    return rot > 0
