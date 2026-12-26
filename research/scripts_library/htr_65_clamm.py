"""Merge CLaMM 2016/2017 label CSVs (fetched from Zenodo 5526880/5527690; CC-BY-4.0) into finding_aids/clamm_labels.csv,
deriving Gallica ark + folio from 'btv1b..._fNNN' file names (BnF images) where present. No images fetched."""
import csv, re, pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
R = BASE / "data_library/texts/htr"
out = []
def add(path, ds, kind):
    for row in csv.reader(open(path, encoding="utf-8", errors="replace"), delimiter=";"):
        if not row or row[0].upper() in ("FILENAME", "FILE_NAME", "ICDAR_CLAMM"): continue
        if row[0] in ("Task_2_4",): row = row[1:]
        fn = row[0]; m = re.match(r"(btv1b\w+?)_f(\d+)", fn)
        out.append(dict(dataset=ds, file=fn, script_label="|".join(x for x in row[1:2] if x), second_label="|".join(row[2:3]), table=kind,
                        gallica_ark=("ark:/12148/" + m.group(1)) if m else "", folio=m.group(2) if m else "",
                        iiif_manifest=("https://gallica.bnf.fr/iiif/ark:/12148/%s/manifest.json" % m.group(1)) if m else ""))
for f in R.glob("clamm2016/**/_CLaMM*.csv"): add(f, "clamm2016", f.name)
for f in R.glob("clamm2017/**/_ICDAR2017*.csv"): add(f, "clamm2017", f.name)
with open(BASE / "data_library/finding_aids/clamm_labels.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.DictWriter(g, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(len(out), sum(1 for o in out if o["gallica_ark"]))
