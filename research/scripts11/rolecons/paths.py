import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent.parent
RAW = BASE / "data11" / "raw"
CORPORA = BASE / "data11" / "corpora"
RESULTS = BASE / "results11"
SCRIPTS = BASE / "scripts11"
KERNEL_DIR = SCRIPTS / "kernel_rs"
for _d in (CORPORA, RESULTS):
    _d.mkdir(parents=True, exist_ok=True)
