import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent.parent
SCRIPTS = BASE / "scripts23"
RESULTS = BASE / "results23"
RAW = RESULTS / "raw"            # large per-job logs, not committed (results23/.gitignore)
VENDOR = BASE / "vendor" / "vadugwi-v86"
UD = BASE / "data11" / "corpora"  # round-11 built treebanks (gold slots + UPOS)
KERNEL_DIR = SCRIPTS / "kernel23_rs"
for _d in (RESULTS, RAW):
    _d.mkdir(parents=True, exist_ok=True)
