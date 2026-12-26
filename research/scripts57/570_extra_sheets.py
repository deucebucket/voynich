"""Round 57: list the dated marks round 41 did not label and build contact sheets that show
only the Hudd number (no owner, date or text).  Usage: 570_extra_sheets.py OUTDIR"""
import json, sys, importlib.util
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('s41', BASE/'scripts41/410_sheets.py')
marks = json.load(open(BASE/'data31/merchant_marks/index.json'))['marks']
lab = json.load(open(BASE/'results41/labels.json'))['pass1']
extra = [str(m['hudd_no']) for m in marks if m['year'] is not None and str(m['hudd_no']) not in lab]
json.dump({'extra': extra}, open(BASE/'results57/extra_ids.json', 'w'))
print(len(extra), extra)
if len(sys.argv) > 1:
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    # reuse round 41's sheet drawer without running its __main__ (which rewrites results41/sample.json)
    src = (BASE/'scripts41/410_sheets.py').read_text().split("if __name__ == '__main__':")[0]
    src = src.replace("json.dump({'A': A, 'B': B}, open(BASE/'results41/sample.json', 'w'))", "")
    src = src.replace("out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)", "")
    g = {'__file__': str(BASE/'scripts41/410_sheets.py'), 'out': out}
    exec(compile(src, '410_sheets', 'exec'), g)
    for n in range(0, len(extra), 20):
        g['sheet'](extra[n:n+20], f'extra_{n//20:02d}.png')
