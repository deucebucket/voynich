import json,sys,importlib.util,numpy as np
from pathlib import Path
W=Path(sys.argv[1]); sys.path.insert(0,str(W/'scripts45'))
st=json.load(open(W/'results45/set_tests.json')); P=st['params']
prim=[(k,v) for k,v in st['V30'].items() if v.get('primary')]
print(len(prim), min(v['p'] for k,v in prim), min(v['p_holm'] for k,v in prim), sum(v['z']>0 for k,v in prim))
mp=json.load(open(W/'results45/marks_per_glyph.json')); print({k:(v['n'],v['n_p_lt_005'],v['null_glyphs_p_lt_005']) for k,v in mp['summary'].items()})
row=[r for r in mp['per_glyph']['masons_all'] if r['query']=='g:at176'][0]; print(row)
# recompute D for at176 vs t67.08 r0
import lib45
spec=importlib.util.spec_from_file_location('t451',W/'scripts45/451_shape_test.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
S=m.S
q=m.Shape(m.svg_mask(str(W/'results30/glyphs/at176.svg'),1000)); r=m.Shape(m.svg_mask(str(W/'data32/masons_marks/svg/rziha.t67.08.svg'),300))
db=m.DB([r]); hu,ch,dd=db.raw(q,m.descriptor(q))
M=m.Metric(P['m_hu'],P['m_ch'],np.array(P['s_k'],np.float32),P['m_str']); print('D',M.combine(hu,ch,dd))
