"""Synthetic lines for pretraining (prereg component SYN), generated on the fly and deterministic per index.

Even index: a font-v3 line.  ZL3b text (3-12 consecutive words of a line on a page that is neither a
test nor a validation page) typed in EVA into one of the six font v3 families (the family of the
source page's hand where the hand has its own font, otherwise a random family), rendered with
raqm (the fonts' ligature rules make the benches and @-codes), placed so that the x-height band
matches the real v2 crops (rows ~34-48 of 64, measured on 300 crops), ink 0.5-0.9 on a
textured background, blurred.
Odd index: a real-crop collage.  Words cut from training-pool v2 crops whose ZL word count equals
1 + the number of ink gaps >= 6 px (0.15 line pitch at input scale), recombined into a line of 3-10
words of the same hand with gaps of 6-20 px.
Both then go through crnn108.aug_v2 in the trainer.
"""
import json
import pickle
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ND

import common108 as C

FONT_DIR = C.BASE / "results95" / "font_v3" / "fonts"
FAMILIES = ["VoynichWorkshop", "VoynichWorkshop-Hand1", "VoynichWorkshop-Hand2", "VoynichWorkshop-Hand3",
            "VoynichWorkshop-Hand4", "VoynichWorkshop-Hand5"]
HAND_FONT = {"1": "VoynichWorkshop-Hand1", "2": "VoynichWorkshop-Hand2", "3": "VoynichWorkshop-Hand3",
             "5": "VoynichWorkshop-Hand5"}          # hand 4 is the unified font renamed (font v3 README)
BANK = C.VAR / "wordbank.pkl"
SCALE = 4


def eva_of(label):
    """unit-alphabet label -> EVA text the fonts type ('.' = word space)."""
    return C.readable(label).replace(" ", ".")


def text_pool():
    hdr = C.page_headers()
    zl = C.C46.raw_lines(C.C46.ZL)
    excl = set(C.TEST_PAGES) | set(C.VAL_PAGES)
    out = []
    for lid, (locus, raw) in zl.items():
        page = lid.split(".")[0]
        if page in excl:
            continue
        lab, _, q = C.encode(raw)
        if q or lab.count(" ") < 2:
            continue
        out.append((lab, hdr.get(page, {}).get("H", "?")))
    return out


def build_bank(lines, arrays):
    """lines: train-split records; arrays: {name: array}.  -> (list of (array, label, hand), lines used).
    Gap rule (deviation, see REPORT108): column = ink when any pixel of rows 30-53 exceeds the line's
    median + 0.25; the n_words - 1 widest gaps are the word breaks, accepted when the narrowest of them
    is >= 8 px and >= 1.3 x the widest remaining gap.  (The preregistered rule, gaps >= 6 px counted,
    matched the word count on 0 of 600 lines.)"""
    words = []
    n_ok = 0
    for r in lines:
        a = arrays[r["name"]].astype(np.float32)
        ws = r["zl"].split(" ")
        if len(ws) < 2:
            continue
        bg = float(np.median(a))
        ink = (a[30:54] > bg + 0.25).any(0)
        idx = np.flatnonzero(ink)
        if idx.size < 10:
            continue
        gaps, run = [], 0
        for x in range(idx[0], idx[-1] + 1):
            if not ink[x]:
                run += 1
            else:
                if run >= 2:
                    gaps.append((run, x - run, x))
                run = 0
        gs = sorted(gaps, reverse=True)
        k = len(ws) - 1
        if len(gs) < k:
            continue
        nxt = gs[k][0] if len(gs) > k else 0
        if gs[k - 1][0] < 8 or gs[k - 1][0] < 1.3 * nxt:
            continue
        n_ok += 1
        cut = sorted((g0 + g1) // 2 for _, g0, g1 in gs[:k])
        cuts = [max(0, idx[0] - 3)] + cut + [min(a.shape[1], idx[-1] + 4)]
        for j, w in enumerate(ws):
            seg = a[:, cuts[j]:cuts[j + 1]]
            on = np.flatnonzero((seg[30:54] > bg + 0.25).any(0))
            if on.size == 0 or not w:
                continue
            words.append((seg[:, max(0, on[0] - 2):on[-1] + 3].astype(np.float16), w, r["hand"]))
    return words, n_ok


class SynthGen:
    def __init__(self, alphabet, seed=C.SEED + 500):
        self.alphabet = alphabet
        self.seed = seed
        self.texts = text_pool()
        self.fonts = {}
        bank = pickle.loads(BANK.read_bytes())
        self.words = [(w, C.map_label(l, alphabet), h) for w, l, h in bank["words"]]
        self.by_hand = {}
        for i, (_, _, h) in enumerate(self.words):
            self.by_hand.setdefault(h, []).append(i)

    def font(self, fam, size):
        k = (fam, size)
        if k not in self.fonts:
            self.fonts[k] = ImageFont.truetype(str(FONT_DIR / fam / f"{fam}.otf"), size,
                                               layout_engine=ImageFont.Layout.RAQM)
        return self.fonts[k]

    def __call__(self, i):
        rng = random.Random(self.seed * 1000003 + i)
        return self.font_line(rng) if i % 2 == 0 else self.collage(rng)

    def font_line(self, rng):
        lab, hand = rng.choice(self.texts)
        ws = lab.split(" ")
        n = rng.randint(3, min(12, len(ws)))
        s = rng.randint(0, len(ws) - n)
        lab = C.map_label(" ".join(ws[s:s + n]), self.alphabet)
        fam = HAND_FONT.get(hand) if rng.random() < 0.7 and hand in HAND_FONT else rng.choice(FAMILIES)
        xh = rng.uniform(12.5, 16.0)                       # x-height in input pixels (real: ~14)
        size = int(round(xh / 0.4 * SCALE))
        f = self.font(fam, size)
        txt = eva_of(lab)
        x0, y0, x1, y1 = f.getbbox(txt)
        Wd = x1 - x0 + 2 * SCALE * rng.randint(4, 20)
        img = Image.new("L", (max(Wd, 32), H4 := 64 * SCALE), 0)
        base = rng.uniform(46.5, 50.0) * SCALE             # baseline row (x-band ~34-48)
        ImageDraw.Draw(img).text((SCALE * rng.randint(3, 18) - x0, base), txt, font=f, fill=255, anchor="ls")
        a = np.asarray(img.resize((max(8, img.width // SCALE), 64), Image.LANCZOS), np.float32) / 255.0
        return self._paperize(a, rng), lab

    def collage(self, rng):
        hands = [h for h, v in self.by_hand.items() if len(v) >= 30]
        h = rng.choice(hands)
        n = rng.randint(3, 10)
        parts, labs = [np.zeros((64, rng.randint(4, 16)), np.float32)], []
        for _ in range(n):
            w, l, _ = self.words[rng.choice(self.by_hand[h])]
            if not l:
                continue
            parts += [w.astype(np.float32), np.zeros((64, rng.randint(6, 20)), np.float32)]
            labs.append(l)
        bg = float(np.median(np.concatenate([p.ravel() for p in parts[1::2]]))) if len(parts) > 1 else 0.1
        a = np.concatenate([p if k % 2 else np.full_like(p, bg) for k, p in enumerate(parts)], 1)
        return a, " ".join(labs)

    def _paperize(self, ink, rng):
        h, w = ink.shape
        nr = np.random.default_rng(rng.randrange(1 << 30))
        bg = rng.uniform(0.03, 0.15) + ND.gaussian_filter(nr.standard_normal((h, w)), 6) * 0.15 \
            + nr.standard_normal((h, w)) * 0.02
        ink = ND.gaussian_filter(ink, rng.uniform(0.4, 1.0))
        a = bg + ink * rng.uniform(0.5, 0.9)
        return np.clip(a, 0, 1).astype(np.float32)
