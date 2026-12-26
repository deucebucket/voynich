# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
import sys,re,json,importlib,pathlib
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import cv2,numpy as np
W=pathlib.Path(sys.argv[1]); BASE=W/'wt100'
sys.path.insert(0,str(BASE/'scripts32'))
seg=importlib.import_module('321_masons_marks')
VAR=main_root()/'var'/'masons'; seg.VAR=VAR
seg.ocr=lambda img,psm,wl=None:''
idx=json.load(open(BASE/'data32/masons_marks/index.json'))['items']
byplate={}
for x in idx: byplate.setdefault(x['rziha_plate'],[]).append(x)
pages={}
for x in idx: pages[x['rziha_plate']]=(x['source_volume'][-12:-8] if False else ('07' if 'N.F. 7' in x['source_volume'] else '09'),x['source_page_pdf'])
OUT=W/'verify/sheets_rziha'
def trace(path):
    s=open(path).read(); d=re.search(r' d="([^"]*)"',s)[1]
    img=np.zeros((1000,1000),np.uint8)
    for sub in d.split('Z'):
        if not sub.strip(): continue
        pts=np.array([[float(v) for v in p.split()] for p in sub.strip().lstrip('M').split('L')]).round().astype(np.int32)
        t=np.zeros_like(img); cv2.fillPoly(t,[pts],255); img^=t
    ys,xs=np.nonzero(img); img=img[ys.min():ys.max()+1,xs.min():xs.max()+1]
    return 255-img
TS=170
def fit(a,s=None):
    h,w=a.shape; k=(TS-6)/max(h,w) if s is None else s
    a=cv2.resize(a,(max(1,int(w*k)),max(1,int(h*k))),interpolation=cv2.INTER_AREA)
    t=np.full((TS,TS),255,np.uint8); y=(TS-a.shape[0])//2; x=(TS-a.shape[1])//2; t[y:y+a.shape[0],x:x+a.shape[1]]=a; return t
mism={}
for pl,items in sorted(byplate.items()):
    v,pg=pages[pl]; f=VAR/'plates'/f'v{v}_{pg}.png'
    g,labels,mk=seg.plate(f)
    mk=[k for k in mk if k['mask'].sum()>300 and max(k['mask'].shape)>=40]
    if len(mk)!=len(items): mism[pl]=(len(mk),len(items))
    tiles=[]
    for i,(k,it) in enumerate(zip(mk,items),1):
        x0,y0,x1,y1=k['bbox']; pad=22
        crop=g[max(y0-pad,0):y1+pad,max(x0-pad,0):x1+pad]
        tr=trace(BASE/'data32'/it['svg'])
        s=(TS-6)/max(crop.shape)
        # same absolute scale for trace: trace fitted to the crop bbox size
        trs=cv2.resize(tr,(max(1,int((x1-x0+1)*s)),max(1,int((y1-y0+1)*s))),interpolation=cv2.INTER_AREA)
        T=np.full((TS,TS),255,np.uint8); yy=(TS-trs.shape[0])//2; xx=(TS-trs.shape[1])//2
        T[yy:yy+trs.shape[0],xx:xx+trs.shape[1]]=trs[:TS,:TS]
        pair=np.hstack([fit(crop,s),np.zeros((TS,2),np.uint8),T])
        cv2.rectangle(pair,(0,0),(30,16),255,-1); cv2.putText(pair,str(it['rziha_index_on_plate']),(2,12),0,0.45,0,1)
        tiles.append(pair)
    COLS=4
    while len(tiles)%COLS: tiles.append(np.full_like(tiles[0],255))
    rows=[np.hstack([np.pad(t,((2,2),(5,5)),constant_values=128) for t in tiles[i:i+COLS]]) for i in range(0,len(tiles),COLS)]
    sheet=np.vstack(rows); cv2.imwrite(str(OUT/f'plate_{pl:02d}_traces.png'),sheet)
    # reduced plate page
    sc=1100/g.shape[1]; cv2.imwrite(str(OUT/f'plate_{pl:02d}_page.png'),cv2.resize(g,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA))
print('mismatch',mism)
