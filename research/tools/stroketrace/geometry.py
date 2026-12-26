"""Text-line geometry for a page, from (in order of preference):

1. a line manifest + per-page deskew parameters (lines matched to a transcription's line ids;
   frame x' = x cos t + y sin t, y' = -x sin t + y cos t + ty). The manifest is the format of
   tools/glyphs (pages[].lines[] with id, cy, pitch, x0, x1); the deskew parameters come from an
   .npz with scalars theta, ty and the deskewed array d (its shape is checked against the image);
2. verified normalized line boxes {page: {size: [w, h], lines: {n: {x, y, w, h}}}} (unrotated);
3. automatic detection (tools/glyphs/lines.detect on a darkness map): ids 'auto:k', not matched to
   any transcription.
Glyph boxes (same frame as 1) can be attached from a tools/glyphs transcription_auto.json.
Paths are passed in; nothing here is specific to one manuscript.
"""
import ast
import json
import math
import struct
import sys
import zipfile
from pathlib import Path

import numpy as np
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _npz_scalars(path):
    out = {}
    with zipfile.ZipFile(path) as z:
        for name in ("theta", "ty", "d"):
            with z.open(name + ".npy") as f:
                assert f.read(6) == b"\x93NUMPY"
                major = f.read(1)[0]
                f.read(1)
                n = struct.unpack("<H", f.read(2))[0] if major == 1 else struct.unpack("<I", f.read(4))[0]
                h = ast.literal_eval(f.read(n).decode("latin1"))
                if name == "d":
                    out["shape"] = tuple(h["shape"])
                else:
                    out[name] = struct.unpack("<d", f.read(8))[0]
    return out


def warped_shape(w, h, theta):
    s = math.sin(theta)
    return (h + int(abs(w * s)) + 6, w + int(abs(h * s)) + 4)


class Geometry:
    def __init__(self, manifest=None, deskew_dir=None, boxes=None, transcription=None):
        self.man = {}
        if manifest and Path(manifest).exists():
            for p in json.load(open(manifest)).get("pages", []):
                self.man[p["id"]] = p
        self.deskew_dir = Path(deskew_dir) if deskew_dir else None
        self.boxes = {}
        if boxes and Path(boxes).exists():
            self.boxes = json.load(open(boxes)).get("pages", {})
        self.glyphs = {}
        if transcription and Path(transcription).exists():
            for p in json.load(open(transcription)).get("pages", []):
                gl = []
                for ln in p["lines"]:
                    for wi, w in enumerate(ln.get("words", [])):
                        for gi, g in enumerate(w.get("glyphs", [])):
                            gl.append(dict(id=f"{ln['line'].split(':')[-1]}.w{wi + 1}.g{gi + 1}",
                                           line=ln["line"].split(":")[-1], box=tuple(g["box"]), cls=g.get("cls")))
                self.glyphs[p["page"]] = gl

    def lines_for(self, page, w, h, dark_fn=None):
        """-> dict(source, theta, ty, lines, glyphs, note)."""
        if page in self.man and self.deskew_dir is not None:
            npz = self.deskew_dir / f"{page}.npz"
            if npz.exists():
                g = _npz_scalars(npz)
                if warped_shape(w, h, g["theta"]) == g["shape"]:
                    lines = [dict(id=str(l["id"]).split(":")[-1], cy=float(l["cy"]), pitch=float(l["pitch"]),
                                  x0=float(l["x0"]), x1=float(l["x1"])) for l in self.man[page]["lines"]]
                    return dict(source="manifest", theta=g["theta"], ty=g["ty"], lines=lines,
                                glyphs=self.glyphs.get(page, []), note="lines matched to transcription line ids")
        if page in self.boxes and self.boxes[page].get("verified") and tuple(self.boxes[page]["size"]) == (w, h):
            lines = []
            for n, b in self.boxes[page]["lines"].items():
                lines.append(dict(id=str(n), cy=(b["y"] + b["h"] / 2) * h, pitch=b["h"] * h,
                                  x0=b["x"] * w, x1=(b["x"] + b["w"]) * w))
            return dict(source="boxes", theta=0.0, ty=0.0, lines=lines, glyphs=[], note="verified line boxes, unrotated")
        if dark_fn is not None:
            from glyphs import lines as GL
            dark = dark_fn()
            try:
                d = GL.detect(dark)
            except Exception as e:      # noqa: BLE001 - detector failure means no lines, reported
                d = None
                err = str(e)
            if d and d["lines"]:
                s = 2.0                    # dark_fn returns a half-resolution map
                th = d["theta"]
                lines = [dict(id=f"auto:{i + 1}", cy=l["cy"] * s, pitch=l["pitch"] * s, x0=l["x0"] * s, x1=l["x1"] * s)
                         for i, l in enumerate(d["lines"])]
                return dict(source="auto", theta=th, ty=0.0, lines=lines, glyphs=[],
                            note="automatic line detection (tools/glyphs/lines.detect), not matched to a transcription")
            return dict(source="none", theta=0.0, ty=0.0, lines=[], glyphs=[], note="no lines detected")
        return dict(source="none", theta=0.0, ty=0.0, lines=[], glyphs=[], note="no geometry")


def half_dark(gray):
    from glyphs import imageprep
    sm = cv2.resize(gray, (gray.shape[1] // 2, gray.shape[0] // 2), interpolation=cv2.INTER_AREA)
    return imageprep.darkness(sm)
