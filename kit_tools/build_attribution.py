#!/usr/bin/env python3
"""Write BEINECKE_ATTRIBUTION.md next to the bundled crops of Beinecke MS 408.

One note per top-level research directory that holds images or fonts derived from the Yale University
Library's digital images of the Voynich manuscript. Directories whose images come only from other sources
(font renders, printed books, other libraries; see DATA_LICENSES.md) get no note. The notes are KIT-ONLY
files inside research/ and are listed as such in kit_tools/alignment.tsv.

    python3 kit_tools/build_attribution.py
"""
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
RESEARCH = KIT / "research"
NOTE_NAME = "BEINECKE_ATTRIBUTION.md"
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".gif", ".svg", ".ttf", ".otf", ".woff2", ".npz"}
# directories whose images are from other sources only (DATA_LICENSES.md)
OTHER_SOURCES = {"data27", "data31", "data32", "data45", "data61", "data101", "data156", "data15", "data20", "data38"}
NOTE = """# Image attribution: Beinecke MS 408

Images, crops, overlays, contact sheets, glyph sheets, traces and fonts in this directory that show the
Voynich manuscript are derived from the digital images of **Beinecke Rare Book and Manuscript Library,
Yale University, MS 408**, made available by Yale University Library under its open-access policy for
images of public-domain works: <https://guides.library.yale.edu/openaccess>.

Credit line: "Beinecke Rare Book and Manuscript Library, Yale University, MS 408."

Yale states that it claims no rights in public-domain works but cannot confirm the status of individual
images. The project's own additions (overlays, labels, traces, layout) are CC BY 4.0 (see `LICENSING.md`).
Images in this directory that come from other sources (named in the directory's README or in
`DATA_LICENSES.md`) keep their own terms.

This note is part of the reproduction kit, not of the original research output.
"""


def main():
    written = []
    for d in sorted(p for p in RESEARCH.iterdir() if p.is_dir()):
        if not (d.name.startswith(("results", "data")) or d.name == "pages") or d.name in OTHER_SOURCES:
            continue
        if any(f.suffix.lower() in IMAGE_EXT for f in d.rglob("*") if f.is_file()):
            (d / NOTE_NAME).write_text(NOTE)
            written.append(d.name)
    print(f"{NOTE_NAME}: {len(written)} directories")


if __name__ == "__main__":
    main()
