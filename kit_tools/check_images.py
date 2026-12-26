#!/usr/bin/env python3
"""Image metadata check, independent of the kit scanner.

Opens every PNG/JPEG in the repository with Pillow (and piexif when installed) and fails on any EXIF block,
GPS tag, camera make or model, XMP, ICC profile, IPTC, PNG text chunk or comment. With --source it also
decodes every metadata-stripped image and its source and compares the pixels.

    python3 kit_tools/check_images.py [--source <private checkout>]
"""
from __future__ import annotations

import argparse
import io
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / "kit_tools"))
import image_meta as IM  # noqa: E402

BAD_INFO = ("exif", "icc_profile", "xmp", "XML:com.adobe.xmp", "photoshop", "comment", "iptc", "dpi_unused")


def problems(data: bytes):
    from PIL import Image
    out = []
    im = Image.open(io.BytesIO(data))
    info = dict(im.info)
    for k in list(info):
        if k in ("dpi", "gamma", "transparency", "srgb", "chromaticity", "jfif", "jfif_version", "jfif_unit",
                 "jfif_density", "adobe", "adobe_transform", "progressive", "progression", "aspect", "interlace",
                 "duration", "loop", "background", "bbox", "optimize"):
            continue
        out.append(f"info:{k}")
    try:
        ex = im.getexif()
        if len(ex):
            out.append(f"exif:{len(ex)} tags")
            if 0x8825 in ex:
                out.append("exif:GPS")
            if 0x010F in ex or 0x0110 in ex:
                out.append("exif:make/model")
    except Exception:
        pass
    try:
        import piexif
        if data[:2] == b"\xff\xd8":
            d = piexif.load(data)
            if d.get("GPS"):
                out.append("piexif:GPS")
            if d.get("0th", {}).get(piexif.ImageIFD.Make) or d.get("0th", {}).get(piexif.ImageIFD.Model):
                out.append("piexif:make/model")
    except ImportError:
        pass
    except Exception:
        pass
    if IM.strip(data) != data:
        out.append("removable metadata bytes present")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", type=Path)
    a = ap.parse_args()
    files = subprocess.run(["git", "-C", str(KIT), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                           capture_output=True, check=True).stdout.decode().split("\0")
    files = [f for f in files if f.lower().endswith((".png", ".jpg", ".jpeg")) and (KIT / f).is_file()]
    bad = 0
    for f in files:
        pr = problems((KIT / f).read_bytes())
        if pr:
            bad += 1
            print(f"{f}: {', '.join(pr)}")
    pix = pbad = 0
    if a.source:
        lines = (KIT / "kit_tools" / "alignment.tsv").read_text().splitlines()
        cols = lines[0].split("\t")
        for l in lines[1:]:
            r = dict(zip(cols, l.split("\t")))
            if r["status"] == "ADAPTED" and r["note"].startswith("image metadata removed"):
                src = subprocess.run(["git", "-C", str(a.source), "show", f"{r['source_commit']}:{r['source_path']}"],
                                     capture_output=True).stdout
                pix += 1
                if not IM.pixels_equal(src, (KIT / r["kit_path"]).read_bytes()):
                    pbad += 1
                    print("PIXELS DIFFER:", r["kit_path"])
    try:
        import piexif  # noqa: F401
        tool = "Pillow + piexif"
    except ImportError:
        tool = "Pillow (piexif not installed)"
    print(f"check_images ({tool}): {len(files)} images, {bad} with metadata"
          + (f"; {pix} stripped images re-decoded against the source, {pbad} pixel differences" if a.source else ""))
    print("RESULT:", "FAIL" if bad or pbad else "PASS")
    return 1 if bad or pbad else 0


if __name__ == "__main__":
    sys.exit(main())
