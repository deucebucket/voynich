"""Round 156 Arm 1 exemplar collection helpers (DATA ONLY; nothing here compares to Voynich).

Sources: IIIF image services (e-codices, BSB, Trinity, Wellcome, Vatican, ...) and OPenn master TIFFs.
Every exemplar must be LOOKED AT before verified=yes.  Use as:

    import sys; sys.path.insert(0,'scripts156'); import exemplar_lib as L
    img = L.IIIF('https://www.e-codices.unifr.ch/loris/xxx/xxx.jp2')   # image service base (no /info.json)
    L.preview(img, 'prev.png', maxdim=1600)                  # grid labelled in FULL-RES coords: view it with Read
    L.preview(img, 'prev2.png', box=(x,y,w,h), maxdim=1400)  # zoom on a region
    L.add(part='a_numeral4_<collector>', lineage='a_numeral4', src=img, box=(x,y,w,h), slug='ljs174', folio='f. 27r', n=1,
          library=..., shelfmark=..., iiif_manifest=..., date_start=1401, date_end=1404, date_basis='internal date (f. 23r, 76v)',
          date_confidence='high', licence='Public Domain Mark', verified='yes', verified_note='...what I saw...', collector='...')
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import scratch_dir, get  # noqa: E402  (portability: no hard-coded paths)
import csv, hashlib, io, json, os, time, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
BASE = Path(__file__).resolve().parent.parent
OUT = BASE / 'data156' / 'exemplars'
CACHE = Path(os.environ.get('R156_CACHE') or scratch_dir() / 'r156cache')
CACHE.mkdir(parents=True, exist_ok=True)
UA = 'voynich-research-data-collection/1.0 (academic; polite)'
FIELDS = ['lineage','exemplar_id','library','shelfmark','folio','iiif_manifest','iiif_region_url','date_start','date_end',
          'date_basis','date_confidence','licence','verified','verified_note','collector']
_last = [0.0]

def get(url, binary=True, delay=1.0, tries=3):
    """Polite cached GET (>=delay s between uncached requests)."""
    f = CACHE / hashlib.sha1(url.encode()).hexdigest()
    if f.exists():
        b = f.read_bytes()
    else:
        for t in range(tries):
            wait = delay - (time.time() - _last[0])
            if wait > 0: time.sleep(wait)
            try:
                req = urllib.request.Request(url.replace(' ','%20'), headers={'User-Agent': UA})
                b = urllib.request.urlopen(req, timeout=120).read()
                _last[0] = time.time(); break
            except Exception as e:
                _last[0] = time.time()
                if t == tries - 1: raise
                time.sleep(3 * (t + 1))
        f.write_bytes(b)
    return b if binary else b.decode('utf8', 'replace')

class IIIF:
    """A IIIF Image API service. Coordinates are full-resolution pixels."""
    def __init__(self, base, full_url_tmpl=None):
        self.base = base.rstrip('/')
        info = json.loads(get(self.base + '/info.json', binary=False))
        self.w, self.h = info['width'], info['height']
    def region_url(self, box, size='full'):
        x, y, w, h = [int(round(v)) for v in box]
        return f'{self.base}/{x},{y},{w},{h}/{size}/0/default.jpg'
    def region(self, box, size='full'):
        return Image.open(io.BytesIO(get(self.region_url(box, size)))).convert('RGB')
    def whole(self, maxdim=2000):
        return Image.open(io.BytesIO(get(f'{self.base}/full/!{maxdim},{maxdim}/0/default.jpg'))).convert('RGB')

class OPenn:
    """OPenn master TIFF (full-res). id like 'ljs174/0331_0000' ; coordinates are master pixels."""
    def __init__(self, ms, img):
        self.url = f'https://openn.library.upenn.edu/Data/0001/{ms}/data/master/{img}.tif'
        self.web = f'https://openn.library.upenn.edu/Data/0001/{ms}/data/web/{img}_web.jpg'
        self._im = None
        self.base = self.url
    @property
    def im(self):
        if self._im is None: self._im = Image.open(io.BytesIO(get(self.url))).convert('RGB')
        return self._im
    @property
    def w(self): return self.im.width
    @property
    def h(self): return self.im.height
    def region_url(self, box, size='full'):
        x, y, w, h = [int(round(v)) for v in box]
        return f'{self.url}#xywh={x},{y},{w},{h}'
    def region(self, box, size='full'):
        x, y, w, h = [int(round(v)) for v in box]
        return self.im.crop((x, y, x + w, y + h))
    def whole(self, maxdim=2000):
        im = self.im.copy(); im.thumbnail((maxdim, maxdim)); return im

def preview(src, out, box=None, maxdim=1600, grid=True):
    """Save a preview (whole page or zoomed box) with a coordinate grid labelled in full-res pixels."""
    if box is None:
        im = src.whole(maxdim); sx = src.w / im.width; sy = src.h / im.height; ox = oy = 0
    else:
        x, y, w, h = box
        s = max(1, int(max(w, h) / maxdim)) if max(w, h) > maxdim else 1
        im = src.region(box); 
        if max(im.size) > maxdim: im.thumbnail((maxdim, maxdim))
        sx = w / im.width; sy = h / im.height; ox, oy = x, y
    if grid:
        d = ImageDraw.Draw(im)
        span = max(im.width * sx, im.height * sy)
        step = next(s for s in (10, 20, 50, 100, 200, 250, 500, 1000, 2000) if span / s <= 12)
        gx = (int(ox // step) + 1) * step
        while (gx - ox) / sx < im.width:
            px = (gx - ox) / sx; d.line([(px, 0), (px, im.height)], fill=(255, 0, 0), width=1); d.text((px + 2, 2), str(gx), fill=(255, 0, 0)); gx += step
        gy = (int(oy // step) + 1) * step
        while (gy - oy) / sy < im.height:
            py = (gy - oy) / sy; d.line([(0, py), (im.width, py)], fill=(0, 0, 255), width=1); d.text((2, py + 2), str(gy), fill=(0, 0, 255)); gy += step
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out); return out

def add(part, lineage, src, box, slug, folio, n, library, shelfmark, iiif_manifest, date_start, date_end, date_basis,
        date_confidence, licence, verified, verified_note, collector, pad=0):
    """Crop box (full-res px) from src, save PNG, append a row to data156/exemplars/_parts/<part>.csv.  Returns exemplar_id."""
    x, y, w, h = box
    crop = src.region((x - pad, y - pad, w + 2 * pad, h + 2 * pad))
    fol = ''.join(c for c in folio.lower().replace('.', '').replace(' ', '') if c.isalnum())
    eid = f'{slug}_{fol}_{n}'
    d = OUT / lineage; d.mkdir(parents=True, exist_ok=True)
    crop.save(d / f'{eid}.png')
    row = dict(lineage=lineage, exemplar_id=eid, library=library, shelfmark=shelfmark, folio=folio, iiif_manifest=iiif_manifest,
               iiif_region_url=src.region_url((x - pad, y - pad, w + 2 * pad, h + 2 * pad)), date_start=date_start, date_end=date_end,
               date_basis=date_basis, date_confidence=date_confidence, licence=licence, verified=verified,
               verified_note=verified_note, collector=collector)
    p = OUT / '_parts'; p.mkdir(parents=True, exist_ok=True)
    f = p / f'{part}.csv'; new = not f.exists()
    with open(f, 'a', newline='') as fh:
        wr = csv.DictWriter(fh, FIELDS)
        if new: wr.writeheader()
        wr.writerow(row)
    return eid

def contact_sheet(lineage, out=None, cell=96, cols=10):
    """Contact sheet of all crops of one lineage (labelled with exemplar_id)."""
    files = sorted((OUT / lineage).glob('*.png'))
    files = [f for f in files if not f.name.startswith('contact')]
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (cell + 6), rows * (cell + 26)), 'white'); d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        im = Image.open(f).convert('RGB'); im.thumbnail((cell, cell))
        cx, cy = (i % cols) * (cell + 6), (i // cols) * (cell + 26)
        sheet.paste(im, (cx + 3, cy + 3)); d.text((cx + 3, cy + cell + 6), f.stem[:16], fill=(0, 0, 0))
        d.text((cx + 3, cy + cell + 15), f.stem[16:32], fill=(0, 0, 0))
    out = out or (OUT / lineage / 'contact.png'); sheet.save(out); return out
