#!/usr/bin/env python3
"""Round 93 step 1a: overview sheets (whole page image, full-resolution coordinate grid) and the
locate task list per image -> results93/work/locate/<image>.png, results93/work/locate_tasks.json."""
import collections
from PIL import Image
import common93 as C
from zoom import grid_png

Image.MAX_IMAGE_PIXELS = None


def main():
    rows = C.load("paragraphs.json")["rows"]
    out = C.WORK / "locate"
    out.mkdir(parents=True, exist_ok=True)
    by_img = collections.OrderedDict()
    for r in rows:
        key = "+".join(r["images"])
        by_img.setdefault(key, []).append(r)
    tasks = []
    for key, rs in by_img.items():
        sheets = []
        for name in key.split("+"):
            img = Image.open(C.IMG / name)
            w, h = img.size
            png = out / (name[:-4] + ".png")
            if not png.exists():
                grid_png(img, (0, 0, w, h), png, maxdim=1600)
            sheets.append(dict(image=name, size=[w, h], sheet=str(png.relative_to(C.BASE))))
        tasks.append(dict(images=sheets, paragraphs=[dict(
            par=r["par"], page=r["page"], first_line=r["first_line"], par_on_page=r["par_on_page"],
            n_par_page=r["n_par_page"], n_lines=r["n_lines"], first_line_text=r["first_line_text"],
            zl=r["zl"]) for r in rs]))
    C.dump(C.WORK / "locate_tasks.json", tasks)
    print(len(tasks), "tasks", sum(len(t["paragraphs"]) for t in tasks), "paragraphs")


if __name__ == "__main__":
    main()
