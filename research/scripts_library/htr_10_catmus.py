"""CATMuS-Medieval (HF CATMuS/medieval, CC-BY-4.0): fetch text + metadata columns only
(never the image column) by HTTP range reads of the parquet shards; write one gz jsonl.
Resumable via cache dir. Polite: >=1 s between shard requests."""
import sys, json, gzip, time, pathlib, urllib.request
import pyarrow.parquet as pq, fsspec
BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "data_library/texts/htr/catmus_medieval"
CACHE = BASE / "data_library/_cache/htr/catmus"
CACHE.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
UA = "library-research-fetch/1.0 (polite, research use)"
api = json.load(urllib.request.urlopen(urllib.request.Request("https://huggingface.co/api/datasets/CATMuS/medieval", headers={"User-Agent": UA})))
files = [s["rfilename"] for s in api["siblings"] if s["rfilename"].endswith(".parquet")]
print(len(files), "shards")
fs = fsspec.filesystem("https", client_kwargs={"headers": {"User-Agent": UA}})
cols = ["text", "language", "century", "region", "script_type", "shelfmark", "verse", "genre", "project", "line_type", "gen_split"]
for i, fn in enumerate(files):
    c = CACHE / (fn.replace("/", "__") + ".jsonl.gz")
    if c.exists(): continue
    time.sleep(1)
    u = "https://huggingface.co/datasets/CATMuS/medieval/resolve/main/" + fn
    for attempt in range(3):
        try:
            with fs.open(u, "rb", block_size=1 << 16, cache_type="bytes") as f:
                rows = pq.ParquetFile(f).read(columns=cols).to_pylist()
            break
        except Exception as e:
            print("retry", fn, e); time.sleep(5)
    else:
        continue
    with gzip.open(c, "wt", encoding="utf-8") as g:
        for j, r in enumerate(rows):
            r["shard"] = fn; r["row"] = j
            g.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(i, fn, len(rows), flush=True)
# merge
with gzip.open(OUT / "catmus_medieval_lines.jsonl.gz", "wt", encoding="utf-8") as g:
    for fn in files:
        c = CACHE / (fn.replace("/", "__") + ".jsonl.gz")
        if c.exists():
            g.write(gzip.open(c, "rt", encoding="utf-8").read())
print("merged")
