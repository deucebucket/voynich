# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
import json,subprocess,sys,os
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import scratch_dir  # noqa: E402  (portability: no hard-coded paths)
from PIL import Image,ImageDraw
B=str(scratch_dir())+'/'
D=B+'wt100/data45/cappelli_abbrev_signs/'
V=B+'verify/'
idx=json.load(open(D+'index.json'))
PN={'XXVI':31,'XXVII':32,'XXXI':36,'XXXII':37,'XXXIII':38,'XXXIV':39,'XXXV':40}
os.makedirs(V+'cappelli_sheets/tr',exist_ok=True)
sheets={}
for it in idx:
    pid=it['id'].split('.')[1]; rn=pid[1:].split('_')[0]; n=PN[rn]
    x,y,w,h=it['crop_box_px']
    im=Image.open(V+'cappelli_pages/n%d.jpg'%n).convert('RGB')
    m=15
    sign=im.crop((max(0,x-m),max(0,y-m),x+w+m,y+h+m))
    # gloss: from x to right edge, same band (generous)
    gl=im.crop((max(0,x-m),max(0,y-25),min(1734,x+m+1000),y+h+25))
    png=V+'cappelli_sheets/tr/%s.png'%pid
    subprocess.run(['magick','-background','white','-density','200',D+'svg/%s.svg'%pid,'-flatten','-resize','260x260',png],check=True)
    tr=Image.open(png).convert('RGB')
    s=2
    sign2=sign.resize((sign.width*s,sign.height*s))
    H=max(sign2.height,tr.height,gl.height)+10
    W=sign2.width+tr.width+gl.width+40
    c=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(c)
    c.paste(sign2,(0,0)); c.paste(tr,(sign2.width+10,0)); c.paste(gl,(sign2.width+tr.width+30,0))
    d.text((2,H-10),pid,fill='red')
    c.save(V+'cappelli_sheets/%s.png'%pid)
    sheets.setdefault(rn,[]).append(pid)
json.dump(sheets,open(V+'sheets.json','w'))
