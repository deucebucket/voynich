"""Generic HF dataset text+metadata fetch (no image columns) by parquet range reads. Usage: htr_11_hf.py slug repo_id"""
import sys, json, gzip, time, pathlib, urllib.request, pyarrow.parquet as pq, pyarrow as pa, fsspec
BASE = pathlib.Path(__file__).resolve().parent.parent
slug, repo = sys.argv[1], sys.argv[2]
OUT = BASE / "data_library/texts/htr" / slug; OUT.mkdir(parents=True, exist_ok=True)
UA = "library-research-fetch/1.0 (polite, research use)"
api = json.load(urllib.request.urlopen(urllib.request.Request(f"https://huggingface.co/api/datasets/{repo}", headers={"User-Agent": UA})))
(OUT / "hf_api.json").write_text(json.dumps({k: api.get(k) for k in ("id", "sha", "lastModified", "cardData", "tags")}, ensure_ascii=False, indent=1))
files = [s["rfilename"] for s in api["siblings"] if s["rfilename"].endswith(".parquet")]
fs = fsspec.filesystem("https", client_kwargs={"headers": {"User-Agent": UA}})
n = 0
with gzip.open(OUT / f"{slug}_lines.jsonl.gz", "wt", encoding="utf-8") as g:
    for fn in files:
        time.sleep(1)
        with fs.open(f"https://huggingface.co/datasets/{repo}/resolve/main/{fn}", "rb", block_size=1 << 16, cache_type="bytes") as f:
            pf = pq.ParquetFile(f)
            cols = [fld.name for fld in pf.schema_arrow if not (pa.types.is_struct(fld.type) or pa.types.is_binary(fld.type))]
            for r in pf.read(columns=cols).to_pylist():
                r["shard"] = fn; r["row"] = n; n += 1
                g.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
        print(fn, n, flush=True)
