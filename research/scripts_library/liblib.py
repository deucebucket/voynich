"""Shared helpers for the library acquisition track (data only).

Polite fetch (>= 1 s between requests per host, generic User-Agent, retries,
never bypasses challenges: a 403/429/challenge page is returned as a
Blocked result and the caller records it), and the catalog row schema.
"""
import csv, json, time, hashlib, pathlib, urllib.request, urllib.error, urllib.parse
import threading

BASE = pathlib.Path(__file__).resolve().parent.parent
UA = "library-research-fetch/1.0 (open IIIF/OAI client; polite, research use)"
MIN_GAP = 1.0
_last = {}
_lock = threading.Lock()

CATALOG_FIELDS = [
    "id", "institution", "shelfmark", "title", "date_start", "date_end",
    "date_basis", "place", "language_script", "genre", "iiif_manifest",
    "transcription", "transcription_source", "licence", "access_method",
    "fetched", "needs", "period", "notes",
]
# needs: comma list of  a_numeral4, b_jupiter, c_merchant, d_rum, t2_table,
#   t2_inventory, t2_verse, t2_herbal, t2_recipe, t2_nonlatin, ref_printed, ref_scholarly, finding_aid
# period: pre1450 (1350-1450 gate), early (<1350), post1450 (reference only)


class Blocked(Exception):
    pass


import urllib.robotparser
_robots = {}


def robots_ok(url):
    """True if robots.txt of the host allows our generic UA (unreadable robots => allowed)."""
    u = urllib.parse.urlparse(url)
    host = u.scheme + "://" + u.netloc
    if host not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            req = urllib.request.Request(host + "/robots.txt", headers={"User-Agent": UA})
            txt = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
            if txt.lstrip().lower().startswith("<"):
                rp = None
            else:
                rp.parse(txt.splitlines())
        except Exception:
            rp = None
        _robots[host] = rp
    rp = _robots[host]
    return True if rp is None else rp.can_fetch(UA, url)


def _wait(host):
    with _lock:
        t = _last.get(host, 0)
        d = MIN_GAP - (time.time() - t)
        if d > 0:
            time.sleep(d)
        _last[host] = time.time()


def get(url, accept=None, timeout=60, retries=2, binary=False, check_robots=True):
    """GET with politeness. Raises Blocked on 401/403/429/challenge pages."""
    host = urllib.parse.urlparse(url).netloc
    if check_robots and not robots_ok(url):
        raise Blocked(f"robots.txt disallows {url}")
    last = None
    for i in range(retries + 1):
        _wait(host)
        req = urllib.request.Request(url, headers={"User-Agent": UA, **({"Accept": accept} if accept else {})})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
                if not binary:
                    txt = data.decode("utf-8", "replace")
                    if "Just a moment" in txt[:600] or "not a bot" in txt[:600] or "cf-chl" in txt[:3000]:
                        raise Blocked(f"challenge page at {url}")
                    return txt
                return data
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 429):
                raise Blocked(f"HTTP {e.code} at {url}")
            last = e
            if e.code == 404:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
        time.sleep(2 * (i + 1))
    raise last


def get_json(url, **kw):
    return json.loads(get(url, accept="application/json", **kw))


def write_rows(path, rows, fields=CATALOG_FIELDS):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def slug(s, n=60):
    import re
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:n]
