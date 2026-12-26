"""Shared helpers for the tier2 text-corpus harvest (data only)."""
import sys, json, pathlib, re, datetime, gzip
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
TEXTS = liblib.BASE / "data_library/texts"
CACHE = liblib.BASE / "data_library/_cache/tier2"; CACHE.mkdir(parents=True, exist_ok=True)

def corpus_dir(name):
    d = TEXTS / name; d.mkdir(parents=True, exist_ok=True); return d

def count_tokens(text):
    return len(re.findall(r"\S+", text))

def dir_size(d):
    return sum(f.stat().st_size for f in pathlib.Path(d).rglob("*") if f.is_file())

def register(name, *, title, source_url, licence, licence_text, language, date_range, tokens, documents,
             line_status, word_spacing, formats, notes="", needs="t2_nonlatin", genre="", transcription_source="",
             access_method="download", rows=None):
    """Write LICENCE.md, README.md, STATS.json (+ ROWS.json) for a fetched corpus."""
    d = corpus_dir(name)
    (d / "LICENCE.md").write_text(f"# Licence for {title}\n\nStated licence: {licence}\n\nSource: {source_url}\n\n{licence_text}\n")
    st = dict(name=name, title=title, source_url=source_url, licence=licence, language=language,
              date_range=date_range, tokens=tokens, documents=documents, line_status=line_status,
              word_spacing=word_spacing, formats=formats, size_bytes=dir_size(d), notes=notes, needs=needs,
              genre=genre, transcription_source=transcription_source or title, access_method=access_method,
              fetched_on=str(datetime.date.today()))
    (d / "STATS.json").write_text(json.dumps(st, indent=1, ensure_ascii=False))
    if rows is not None:
        (d / "ROWS.json").write_text(json.dumps(rows, ensure_ascii=False))
    (d / "README.md").write_text(
        f"# {title}\n\n- source: {source_url}\n- licence: {licence} (see LICENCE.md)\n- language: {language}\n"
        f"- date range: {date_range}\n- documents: {documents}\n- tokens (whitespace-split): {tokens}\n"
        f"- line breaks: {line_status}\n- word spacing: {word_spacing}\n- formats: {formats}\n- size on disk: {st['size_bytes']} bytes\n"
        f"\n{notes}\n")
    print("REGISTERED", name, tokens, "tokens", documents, "docs", st["size_bytes"], "bytes", flush=True)
    return st

def gh_contents(repo, path="", ref=None):
    import subprocess
    cmd = ["gh", "api", f"repos/{repo}/contents/{path}" + (f"?ref={ref}" if ref else "")]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode: raise RuntimeError(out.stderr[:300])
    return json.loads(out.stdout)

def gh_tree(repo, ref="HEAD"):
    import subprocess
    out = subprocess.run(["gh", "api", f"repos/{repo}/git/trees/{ref}?recursive=1"], capture_output=True, text=True)
    if out.returncode: raise RuntimeError(out.stderr[:300])
    return json.loads(out.stdout)

def raw(repo, path, ref="master", binary=False):
    return liblib.get(f"https://raw.githubusercontent.com/{repo}/{ref}/{path}", binary=binary, timeout=120)

def read_xlsx(path):
    """Minimal stdlib xlsx reader: returns list of rows (first sheet) as lists of strings."""
    import zipfile, xml.etree.ElementTree as ET
    z = zipfile.ZipFile(path)
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
    sheet = sorted(n for n in z.namelist() if n.startswith("xl/worksheets/sheet"))[0]
    rows = []
    for r in ET.fromstring(z.read(sheet)).iter("{%s}row" % ns["m"]):
        row = {}
        for c in r.findall("m:c", ns):
            ref = c.get("r"); col = 0
            for ch in re.match(r"[A-Z]+", ref).group(): col = col * 26 + ord(ch) - 64
            v = c.find("m:v", ns)
            if c.get("t") == "s" and v is not None: val = ss[int(v.text)]
            elif c.get("t") == "inlineStr": val = "".join(t.text or "" for t in c.iter("{%s}t" % ns["m"]))
            else: val = v.text if v is not None else ""
            row[col] = val
        if row:
            rows.append([row.get(i, "") for i in range(1, max(row) + 1)])
    return rows
