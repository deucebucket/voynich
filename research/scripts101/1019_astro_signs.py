"""Round 101: dated zodiac / planet / node signs from Latin manuscripts (1350-1550).
Reads OPenn master TIFFs (CC0/PDM images, not in git) and writes data101/astro_signs_latin_1350_1550/.
Usage: python3 -I scripts101/1019_astro_signs.py --src DIR_WITH_TIFFS
Boxes are hand-placed (overlay px of a grid view: (offset_x, offset_y, scale, box)); the outline is a
background-subtracted ink mask traced with potracer (pure-python potrace).  No decipherment, no readings."""
import sys,os,json,argparse,pathlib
BASE=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(BASE/'scripts101'))
import astro_trace_lib as T
from PIL import Image,ImageDraw
OUT=BASE/'data101'/'astro_signs_latin_1350_1550'
ap=argparse.ArgumentParser();ap.add_argument('--src',required=True);a=ap.parse_args()
SRC=pathlib.Path(a.src)

# ---- manuscripts --------------------------------------------------------------------------
MS={
 'ljs226':dict(short='Penn LJS 226',
   shelfmark='Philadelphia, University of Pennsylvania, Kislak Center, LJS 226 (Certain astrological and astronomical figures), horoscope template (catalogue f. 3v)',
   place='England (catalogue: England and Spain)',
   url='https://openn.library.upenn.edu/Data/0001/html/ljs226.html', image='ljs226_0193_0007',
   date_start=1400,date_end=1420,date_conf='low',tier='1350-1450',pre1450='yes',
   date_basis='OPenn/Penn catalogue: "ca. 1410 (date cited in later note, f. 2r)"; the leaves are described as from an early 15th-century English manuscript, "perhaps the manuscript book dated 1410" named on a later (1861) bifolium. No colophon or dated table on the leaf itself, so the date is catalogue-level, not secure.',
   date_source='Penn Libraries catalogue record LJS 226 (OPenn TEI Origin/Date fields)',
   licence='images: Public Domain Mark 1.0 (OPenn, Penn Libraries); catalogue metadata CC BY 4.0; tracing CC0',
   tier_note='single scribe, one chart; one instance per sign'),
 'ljs215':dict(short='Penn LJS 215',
   shelfmark='Philadelphia, University of Pennsylvania, Kislak Center, LJS 215 (Scientific miscellany, Imbert Feutrier)',
   place='France',
   url='https://openn.library.upenn.edu/Data/0001/html/ljs215.html', image=None,
   date_start=1511,date_end=1511,date_conf='high',tier='1450-1550',pre1450='no',
   date_basis='Signed and dated by the scribe: "Imbert Feutryer", 1511 (f. 225v-226r, per OPenn catalogue).',
   date_source='Penn Libraries catalogue record LJS 215 (OPenn TEI Origin field)',
   licence='images: Public Domain Mark 1.0 (OPenn, Penn Libraries); catalogue metadata CC BY 4.0; tracing CC0',
   tier_note=''),
 'ljs300':dict(short='Penn LJS 300',
   shelfmark='Philadelphia, University of Pennsylvania, Kislak Center, LJS 300 (Calendarium and ephemerides), table of planetary dignities in the signs',
   place='Lambach?, Upper Austria',
   url='https://openn.library.upenn.edu/Data/0001/html/ljs300.html', image='ljs300_0182_0040',
   date_start=1474,date_end=1506,date_conf='medium',tier='1450-1550',pre1450='no',
   date_basis='Catalogue: ca. 1500, copy of Regiomontanus\'s Calendarium (printed 1474); the ephemerides run 1480-1506 and the paper is watermarked Briquet Balance 2450 / Piccard (1467-1475). 1474 is therefore a terminus post quem, 1506 the last year the tables cover; no colophon date.',
   date_source='Penn Libraries catalogue record LJS 300 (OPenn TEI Origin/Summary/Watermark fields)',
   licence='images: Public Domain Mark 1.0 (OPenn, Penn Libraries); catalogue metadata CC BY 4.0; tracing CC0',
   tier_note=''),
}
SIGN={'aries':'Aries','taurus':'Taurus','gemini':'Gemini','cancer':'Cancer','leo':'Leo','virgo':'Virgo','libra':'Libra','scorpio':'Scorpio','sagittarius':'Sagittarius','capricorn':'Capricorn','aquarius':'Aquarius','pisces':'Pisces'}
PLANET={'saturn':'Saturn','jupiter':'Jupiter','mars':'Mars','sun':'Sun','venus':'Venus'}
# ---- instances: (ms, image, place-label, kind, name, (ox,oy,scale), box) ------------------
I=[]
def add(ms,img,where,kind,name,view,box,note='',**o): I.append(dict(ms=ms,img=img,where=where,kind=kind,name=name,view=view,box=box,note=note,opts=o))
# LJS 215 charts (nativity/horoscope diagrams), view offset/scale of the grid views used
A='ljs215_0185_0024';V=(175,400,1.6)
for n,b in {'cancer':(440,140,605,280),'gemini':(648,36,772,108),'taurus':(845,200,1040,295),'aries':(800,467,955,598),'aquarius':(873,765,1037,868),
            'capricorn':(502,857,602,992),'sagittarius':(247,945,455,1070),'scorpio':(65,795,228,890),'libra':(110,505,275,585),'virgo':(60,385,165,470)}.items():
    add('ljs215',A,'chart A (image 0185_0024, first diagram, left column)','sign',n,V,b)
add('ljs215',A,'chart A (image 0185_0024, first diagram, left column)','sign','pisces',(0,0,1.0),(760,800,840,855))
B='ljs215_0185_0036';V=(40,380,1.5)
for n,b in {'libra':(590,165,745,260),'virgo':(765,35,865,110),'leo':(890,45,960,150),'scorpio':(295,255,400,340),'cancer':(1015,225,1150,325),'gemini':(985,505,1095,565),
            'taurus':(1020,725,1205,815),'aries':(670,825,795,955),'pisces':(555,925,650,1005),'aquarius':(430,925,515,1005),'capricorn':(285,735,355,860),'sagittarius':(315,495,475,595)}.items():
    add('ljs215',B,'chart B (image 0185_0036, first diagram, left column)','sign',n,V,b)
C='ljs215_0185_0048'
for n,b in {'capricorn':(355,25,445,135),'sagittarius':(575,100,760,215),'scorpio':(820,25,975,125),'libra':(985,180,1145,272),'virgo':(900,330,1015,415),'leo':(920,460,1005,555),
            'cancer':(880,835,1010,950),'gemini':(625,780,745,855),'taurus':(375,880,580,970),'aries':(240,695,340,815),'pisces':(350,565,435,655),'aquarius':(290,460,400,540)}.items():
    add('ljs215',C,'chart C (image 0185_0048, first diagram, left column)','sign',n,V,b)
# LJS 215 planet column ("natura" column of a star table headed Aries; image 0185_0096)
P='ljs215_0185_0096';V=(1100,520,1.4)
pl=[('saturn',(155,80,235,145)),('saturn',(170,215,235,285)),('saturn',(165,365,240,435)),
    ('jupiter',(160,515,240,580)),('jupiter',(180,640,245,710)),('jupiter',(285,425,365,495)),
    ('sun',(175,775,255,845)),('mars',(275,125,395,210)),('mars',(305,965,405,1045)),
    ('venus',(300,205,370,280)),('venus',(300,490,365,565))]
cnt={}
for n,b in pl:
    cnt[n]=cnt.get(n,0)+1
    kw=dict(keep=0.02,center=False) if n=='sun' else {}
    add('ljs215',P,'star table headed "Aries", right-hand "natura" columns (image 0185_0096)','planet',n,V,b,note='identified by its standard form in a column of planet marks; the manuscript gives no name beside it',**dict(dict(margin=2,keep=0.3,center=True),**kw))
# LJS 226 horoscope square
Z='ljs226_0193_0007'
g1=(750,1100,.6);g2=(750,2900,.5);g3=(2400,1100,.5)
for n,v,b in [('aquarius',g1,(455,225,525,270)),('capricorn',g1,(765,195,840,255)),('pisces',g1,(100,565,160,625)),('aries',g1,(105,905,170,945)),
              ('taurus',g2,(95,135,160,190)),('gemini',g2,(415,465,470,505)),('cancer',g2,(670,450,755,505)),('leo',g2,(970,440,1030,495)),('virgo',g2,(1255,145,1305,200)),
              ('sagittarius',g3,(100,160,160,215)),('scorpio',g3,(410,480,465,540)),('libra',g3,(405,760,460,820))]:
    add('ljs226',Z,'horoscope square, 12 houses (catalogue f. 3v)','sign',n,v,b,note='sign order checked round the square (house 1 "oriens" holds Aries, then the others in zodiacal order); the glyph is the sign mark written outside each house',reject_red=True,margin=4)
# LJS 300 nodes
N='ljs300_0182_0040';V=(300,560,.55)
add('ljs300',N,'table of dignities, column "Caput draconis", row 3 (catalogue f. 20r)','node','caput_draconis',V,(980,550,1030,586),note='cell mark in the Caput draconis column (dragon\'s head)',margin=0,keep=0.5,rm_hlines=True)
add('ljs300',N,'table of dignities, column "Cauda draconis", row 9 (catalogue f. 20r)','node','cauda_draconis',V,(1078,885,1128,925),note='cell mark in the Cauda draconis column (dragon\'s tail)',margin=0,keep=0.5,rm_hlines=True)

LATIN={'aries':'Aries','taurus':'Taurus','gemini':'Gemini','cancer':'Cancer','leo':'Leo','virgo':'Virgo','libra':'Libra','scorpio':'Scorpio','sagittarius':'Sagittarius','capricorn':'Capricorn','aquarius':'Aquarius','pisces':'Pisces',
       'saturn':'Saturn','jupiter':'Jupiter','mars':'Mars','sun':'Sun','venus':'Venus','caput_draconis':"Caput draconis (dragon's head)",'cauda_draconis':"Cauda draconis (dragon's tail)"}
(OUT/'crops').mkdir(parents=True,exist_ok=True);(OUT/'svg').mkdir(exist_ok=True)
items=[];seq={}
for it in I:
    ms=MS[it['ms']]
    ox,oy,s=it['view'];a,b,c,d=it['box']
    box=(int(ox+a/s),int(oy+b/s),int(ox+c/s),int(oy+d/s))
    seq[(it['ms'],it['name'])]=seq.get((it['ms'],it['name']),0)+1
    iid='%s.%s.%d'%(it['ms'],it['name'],seq[(it['ms'],it['name'])])
    r=T.process(str(SRC/(it['img']+'.tif')),box,str(OUT/'crops'/iid),**it['opts'])
    os.replace(str(OUT/'crops'/(iid+'.svg')),str(OUT/'svg'/(iid+'.svg')))
    os.replace(str(OUT/'crops'/(iid+'_mask.png')),str(OUT/'crops'/(iid+'_mask.png')))
    nm=LATIN[it['name']]
    cite='%s, %s; OPenn image %s (master TIFF); %s'%(ms['shelfmark'],'', it['img'].split('_',1)[1],it['where'])
    items.append(dict(id=iid,name='%s: %s (%s)'%(ms['short'],nm,it['kind']),svg_path='svg/%s.svg'%iid,
      meaning=nm+(' (sign of the zodiac)' if it['kind']=='sign' else ' (planet)' if it['kind']=='planet' else ''),
      date='%d'%ms['date_start'] if ms['date_start']==ms['date_end'] else '%d-%d'%(ms['date_start'],ms['date_end']),
      source=ms['url'],citation=cite.replace(',  ,',','),url=ms['url'],
      date_start=ms['date_start'],date_end=ms['date_end'],date_basis=ms['date_basis'],date_confidence=ms['date_conf'],date_source=ms['date_source'],
      pre1450=ms['pre1450'],tier=ms['tier'],licence=ms['licence'],
      produced='traced by agent from scan: ink mask of a hand-boxed glyph on the OPenn master TIFF, outlined with potrace (potracer 0.0.4), SVG re-rendered vs mask IoU %.3f'%r['iou_svg_vs_mask'],
      verified=None,verified_note=None,
      meaning_source='the sign/planet name is the standard identification of the form: for zodiac signs by position in the zodiacal sequence round the chart (not read from a label next to the glyph); '+it['note'],
      tags=['astro',it['kind'],it['name'],it['ms']],flags=['hand_boxed','identified_by_form_and_position'],
      _r=r,_img=it['img'],_where=it['where']))
print(len(items),'items')

# ---- verification by eye (contact sheet, crop vs mask), recorded per item -------------------------
BAD={ # mask differs visibly from the glyph (extra fragments of neighbours/ruling/frame, or clipped)
 'ljs215.pisces.1':'mask includes the red underline of the chart cell',
 'ljs215.aquarius.2':'mask includes parts of the neighbouring Aquarius mark above',
 'ljs215.aquarius.3':'mask includes part of a neighbouring stroke',
 'ljs226.libra.1':'mask includes part of the red frame line / clipped on the right',
 'ljs226.virgo.1':'glyph overlaps the red house line; mask is ragged',
 'ljs226.scorpio.1':'glyph overlaps the red house line; mask ragged',
 'ljs215.jupiter.1':'mask includes ruled-line and neighbour fragments','ljs215.jupiter.2':'mask includes ruled-line and neighbour fragments','ljs215.jupiter.3':'mask includes ruled-line and neighbour fragments',
 'ljs215.saturn.1':'mask includes ruled-line fragments','ljs215.saturn.2':'mask includes ruled-line and neighbour fragments','ljs215.saturn.3':'mask includes ruled-line and neighbour fragments',
 'ljs215.mars.1':'mask includes ruled-line and neighbour fragments','ljs215.mars.2':'mask includes ruled-line and neighbour fragments',
 'ljs215.venus.1':'mask includes neighbour fragments','ljs215.venus.2':'mask includes neighbour fragments',
 'ljs300.cauda_draconis.1':'mask includes a small ruling fragment at lower left'}
for it in items:
    bad=BAD.get(it['id'])
    it['verified']=bad is None
    it['verified_note']=('crop and mask compared by eye on the contact sheet (round 101 astro); the traced outline is a faithful trace of the mask (IoU %.2f)'%it['_r']['iou_svg_vs_mask']) if bad is None else ('NOT clean: '+bad+'. The glyph form is legible in the crop; use the crop, not the outline, for fine detail.')
    if bad: it['flags'].append('mask_not_clean')
# ---- contact sheet, index, set json ----------------------------------------------------------------
H=84;cells=[]
for it in items:
    a=Image.open(OUT/'crops'/(it['id']+'.png')).convert('RGB');m=Image.open(OUT/'crops'/(it['id']+'_mask.png')).convert('RGB')
    r=H/a.height;a=a.resize((max(1,int(a.width*r)),H));m=m.resize(a.size)
    c=Image.new('RGB',(a.width*2+6,H+14),'white');c.paste(a,(0,14));c.paste(m,(a.width+6,14))
    ImageDraw.Draw(c).text((1,1),it['id']+('*' if not it['verified'] else ''),fill='red');cells.append((it['tier'],c))
W=1700;sheet_rows=[];
for tier in ('1350-1450','1450-1550'):
    row=[];rw=0
    sheet_rows.append(('T',tier))
    for t,c in cells:
        if t!=tier: continue
        if rw+c.width+8>W: sheet_rows.append(('R',row));row=[];rw=0
        row.append(c);rw+=c.width+8
    sheet_rows.append(('R',row))
Hs=sum(22 if k=='T' else H+22 for k,_ in sheet_rows)
sh=Image.new('RGB',(W,Hs),'white');y=0;d=ImageDraw.Draw(sh)
for k,v in sheet_rows:
    if k=='T': d.text((4,y+4),'tier '+v+'   (* = outline not clean, see verified_note)',fill='black');y+=22;continue
    x=0
    for c in v: sh.paste(c,(x,y));x+=c.width+8
    y+=H+22
sh.save(OUT/'contact.png')
for it in items:
    for k in ('_r','_img','_where'): it.pop(k,None)
by={}
for it in items:
    by.setdefault((it['tier'],it['tags'][3]),{}).setdefault(it['tags'][2],0);by[(it['tier'],it['tags'][3])][it['tags'][2]]+=1
setj=dict(set_id='astro_signs_latin_1350_1550',name='Zodiac, planet and node signs in dated Latin manuscripts, 1350-1550',
  description='Hand-boxed, potrace-outlined sign forms from Latin manuscripts whose images are open (Penn OPenn, Public Domain Mark). Tier 1350-1450 holds one manuscript (Penn LJS 226, ca. 1410, catalogue-dated); tier 1450-1550 holds Penn LJS 215 (signed 1511) and Penn LJS 300 (post-1474). meaning = the sign\'s name. Data only; no comparison with any other script.',
  items=items)
json.dump(setj,open(OUT/'symbollab_set.json','w'),indent=1,ensure_ascii=False)
idx=dict(set_id=setj['set_id'],count=len(items),verified=sum(1 for i in items if i['verified']),
  by_tier_manuscript={'%s | %s'%k:v for k,v in by.items()},
  items=[dict(id=i['id'],tier=i['tier'],date_start=i['date_start'],date_end=i['date_end'],verified=i['verified']) for i in items])
json.dump(idx,open(OUT/'index.json','w'),indent=1)
print('wrote',len(items),'verified',idx['verified'])
