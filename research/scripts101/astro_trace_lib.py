import sys, site
sys.path.append(site.getusersitepackages())
import json,cv2,numpy as np
cv2.setNumThreads(1)
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
import potrace
_cache={}
def load(tif):
    if tif not in _cache: _cache[tif]=np.array(Image.open(tif).convert('RGB'))
    return _cache[tif]
def ink(rgb,thr=None):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))
    ds=[]
    for c in range(3):
        ch=rgb[:,:,c]
        ds.append(cv2.subtract(cv2.morphologyEx(ch,cv2.MORPH_CLOSE,k),ch))
    d=np.maximum(np.maximum(ds[0],ds[1]),ds[2])
    d=cv2.GaussianBlur(d,(3,3),0)
    t=thr if thr else max(30,int(cv2.threshold(d,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)[0]*0.8))
    _,m=cv2.threshold(d,t,255,cv2.THRESH_BINARY)
    return m,t
def clean(m,keep=0.12):
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    if n<=1: return m
    areas=st[1:,4];mx=areas.max()
    out=np.zeros_like(m)
    H,W=m.shape
    for i in range(1,n):
        x,y,w,h,a=st[i]
        edge=(x<=1 or y<=1 or x+w>=W-1 or y+h>=H-1)
        if a>=keep*mx and a>=25 and not (edge and a<0.4*mx): out[lab==i]=255
    return out
def to_svg(mask,path,scale=3):
    big=cv2.resize(mask,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
    big=cv2.GaussianBlur(big,(0,0),scale*0.6)
    bm=(big>127)
    bmp=potrace.Bitmap(~bm)  # potracer treats False as ink
    pl=bmp.trace(turdsize=20*scale,alphamax=1.0,opticurve=True,opttolerance=0.4)
    H,W=bm.shape
    parts=[]
    for c in pl:
        d=[];s=c.start_point
        d.append("M%.1f %.1f"%(s.x,s.y))
        for seg in c.segments:
            if seg.is_corner:
                d.append("L%.1f %.1f L%.1f %.1f"%(seg.c.x,seg.c.y,seg.end_point.x,seg.end_point.y))
            else:
                d.append("C%.1f %.1f %.1f %.1f %.1f %.1f"%(seg.c1.x,seg.c1.y,seg.c2.x,seg.c2.y,seg.end_point.x,seg.end_point.y))
        parts.append("".join(d)+"Z")
    svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d"><path fill="#000" fill-rule="evenodd" d="%s"/></svg>'%(W,H,W//scale*2,H//scale*2," ".join(parts))
    open(path,'w').write(svg)
    return bm
def process(tif,box,prefix,margin=8,thr=None,keep=0.12,reject_red=False,center=False,rm_hlines=False):
    """box=(x0,y0,x1,y1) in source px. writes prefix.png (crop), prefix_mask.png, prefix.svg; returns stats"""
    rgb=load(tif);x0,y0,x1,y1=box
    x0=max(0,x0-margin);y0=max(0,y0-margin);x1=min(rgb.shape[1],x1+margin);y1=min(rgb.shape[0],y1+margin)
    crop=rgb[y0:y1,x0:x1]
    m,t=ink(crop,thr)
    if reject_red:
        c=crop.astype(int);red=(c[:,:,0]-c[:,:,2])>25
        m[red]=0
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
    if rm_hlines:
        kw=max(15,int(0.85*m.shape[1]))
        ln=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(kw,1)))
        ln=cv2.dilate(ln,cv2.getStructuringElement(cv2.MORPH_RECT,(1,5)))
        m[ln>0]=0
    m=clean(m,keep)
    if center:
        n,lab,st,cen=cv2.connectedComponentsWithStats(m);H,W=m.shape;o=np.zeros_like(m)
        for i in range(1,n):
            cx,cy=cen[i]
            if 0.2*W<cx<0.8*W and 0.2*H<cy<0.8*H: o[lab==i]=255
        if o.any(): m=o
    # drop components touching nothing? keep as is
    Image.fromarray(crop).save(prefix+'.png')
    Image.fromarray(m).save(prefix+'_mask.png')
    bm=to_svg(m,prefix+'.svg')
    # fidelity: IoU between traced raster (re-render from svg-bitmap) and mask
    import subprocess,tempfile,os
    mm=cv2.resize(m,(bm.shape[1],bm.shape[0]),interpolation=cv2.INTER_NEAREST)>127
    H,W=bm.shape
    with tempfile.TemporaryDirectory() as td:
        png=os.path.join(td,'r.png')
        subprocess.run(['magick','-density','72','-background','white',prefix+'.svg','-resize','%dx%d!'%(W,H),'-colorspace','Gray','-threshold','50%',png],check=True,capture_output=True)
        rr=np.array(Image.open(png).convert('L'))<128
    iou=float((mm&rr).sum()/max(1,(mm|rr).sum()))
    return dict(box=[x0,y0,x1,y1],thr=int(t),ink_px=int((m>0).sum()),iou_svg_vs_mask=round(iou,3))
