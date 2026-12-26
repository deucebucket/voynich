"""Zenodo HTR datasets: list files via the official REST API; for zips, read the central directory by
HTTP range requests and fetch ONLY transcription entries (xml/txt/csv/json/md, never images) with
coalesced range reads (>=1 s between requests). Small non-zip files are fetched directly (<50 MB).
Usage: htr_30_zenodo.py slug=recordid[:maxMB] ..."""
import sys, io, json, struct, time, zlib, zipfile, pathlib, urllib.request, urllib.parse, re
BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "data_library/texts/htr"
UA = "library-research-fetch/1.0 (polite, research use)"
_last = [0.0]
def req(url, rng=None, tries=4):
    for i in range(tries):
        d = 1.0 - (time.time() - _last[0])
        if d > 0: time.sleep(d)
        _last[0] = time.time()
        h = {"User-Agent": UA}
        if rng: h["Range"] = "bytes=%d-%d" % rng
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120) as r:
                return r.read(), r.headers
        except urllib.error.HTTPError as e:
            if e.code in (429, 503): time.sleep(20 * (i + 1)); continue
            raise
        except Exception:
            time.sleep(5 * (i + 1))
    raise RuntimeError("fail " + url)
TXT = re.compile(r"\.(xml|txt|csv|tsv|jsonl?|md|cff|yml|yaml|alto|page)$", re.I)
def fileurl(rec, key):
    return f"https://zenodo.org/api/records/{rec}/files/{urllib.parse.quote(key)}/content"
def remote_zip_names(url, size):
    # read tail for EOCD + central directory
    tail_n = min(size, 1 << 20)
    tail, _ = req(url, (size - tail_n, size - 1))
    i = tail.rfind(b"PK\x05\x06")
    cd_size, cd_off = struct.unpack("<II", tail[i+12:i+20])
    if cd_off == 0xFFFFFFFF:
        j = tail.rfind(b"PK\x06\x07"); (z64off,) = struct.unpack("<Q", tail[j+8:j+16])
        z, _ = req(url, (z64off, z64off + 55))
        cd_size, cd_off = struct.unpack("<QQ", z[40:56])
    if cd_off >= size - tail_n:
        cd = tail[cd_off - (size - tail_n): cd_off - (size - tail_n) + cd_size]
    else:
        cd, _ = req(url, (cd_off, cd_off + cd_size - 1))
    # parse central directory with zipfile on a synthetic buffer
    return cd, cd_off
def parse_cd(cd):
    ents = []; p = 0
    while p < len(cd) and cd[p:p+4] == b"PK\x01\x02":
        (_, _, _, flag, method, _, _, crc, csz, usz, fn, ex, cm, _, _, _, off) = struct.unpack("<IHHHHHHIIIHHHHHII", cd[p:p+46])
        name = cd[p+46:p+46+fn]
        name = name.decode("utf-8" if flag & 0x800 else "cp437", "replace")
        extra = cd[p+46+fn:p+46+fn+ex]
        q = 0
        while q + 4 <= len(extra):
            tid, ln = struct.unpack("<HH", extra[q:q+4])
            if tid == 1:
                v = extra[q+4:q+4+ln]; k = 0
                if usz == 0xFFFFFFFF: (usz,) = struct.unpack("<Q", v[k:k+8]); k += 8
                if csz == 0xFFFFFFFF: (csz,) = struct.unpack("<Q", v[k:k+8]); k += 8
                if off == 0xFFFFFFFF: (off,) = struct.unpack("<Q", v[k:k+8])
            q += 4 + ln
        ents.append(dict(name=name, method=method, csz=csz, usz=usz, off=off))
        p += 46 + fn + ex + cm
    return ents
def extract(url, size, dest, maxmb):
    cd, _ = remote_zip_names(url, size)
    ents = [e for e in parse_cd(cd) if TXT.search(e["name"]) and not e["name"].endswith("/") and e["usz"] < 50e6]
    tot = sum(e["usz"] for e in ents)
    print("   zip entries wanted", len(ents), round(tot / 1e6, 1), "MB uncompressed")
    if tot > maxmb * 1e6:
        print("   over budget; keeping first", maxmb, "MB"); acc = 0; keep = []
        for e in sorted(ents, key=lambda e: e["off"]):
            if acc + e["usz"] > maxmb * 1e6: break
            keep.append(e); acc += e["usz"]
        ents = keep
    ents.sort(key=lambda e: e["off"])
    groups = []; cur = []
    for e in ents:
        if cur and e["off"] - (cur[-1]["off"] + cur[-1]["csz"]) < 1_500_000 and (e["off"] + e["csz"] - cur[0]["off"]) < 60e6:
            cur.append(e)
        else:
            if cur: groups.append(cur)
            cur = [e]
    if cur: groups.append(cur)
    n = 0
    for g in groups:
        a = g[0]["off"]; b = min(size - 1, g[-1]["off"] + g[-1]["csz"] + 70000)
        buf, _ = req(url, (a, b))
        for e in g:
            o = e["off"] - a
            if buf[o:o+4] != b"PK\x03\x04": continue
            fn, ex = struct.unpack("<HH", buf[o+26:o+30])
            data = buf[o+30+fn+ex: o+30+fn+ex+e["csz"]]
            data = zlib.decompress(data, -15) if e["method"] == 8 else data
            t = dest / re.sub(r"[^\w./ -]", "_", e["name"]).lstrip("/")
            t.parent.mkdir(parents=True, exist_ok=True); t.write_bytes(data); n += 1
    return n
if __name__ == "__main__":
    for a in sys.argv[1:]:
        slug, spec = a.split("=", 1)
        rec, _, mb = spec.partition(":"); mb = float(mb or 400)
        dest = OUT / slug
        if (dest / ".done").exists(): print(slug, "done"); continue
        dest.mkdir(parents=True, exist_ok=True)
        meta = json.loads(req(f"https://zenodo.org/api/records/{rec}")[0])
        (dest / "zenodo_record.json").write_text(json.dumps({k: meta[k] for k in ("id", "doi", "created", "metadata") if k in meta} | {"files": [{"key": f["key"], "size": f["size"]} for f in meta["files"]]}, ensure_ascii=False, indent=1))
        cnt = 0
        for f in meta["files"]:
            url = fileurl(meta["id"], f["key"])
            k = f["key"]
            if k.lower().endswith(".zip"):
                low = k.lower()
                if re.search(r"image|digitized|reichenauer_inkunabeln_lat", low) and f["size"] > 100e6 and "page" not in low:
                    print("  skip images zip", k); continue
                try: cnt += extract(url, f["size"], dest / pathlib.Path(k).stem[:40], mb)
                except Exception as e: print("  zip fail", k, e)
            elif TXT.search(k) and f["size"] < 50e6:
                (dest / k).write_bytes(req(url)[0]); cnt += 1
        (dest / ".done").write_text(f"zenodo {rec}\n{cnt} files\n")
        print(slug, cnt, "files", flush=True)
