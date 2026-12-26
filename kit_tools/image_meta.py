#!/usr/bin/env python3
"""Lossless removal of image metadata, with a pixel-identity check.

PNG : keeps IHDR, PLTE, tRNS, gAMA, cHRM, sRGB, sBIT, bKGD, pHYs, IDAT, IEND; drops every other chunk
      (tEXt/zTXt/iTXt text, eXIf EXIF including GPS, iCCP profile, tIME, private chunks) and any bytes after IEND.
JPEG: keeps SOI, the JFIF APP0 and Adobe APP14 segments (they affect decoding), tables, frame and scan data up to
      the last EOI; drops every other APPn (EXIF with GPS, make, model and thumbnails, XMP, ICC, IPTC), comments
      and any bytes after EOI. The compressed scan data is copied byte for byte, so decoding is unchanged.

    python3 kit_tools/image_meta.py strip FILE [FILE ...]     # in place, verifying pixels
    python3 kit_tools/image_meta.py check FILE [FILE ...]     # list metadata that would be removed

pixels_equal() decodes both versions with Pillow and compares mode, size, palette, transparency and every pixel.
"""
from __future__ import annotations

import io
import sys

PNG_SIG = b"\x89PNG\r\n\x1a\n"
PNG_KEEP = {b"IHDR", b"PLTE", b"tRNS", b"gAMA", b"cHRM", b"sRGB", b"sBIT", b"bKGD", b"pHYs", b"IDAT", b"IEND"}


def strip_png(data: bytes) -> bytes:
    if not data.startswith(PNG_SIG):
        raise ValueError("not a PNG")
    out = [PNG_SIG]
    pos = 8
    while pos + 8 <= len(data):
        n = int.from_bytes(data[pos:pos + 4], "big")
        typ = data[pos + 4:pos + 8]
        end = pos + 12 + n
        if end > len(data):
            raise ValueError("truncated PNG chunk")
        if typ in PNG_KEEP:
            out.append(data[pos:end])
        pos = end
        if typ == b"IEND":
            break
    return b"".join(out)


def strip_jpeg(data: bytes) -> bytes:
    if data[:3] != b"\xff\xd8\xff":
        raise ValueError("not a JPEG")
    out = [b"\xff\xd8"]
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("bad JPEG marker")
        marker = data[pos + 1]
        if marker == 0xFF:  # fill byte
            pos += 1
            continue
        if marker == 0xDA:  # start of scan: copy through the last EOI
            eoi = data.rfind(b"\xff\xd9")
            if eoi < pos:
                raise ValueError("JPEG without EOI")
            out.append(data[pos:eoi + 2])
            return b"".join(out)
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        n = int.from_bytes(data[pos + 2:pos + 4], "big")
        seg = data[pos:pos + 2 + n]
        body = data[pos + 4:pos + 2 + n]
        keep = True
        if 0xE0 <= marker <= 0xEF:
            keep = (marker == 0xE0 and body[:5] in (b"JFIF\x00",)) or (marker == 0xEE and body[:5] == b"Adobe")
        elif marker == 0xFE:
            keep = False
        if keep:
            out.append(seg)
        pos += 2 + n
    raise ValueError("JPEG without scan data")


def strip(data: bytes) -> bytes:
    if data.startswith(PNG_SIG):
        return strip_png(data)
    if data[:3] == b"\xff\xd8\xff":
        return strip_jpeg(data)
    return data


def _decoded(data: bytes):
    from PIL import Image
    im = Image.open(io.BytesIO(data))
    im.load()
    return (im.mode, im.size, im.tobytes(), im.getpalette(), im.info.get("transparency"),
            getattr(im, "n_frames", 1))


def pixels_equal(a: bytes, b: bytes) -> bool:
    return _decoded(a) == _decoded(b)


def main(argv):
    if len(argv) < 2 or argv[0] not in ("strip", "check"):
        print(__doc__)
        return 2
    bad = 0
    for f in argv[1:]:
        data = open(f, "rb").read()
        new = strip(data)
        if new == data:
            continue
        if argv[0] == "check":
            print(f"{f}: {len(data) - len(new)} bytes of metadata")
            continue
        if not pixels_equal(data, new):
            print(f"{f}: pixel check FAILED, left unchanged")
            bad += 1
            continue
        open(f, "wb").write(new)
        print(f"{f}: stripped {len(data) - len(new)} bytes")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
