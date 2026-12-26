"""Per-page outputs: stroke JSON, SVG (centreline Beziers + width), workshop overlay JSON."""
import json

import numpy as np

from .trace import catmull_bezier

STYLES = {"text": "#d0302f", "cross": "#ff00ff", "other": "#2f7fd0"}


def confidence(st):
    """Per-stroke confidence 0..1: mean fused ink probability along the centreline, x 0.8 if the stroke
    contains a bridged gap, x a length factor (strokes under 10 px are often noise or fragments)."""
    if "conf" in st and "mean_p" not in st:      # re-grouped stroke read back from a page file
        return float(st["conf"])
    c = float(st["mean_p"])
    if st.get("bridged"):
        c *= 0.8
    c *= min(1.0, st["length"] / 10.0)
    return round(max(0.0, min(1.0, c)), 3)


def overlay_class(st):
    if st.get("cls") != "text":
        return "other"
    return "cross" if st.get("cross") else "text"


def stroke_records(strokes):
    out = []
    for i, st in enumerate(strokes):
        rec = dict(id=st.get("id", f"s{i + 1}"),
                   pts=[[round(float(x), 1), round(float(y), 1)] for x, y in st["pts"]],
                   w=[round(float(v), 1) for v in st["w"]],
                   length=st["length"], mean_w=st["mean_w"], conf=confidence(st),
                   cls=st.get("cls"), line=st.get("line"), glyph=st.get("glyph"),
                   cross=st.get("cross", False), lines_touched=st.get("lines_touched", []),
                   origin=st.get("origin"), origin_conf=st.get("origin_conf"), origin_why=st.get("origin_why"),
                   direction=st["direction"], bridged=st["bridged"], free_ends=st["free_ends"], closed=st["closed"],
                   comp=st.get("comp"))
        out.append(rec)
    return out


def svg(strokes, width, height, title=""):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
             f"<title>{title}</title>",
             '<g fill="none" stroke-linecap="round" stroke-linejoin="round">']
    for st in strokes:
        cl = overlay_class(st)
        d = catmull_bezier(np.asarray(st["pts"], float))
        parts.append(f'<path id="{st["id"]}" class="{cl}" d="{d}" stroke="{STYLES[cl]}" stroke-width="{st["mean_w"]:.1f}" '
                     f'data-line="{st.get("line") or ""}" data-glyph="{st.get("glyph") or ""}" data-conf="{confidence(st)}"/>')
    parts.append("</g></svg>")
    return "\n".join(parts)


def overlay(page, strokes, width, height, legend, manuscript="voynich", layer="inktrace"):
    items = []
    for st in strokes:
        pts = []
        for (x, y), w in zip(st["pts"], st["w"]):
            pts += [int(round(float(x))), int(round(float(y))), max(1, int(round(float(w))))]
        if len(pts) < 6:
            continue
        info = {"conf": confidence(st), "len": round(float(st["length"]))}
        for k in ("line", "glyph", "origin"):
            if st.get(k):
                info[k] = str(st[k])
        if st.get("cross"):
            info["crosses"] = ",".join(st.get("lines_touched", []))
            if st.get("origin_conf") is not None:
                info["origin_conf"] = st["origin_conf"]
        if st["direction"] != "not determinable":
            info["pen"] = st["direction"]
        items.append({"id": st["id"], "class": overlay_class(st), "pts": pts, "info": info})
    body = {"label": "Ink trace", "width": int(width), "height": int(height), "legend": legend[:2000],
            "styles": STYLES, "items": items}
    return {"manuscript": manuscript, "page": page, "layer": layer, "body": body}


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, separators=(",", ":")))
    tmp.replace(path)
