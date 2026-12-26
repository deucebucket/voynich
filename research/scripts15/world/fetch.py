"""Polite downloader: generic User-Agent, no personal data, skips files already there,
records status per file in data15/raw/fetch_log.json.  A 404 on a probe is recorded and
is not an error."""
import json
import time
import urllib.error
import urllib.request

from .paths import RAW, USER_AGENT
from .sources import BIBLE_RAW, SOURCES, UD_RAW


def _get(url, dest, timeout=120):
    if dest.exists() and dest.stat().st_size > 0:
        return "cached", dest.stat().st_size
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        return f"http {e.code}", 0
    except Exception as e:  # network errors are recorded, not raised
        return f"error {type(e).__name__}", 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    time.sleep(0.3)
    return "ok", len(data)


def jobs(only=None):
    for key, s in SOURCES.items():
        if only and key not in only:
            continue
        d = RAW / key
        if s["kind"] == "ud":
            for part in s["parts"]:
                f = f"{s['prefix']}-ud-{part}.conllu"
                yield key, d / f, UD_RAW.format(repo=s["repo"], file=f)
            yield key, d / "README.md", UD_RAW.format(repo=s["repo"], file="README.md")
        elif s["kind"] == "bible":
            yield key, d / s["file"], BIBLE_RAW.format(file=s["file"].replace("'", "%27"))
        else:
            for f, url in s["files"]:
                yield key, d / f, url


def fetch_all(only=None):
    logp = RAW / "fetch_log.json"
    log = json.loads(logp.read_text()) if logp.exists() else {}
    for key, dest, url in jobs(only):
        status, size = _get(url, dest)
        log[f"{key}/{dest.name}"] = {"url": url, "status": status, "bytes": size}
        print(f"{status:12s} {size:>10d}  {key}/{dest.name}", flush=True)
    logp.write_text(json.dumps(log, indent=1))
    return log
