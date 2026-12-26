"""Round 39: wheel table. Centre / outer radius are rough eye estimates on a thumbnail (thumb coords), refined by the fitter."""
from PIL import Image
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE/'library/manuscripts/voynich/source'

def thumb_scale(fn):
    w, h = Image.open(SRC/fn).size
    s = min(1400/w, 1000/h, 1.0)
    return 1/s          # full px per thumb px

# id, file, (cx, cy, R) in thumbnail px of the file, family tag
RAW = [
 ('f57v',   '0114-f57v.jpg', None, 'ring'),
 ('f67r1',  '0121-f67r.jpg', (372, 505, 300), 'ring'),
 ('f67r2',  '0121-f67r.jpg', (985, 408, 310), 'ring'),
 ('f67v1',  '0122-f67v.jpg', (355, 370, 310), 'ring'),
 ('f67v2',  '0122-f67v.jpg', (990, 385, 290), 'ring'),
 ('f68r1',  '0123-f68r.jpg', (235, 270, 175), 'star'),
 ('f68r2',  '0123-f68r.jpg', (615, 320, 165), 'star'),
 ('f68r3',  '0123-f68r.jpg', (1050, 310, 215), 'ring'),
 ('f68v3',  '0124-f68v.jpg', (365, 320, 215), 'ring'),
 ('f68v2',  '0124-f68v.jpg', (785, 285, 160), 'ring'),
 ('f68v1',  '0124-f68v.jpg', (1160, 290, 185), 'ring'),
 ('f69r',   '0125-f69r.jpg', (355, 470, 250), 'ring'),
 ('f69v',   '0126-69v-and-70r.jpg', (285, 305, 190), 'ring'),
 ('f70r1',  '0126-69v-and-70r.jpg', (660, 310, 190), 'ring'),
 ('f70r2',  '0126-69v-and-70r.jpg', (1010, 300, 175), 'ring'),
 ('f70v1',  '0127-70v-part.jpg', (530, 490, 365), 'zodiac'),
 ('f70v2',  '0128-70v-part-2.jpg', (455, 440, 315), 'zodiac'),
 ('f71r',   '0129-f71r.jpg', (342, 470, 310), 'zodiac'),
 ('f71v',   '0130-71v-and-72r.jpg', (215, 250, 140), 'zodiac'),
 ('f72r1',  '0130-71v-and-72r.jpg', (510, 255, 145), 'zodiac'),
 ('f72r2',  '0130-71v-and-72r.jpg', (820, 240, 135), 'zodiac'),
 ('f72r3',  '0130-71v-and-72r.jpg', (1115, 235, 175), 'zodiac'),
 ('f72v1',  '0131-72v-part.jpg', (545, 455, 270), 'zodiac'),
 ('f72v2',  '0131-72v-part.jpg', (1075, 445, 255), 'zodiac'),
 ('f72v3',  '0132-72v-part-2.jpg', (430, 450, 290), 'zodiac'),
 ('f73r',   '0133-f73r.jpg', (325, 420, 255), 'zodiac'),
 ('f73v',   '0134-f73v.jpg', (440, 470, 285), 'zodiac'),
]

def wheels():
    out = []
    for wid, fn, est, kind in RAW:
        if est is None:
            cx, cy, R = 1726, 1463, 1250
        else:
            s = thumb_scale(fn); cx, cy, R = est[0]*s, est[1]*s, est[2]*s
        out.append(dict(id=wid, file=fn, cx=cx, cy=cy, R=R, kind=kind))
    return out
