"""Round 41: choose the 15% second-pass subset (seed 4141) and build shuffled sheets. Usage: 411_pass2_sheets.py OUTDIR"""
import json, random, sys, importlib.util
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('s410', BASE/'scripts41/410_sheets.py'); 
sys.argv = [sys.argv[0], sys.argv[1]]
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
s = json.load(open(BASE/'results41/sample.json'))
ids = s['A'] + s['B']
rng = random.Random(4141)
sub = rng.sample(ids, round(0.15*len(ids)))
json.dump(sub, open(BASE/'results41/pass2_ids.json', 'w'))
order = sub[:]; random.Random(7).shuffle(order)
for n in range(0, len(order), 20):
    m.sheet(order[n:n+20], f'p2_{n//20}.png')
print(len(sub))
