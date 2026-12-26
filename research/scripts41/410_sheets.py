"""Round 41: build the sample lists and contact sheets for eye labelling.
Usage: 410_sheets.py OUTDIR  (writes sample.json and sheet_XX.png)"""
import json, random, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
BASE = Path(__file__).resolve().parent.parent
D = BASE/'data31/merchant_marks'
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
marks = json.load(open(D/'index.json'))['marks']
A = [str(m['hudd_no']) for m in marks if m['pre1450'] is True]
Bpool = [str(m['hudd_no']) for m in marks if m['pre1450'] is False]
rng = random.Random(41); B = sorted(rng.sample(Bpool, 150), key=lambda x: (len(x), x))
json.dump({'A': A, 'B': B}, open(BASE/'results41/sample.json', 'w'))
def sheet(ids, name, cols=5, rows=4, cw=230, ch=290):
    W, H = cols*cw, rows*ch
    im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
    try: f = ImageFont.truetype(next(__import__('glob').iglob('/usr/share/fonts/**/DejaVuSans-Bold.ttf', recursive=True)), 24)
    except Exception: f = ImageFont.load_default()
    for i, k in enumerate(ids):
        x, y = (i % cols)*cw, (i//cols)*ch
        dr.rectangle([x, y, x+cw-1, y+ch-1], outline=(150,150,150))
        p = Image.open(D/'marks'/f'{k}.png').convert('RGBA'); bg = Image.new('RGBA', p.size, 'white'); p = Image.alpha_composite(bg, p).convert('L'); p.thumbnail((cw-20, ch-45))
        im.paste(p, (x+(cw-p.width)//2, y+38))
        dr.text((x+8, y+6), k, fill=(200,0,0), font=f)
    im.save(out/name)
if __name__ == '__main__':
    ids = A + B
    for n in range(0, len(ids), 20):
        sheet(ids[n:n+20], f'sheet_{n//20:02d}.png')
    # second pass sheets built later by 411
