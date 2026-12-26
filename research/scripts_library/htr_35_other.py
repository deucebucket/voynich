"""Non-Zenodo/GitHub HTR datasets: AMSMB (BSC Dataverse, CC BY-SA 4.0; PAGE xml only, jpg skipped) and
DISTINGUO (Nakala, CC BY 4.0; zip entries read by HTTP range, xml only)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import htr_30_zenodo as z
BASE = z.BASE; OUT = z.OUT
# ---- AMSMB ----
dest = OUT / "amsmb_dataverse"; dest.mkdir(exist_ok=True, parents=True)
if not (dest / ".done").exists():
    meta = json.loads(z.req("https://dataverse.bsc.es/api/datasets/:persistentId/?persistentId=perma:BSC/0VB0MC")[0])["data"]["latestVersion"]
    (dest / "dataverse_record.json").write_text(json.dumps({"license": meta.get("license"), "files": [(f["dataFile"]["id"], f["dataFile"]["filename"], f["dataFile"]["filesize"]) for f in meta["files"]]}, indent=1))
    n = 0
    for f in meta["files"]:
        fn = f["dataFile"]["filename"]
        if fn.lower().endswith((".xml", ".txt", ".md", ".csv")):
            (dest / fn).write_bytes(z.req(f"https://dataverse.bsc.es/api/access/datafile/{f['dataFile']['id']}")[0]); n += 1
    (dest / ".done").write_text(f"{n} files\n"); print("amsmb", n)
# ---- DISTINGUO ----
dest = OUT / "distinguo_nakala"
rec = json.load(open(dest / "nakala_record.json"))
if not (dest / ".done").exists():
    n = 0
    for f in rec["files"]:
        url = f"https://api.nakala.fr/data/10.34847/nkl.48ad8b8d/{f['sha1']}"
        try:
            n += z.extract(url, int(f["size"]), dest / z.re.sub(r"\W+", "_", f["name"][:-4])[:50], 150)
        except Exception as e:
            print("fail", f["name"], e)
    (dest / ".done").write_text(f"{n} files\n"); print("distinguo", n)
