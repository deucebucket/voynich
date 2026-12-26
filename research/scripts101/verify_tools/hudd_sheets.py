import sys, json, re, pathlib
import cv2, numpy as np
W=pathlib.Path(sys.argv[1]); R=W/'wt100/data31/merchant_marks'; HR=W/'hr'; OUT=W/'verify/sheets_hudd'
qa=json.load(open(R/'qa_extraction.json'))
PITCH=561.0
def fit_lattice(ink):
    n,l,st,c=cv2.connectedComponentsWithStats(ink,connectivity=8)
    cs=np.array([(x+w/2,y+h/2) for x,y,w,h,a in st[1:] if 400<w<570 and 400<h<900 and abs(w-h)<45])
    b=cs.min(0); u=np.array([PITCH,0.]); v=np.array([0.,PITCH])
    for _ in range(8):
        ij=np.round(np.linalg.solve(np.array([u,v]).T,(cs-b).T).T)
        sol,*_=np.linalg.lstsq(np.c_[np.ones(len(ij)),ij],cs,rcond=None)
        b,u,v=sol[0],sol[1],sol[2]
    return b,u,v
def trace(name):
    s=(R/'marks'/f'{name}.svg').read_text()
    m=re.search(r'viewBox="0 0 (\d+) (\d+)"',s); Wd,Ht=int(m[1]),int(m[2])
    d=re.search(r' d="([^"]*)"',s)[1]
    img=np.zeros((Ht,Wd),np.uint8)
    for sub in d.split('Z'):
        if not sub.strip(): continue
        pts=np.array([[int(a) for a in p.split(',')] for p in sub.strip().lstrip('M').split('L')],np.int32)
        t=np.zeros_like(img); cv2.fillPoly(t,[pts],255); img^=t
    return 255-img
TS=180
def fit(a,s):
    h,w=a.shape; k=s; a=cv2.resize(a,(max(1,int(w*k)),max(1,int(h*k))),interpolation=cv2.INTER_AREA)
    t=np.full((TS,TS),255,np.uint8); y=(TS-a.shape[0])//2; x=(TS-a.shape[1])//2; t[y:y+a.shape[0],x:x+a.shape[1]]=a; return t
tiles={}
pages={}
for k,v in qa.items():
    if k.startswith('page'): continue
    pages.setdefault(v['plate_pdf_page'],[]).append(k)
for pg,names in pages.items():
    g=cv2.imread(str(HR/f'p-{pg}.png'),0)
    if pg!=150:
        ink=(g<(190 if pg==180 else 150)).astype(np.uint8); b,u,v=fit_lattice(ink)
    for nm in names:
        q=qa[nm]
        if pg==150:
            x,y,w,h=q['bbox']; pad=60; x0,y0=max(x-pad,0),max(y-pad,0); x1,y1=x+w+pad,y+h+pad
        else:
            c=b+u*q['col']+v*q['row']; x0,y0=int(c[0])-300,int(c[1])-300; x1,y1=x0+600,y0+600
        crop=g[max(y0,0):y1,max(x0,0):x1]
        tr=trace(nm)
        side=max(crop.shape+tr.shape); s=(TS-6)/max(side,600 if pg!=150 else side)
        s=(TS-6)/max(max(crop.shape),max(tr.shape))
        A=fit(crop,s); B=fit(tr,s)
        pair=np.hstack([A,np.full((TS,2),0,np.uint8),B])
        cv2.rectangle(pair,(0,0),(46,16),255,-1); cv2.putText(pair,nm,(2,12),0,0.45,0,1)
        tiles[nm]=pair
order=list("abcde")+[str(i) for i in range(1,484)]
order=[n for n in order if n in tiles]
PER=32; COLS=4
for si in range(0,len(order),PER):
    ch=order[si:si+PER]; ts=[tiles[n] for n in ch]
    blank=np.full_like(ts[0],255)
    while len(ts)%COLS: ts.append(blank)
    rows=[np.hstack([np.pad(t,((2,2),(6,6)),constant_values=128) for t in ts[i:i+COLS]]) for i in range(0,len(ts),COLS)]
    cv2.imwrite(str(OUT/f'sheet_{si//PER:02d}_{ch[0]}-{ch[-1]}.png'),np.vstack(rows))
print(len(order),len(tiles))
