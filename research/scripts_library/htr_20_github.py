"""Fetch transcription-only files (ALTO/PAGE xml, txt, csv, tsv, json<50MB, README/LICENCE) from
GitHub HTR repos listed in the HTR-United catalogue. Blobless shallow clone + pathspec checkout,
so images are never downloaded. Usage: htr_20_github.py slug=url ..."""
import sys, subprocess, pathlib, shutil, re
BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "data_library/texts/htr"
CACHE = BASE / "data_library/_cache/htr/gh"
REPOS = {
 "iforal": "https://github.com/Arch-W/iForal-Dataset",
 "ciham_fabliaux": "https://github.com/CIHAM-HTR/Fabliaux",
 "ciham_liber": "https://github.com/CIHAM-HTR/Liber",
 "gallicorpora_mss15": "https://github.com/Gallicorpora/HTR-MSS-15e-Siecle",
 "gallicorpora_incunable15": "https://github.com/Gallicorpora/HTR-incunable-15e-siecle",
 "cremma_medieval_lat": "https://github.com/HTR-United/CREMMA-Medieval-LAT",
 "cremma_medieval": "https://github.com/HTR-United/cremma-medieval",
 "htromance_french": "https://github.com/HTRomance-Project/medieval-french",
 "htromance_italian": "https://github.com/HTRomance-Project/medieval-italian",
 "htromance_latin": "https://github.com/HTRomance-Project/medieval-latin",
 "htromance_spain": "https://github.com/HTRomance-Project/middle-ages-in-spain",
 "verard": "https://github.com/LaurieHoeben/Verard-corpus",
 "boccace_genealogie": "https://github.com/PSL-Chartes-HTR-Students/HN2021-Boccace",
 "decameronfr": "https://github.com/PSL-Chartes-HTR-Students/TNAH-2021-DecameronFR",
 "paris_bible": "https://github.com/parisbible/ground_truth",
 "hpgtr_greek": "https://github.com/vivianpl/hpgtr",
}
EXT = re.compile(r"\.(xml|txt|csv|tsv|jsonl?|md|yml|yaml|cff)$|(^|/)(LICEN[CS]E|README)[^/]*$", re.I)
def sh(*a, cwd=None, check=True):
    return subprocess.run(a, cwd=cwd, check=check, capture_output=True, text=True)
sel = dict(a.split("=", 1) for a in sys.argv[1:]) or REPOS
CACHE.mkdir(parents=True, exist_ok=True)
for slug, url in sel.items():
    dest = OUT / slug
    if (dest / ".done").exists():
        print(slug, "done"); continue
    repo = CACHE / slug
    if repo.exists(): shutil.rmtree(repo)
    try:
        sh("git", "clone", "--depth", "1", "--filter=blob:none", "--no-checkout", url, str(repo))
        ls = sh("git", "ls-tree", "-r", "-l", "HEAD", cwd=repo).stdout.splitlines()
        paths = []
        for l in ls:
            meta, p = l.split("\t", 1)
            size = meta.split()[3]
            size = int(size) if size.isdigit() else 0
            if EXT.search(p) and size < 50_000_000 and not p.startswith(".github"):
                paths.append(p)
        tot = len(paths)
        dest.mkdir(parents=True, exist_ok=True)
        # checkout in batches
        for i in range(0, tot, 400):
            sh("git", "checkout", "HEAD", "--", *paths[i:i+400], cwd=repo)
        for p in paths:
            t = dest / p; t.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(repo / p, t)
        rev = sh("git", "rev-parse", "HEAD", cwd=repo).stdout.strip()
        (dest / ".done").write_text(f"{url}\n{rev}\n{tot} files\n")
        print(slug, tot, "files", rev[:8], flush=True)
    except Exception as e:
        print("FAIL", slug, getattr(e, "stderr", e), flush=True)
    finally:
        shutil.rmtree(repo, ignore_errors=True)
