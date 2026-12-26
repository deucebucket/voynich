"""Round 41 (c) descriptive comparison: relative heights of Voynich gallows/bench parts (results30/parts anchors) and a few corpus counts,
next to the mark-part height tables from results41/census.json. Writes results41/voynich_compare.json. No test statistic."""
import json, collections
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
parts = {i['id']: i for i in json.load(open(BASE/'results30/parts/index.json'))['items']}
BASE_Y = 2500
TOP = {'k': 1471, 't': 1410, 'f': 824, 'p': 1144}   # glyph top = min bbox y of its parts (see results30/parts/index.json)
def rel(pid, g):  # relative height of the attach point (0 = baseline, 1 = glyph top)
    return round((BASE_Y-parts[pid]['anchors'][0]['y'])/(BASE_Y-TOP[g]), 2)
def relc(pid, g):  # relative height of the part's bbox centre
    b = parts[pid]['bbox']; return round((BASE_Y-(b[1]+b[3])/2)/(BASE_Y-TOP[g]), 2)
vp = {
 'k_top_loop': {'glyph': 'k', 'attach_h': rel('k_top_loop', 'k'), 'centre_h': relc('k_top_loop', 'k'), 'side': 'C'},
 't_top_two_loops': {'glyph': 't', 'attach_h': rel('t_top_two_loops', 't'), 'centre_h': relc('t_top_two_loops', 't'), 'side': 'L+R'},
 'f_top_loop': {'glyph': 'f', 'attach_h': rel('f_top_loop', 'f'), 'centre_h': relc('f_top_loop', 'f'), 'side': 'C'},
 'p_top_two_loops': {'glyph': 'p', 'attach_h': rel('p_top_two_loops', 'p'), 'centre_h': relc('p_top_two_loops', 'p'), 'side': 'L+R'},
 'left_hook': {'glyph': 'p', 'attach_h': rel('left_hook', 'p'), 'centre_h': relc('left_hook', 'p'), 'side': 'L'},
 'left_flat_bar': {'glyph': 'p', 'attach_h': rel('left_flat_bar', 'p'), 'centre_h': relc('left_flat_bar', 'p'), 'side': 'L'},
 'gallows_stem_pair': {'glyph': 'k', 'attach_h': rel('gallows_stem_pair', 'k'), 'centre_h': relc('gallows_stem_pair', 'k'), 'side': 'C (two legs at foot)'},
}
# corpus counts (round-1 corpus, letters inside words, EVA letters k t p f; q followed by o)
c = collections.Counter(); q = qo = 0; nw = 0
for ln in open(BASE/'data/eva_words.jsonl'):
    w = json.loads(ln)['word']; nw += 1
    for ch in w: c[ch] += 1
    q += w.count('q'); qo += w.count('qo')
two = c['k']+c['t']; one = c['p']+c['f']
# marks: orb tokens stacked (>=2 orb tokens with different heights on a staff)
lab = json.load(open(BASE/'results41/labels.json'))['pass1']; G = json.load(open(BASE/'results41/labels.json'))['groups']
ORB = {'op', 'os', 'ox', 'od', 'oo'}
def stacked(ids):
    n = 0
    for k in ids:
        m = lab[k]
        if m['staff'] == 'S0': continue
        hs = {t.split(':')[1][0] for t in m['tokens'] if t.split(':')[0] in ORB and t.split(':')[1] != '-'}
        n += len(hs) >= 2
    return n
out = {'voynich_parts_relative_height': vp, 'corpus_round1': {'n_words': nw, 'k': c['k'], 't': c['t'], 'p': c['p'], 'f': c['f'], 'two_leg_share_of_gallows_letters': two/(two+one), 'q_count': q, 'q_followed_by_o': qo, 'q_followed_by_o_share': qo/q},
       'marks_stacked_orbs_on_staff': {'pre1450': stacked(G['A']), 'later': stacked(G['B'])}}
json.dump(out, open(BASE/'results41/voynich_compare.json', 'w'), indent=1); print(json.dumps(out, indent=1))
