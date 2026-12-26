"""Round 57: owner names, persons, kin/partner groups and office flags from Hudd's entries
(rules fixed in scripts57/PREREG57_MARK_SYMBOLISM.md).  Imported by 571_family_tests.py."""
import json, re
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent

FIRST = {  # English first names, and Latin seal forms mapped to them
 'john':'john','iohannes':'john','iohannis':'john','johannis':'john','johannes':'john','iohis':'john',
 'william':'william','willi':'william','willelmi':'william','willielmi':'william','will':'william',
 'thomas':'thomas','thome':'thomas','richard':'richard','ricardi':'richard','robert':'robert','roberti':'robert',
 'roger':'roger','rogeri':'roger','walter':'walter','walteri':'walter','henry':'henry','henrici':'henry',
 'nicholas':'nicholas','nicholai':'nicholas','nicolai':'nicholas','hugh':'hugh','hugonis':'hugh',
 'stephen':'stephen','stephani':'stephen','stepheni':'stephen','stephi':'stephen','peter':'peter','petri':'peter',
 'gilbert':'gilbert','gilberti':'gilbert','adam':'adam','ade':'adam','simon':'simon','simonis':'simon',
 'geoffrey':'geoffrey','galfridi':'geoffrey','ralph':'ralph','radulfi':'ralph','radulphi':'ralph',
 'elias':'elias','elie':'elias','jordan':'jordan','jordani':'jordan','iordani':'jordan','philip':'philip',
 'philippi':'philip','edmund':'edmund','edmundi':'edmund','edward':'edward','edwardi':'edward',
 'alice':'alice','alicie':'alice','agnes':'agnes','agnetis':'agnes','matilda':'matilda','matildis':'matilda',
 'joan':'joan','johanne':'joan','margaret':'margaret','margarete':'margaret','isabel':'isabel','isabella':'isabel',
 'elizabeth':'elizabeth','christina':'christina','christiane':'christina','james':'james','david':'david',
 'reginald':'reginald','reginaldi':'reginald','everard':'everard','laurence':'laurence','lawrence':'laurence',
 'laurencii':'laurence','clement':'clement','george':'george','maurice':'maurice','mauricii':'maurice',
 'andrew':'andrew','andree':'andrew','michael':'michael','martin':'martin','luke':'luke','ellis':'elias',
 'humphrey':'humphrey','christopher':'christopher','francis':'francis','anthony':'anthony','arthur':'arthur',
 'giles':'giles','harry':'henry','jenkin':'jenkin','lewis':'lewis','matthew':'matthew','miles':'miles',
 'oliver':'oliver','owen':'owen','rees':'rees','rice':'rees','toby':'toby','ralfe':'ralph','raffe':'ralph',
 'griffith':'griffith','morgan':'morgan','alexander':'alexander','benedict':'benedict','bartholomew':'bartholomew',
 'lucy':'lucy','lucia':'lucy','emma':'emma','juliana':'juliana','katherine':'katherine','catherine':'katherine',
 'edith':'edith','mabel':'mabel','sybil':'sybil','cecily':'cecily','anne':'anne','ann':'anne','mary':'mary',
 'jane':'jane','dionysia':'dionysia','felicia':'felicia','helen':'helen','hawise':'hawise','idonea':'idonea',
}
PARTICLES = {'de', 'le', 'la', 'atte', 'at', 'ap', 'del', 'of', 'the', 'van', 'von'}
DROP = {'s', 'sigillum', 'sigill', 'sigillu', 'sigil', 'sig', 's\'', 'ave', 'maria'}
OFFICE = re.compile(r'\b(Mayor|Maior|Sheriff|Bailiff|Seneschal|Prepositor|Steward)s?\b')
KIN = re.compile(r'\b(son|sons|father|widow|wife|relict|heir|heirs|brother|daughter|executor|executors|uncle|nephew|grandson|kinsman)\b', re.I)
NAMEPAT = r"([A-Z][a-z]+)\s+((?:(?:de|le|la|atte|ap|del)\s+)?[A-Z][a-zA-Z']+)"


def surname_key(s):
    s = s.lower()
    s = re.sub(r'[^a-z ]', '', s)
    parts = [p for p in s.split() if p not in PARTICLES]
    if not parts:
        return None
    s = parts[-1].replace('y', 'i').replace('v', 'u') if parts[-1] else ''
    s = re.sub(r'(.)\1+', r'\1', s)
    while len(s) > 4 and s[-1] in 'ei':   # final -e / -ey / -ie spellings
        s = s[:-1]
    return s or None


def skeleton_key(k):
    if not k:
        return None
    return (k[0] + re.sub(r'[aeiouhwy]', '', k[1:])) or None


def first_key(f):
    f = re.sub(r'[^a-z]', '', f.lower())
    if f in FIRST:
        return FIRST[f]
    for suf in ('is', 'i', 'e'):
        if f.endswith(suf) and f[:-len(suf)] in FIRST:
            return FIRST[f[:-len(suf)]]
    return None


def split_name(s):
    """'IOHANNIS DE CHEDDRE' -> ('john', 'cheddre'); returns (first_key, surname_key, raw)."""
    w = [x for x in re.split(r'[\s.•·:,]+', s) if x]
    w = [x for x in w if x.lower().strip("'") not in DROP]
    if len(w) < 2:
        return None
    fk = first_key(w[0])
    if fk is None:
        return None
    rest = w[1:]
    # surname = first word after the first name; a particle (de/le/...) takes the word after it
    if rest and rest[0].lower() in PARTICLES and len(rest) > 1:
        rest = rest[:2]
    else:
        rest = rest[:1]
    sk = surname_key(' '.join(rest))
    if not sk or len(sk) < 3:
        return None
    return fk, sk, ' '.join(w)


def owner_of(m):
    """Rules 1-4 of the prereg, in order.  Returns dict or None."""
    t = m.get('text') or ''
    basis = m.get('owner_basis') or ''
    if m.get('owner') and basis.startswith('hudd_text'):
        r = split_name(m['owner'])
        if r:
            return dict(zip(('first', 'sur', 'raw'), r), rule='1_hudd_text')
    ins = m.get('inscription') if basis == 'seal_inscription' else None
    if not ins:
        mm = re.search(r"inscribed\s*s?\s*[.•]?\s*((?:[A-Z]{2,}[\s.•']*){2,5})", t)
        ins = mm.group(1) if mm else None
    if ins:
        r = split_name(ins)
        if r:
            return dict(zip(('first', 'sur', 'raw'), r), rule='2_inscription')
    mm = re.search(r'\b(?:[Ss]eal|[Mm]ark|[Ss]ignet) of ' + NAMEPAT, t)
    if mm:
        r = split_name(mm.group(1) + ' ' + mm.group(2))
        if r:
            return dict(zip(('first', 'sur', 'raw'), r), rule='3_seal_of')
    first_sentence = re.split(r'(?<=[a-z0-9])\.\s+(?=[A-Z])', t)[0]
    for mm in re.finditer(NAMEPAT, first_sentence):
        r = split_name(mm.group(1) + ' ' + mm.group(2))
        if r:
            return dict(zip(('first', 'sur', 'raw'), r), rule='4_first_name')
    return None


def sentences(t):
    return re.split(r'(?<=[a-z0-9)])\.\s+(?=[A-Z])', t)


def office_of(m, own):
    t = m.get('text') or ''
    if not own:
        return 0
    for s in sentences(t):
        if not OFFICE.search(s):
            continue
        low = s.lower()
        if re.match(r'\s*(He|She)\b', s) or own['sur'][:5] in surname_key_text(low):
            return 1
    return 0


def surname_key_text(low):
    """Lowercased sentence with y->i and doubled letters collapsed, for surname-prefix search."""
    s = low.replace('y', 'i').replace('v', 'u')
    return re.sub(r'(.)\1+', r'\1', s)


def build(marks, year_window_person=40):
    """Returns per-mark owner info and person ids."""
    rec = {}
    for m in marks:
        if m['year'] is None:
            continue
        # deviation (documented in the report): marks of a multi-mark group entry share one text
        # (409-424 bale marks from Roger Palmer's letters; 370-372), so no individual owner
        own = None if m.get('group_entry') else owner_of(m)
        rec[str(m['hudd_no'])] = {'year': m['year'], 'owner': own, 'office': office_of(m, own),
                                  'text': m.get('text') or '', 'date_text': m.get('date_text') or '',
                                  'similar_flag': bool(re.search(r'\bsimilar\b|same mark', m.get('text') or '', re.I))}
    # persons: same first + surname key, years within the window (single-linkage, chronological)
    pid = {}
    persons = []
    for k in sorted(rec, key=lambda k: rec[k]['year']):
        o = rec[k]['owner']
        if not o:
            continue
        hit = None
        for p in persons:
            if p['first'] == o['first'] and p['sur'] == o['sur'] and abs(rec[k]['year'] - p['last']) <= year_window_person:
                hit = p
                break
        if hit is None:
            hit = {'id': len(persons), 'first': o['first'], 'sur': o['sur'], 'marks': [], 'last': rec[k]['year']}
            persons.append(hit)
        hit['marks'].append(k)
        hit['last'] = rec[k]['year']
        pid[k] = hit['id']
    return rec, pid, persons


def name_mentions(text):
    """All (first_key, surname_key) persons named in a text, with character offsets."""
    out = []
    for mm in re.finditer(NAMEPAT, text):
        r = split_name(mm.group(1) + ' ' + mm.group(2))
        if r:
            out.append((r[0], r[1], mm.start()))
    return out


def groups(rec, pid, persons):
    """G1 same person (lists of marks), G2 surname families (lists of persons), G3 documented-kin
    pairs, G4 partner pairs (named-in-entry), G4b same-day pairs.  Pairs are sorted tuples of mark ids."""
    G1 = [p['marks'] for p in persons if len(p['marks']) > 1]
    bys = {}
    for p in persons:
        bys.setdefault(p['sur'], []).append(p)
    G2 = [v for v in bys.values() if len(v) > 1]
    G3 = set()
    for fam in G2:
        for a in fam:
            for b in fam:
                if a['id'] >= b['id']:
                    continue
                for ma in a['marks']:
                    for mb in b['marks']:
                        for x, y in ((ma, b), (mb, a)):
                            low = surname_key_text(rec[x]['text'].lower())
                            pos = [mm.start() for mm in re.finditer(re.escape(y['sur'][:5]), low)]
                            kin = [mm.start() for mm in KIN.finditer(rec[x]['text'])]
                            if any(abs(i - j) <= 80 for i in pos for j in kin):
                                G3.add(tuple(sorted((ma, mb), key=int)))
    G4, G4b = set(), set()
    pers_by_name = {}
    for p in persons:
        pers_by_name.setdefault((p['first'], p['sur']), []).append(p)
    for x in rec:
        if x not in pid:
            continue
        px = persons[pid[x]]
        for f, s, _ in name_mentions(rec[x]['text']):
            if s == px['sur']:
                continue
            for q in pers_by_name.get((f, s), []):
                for y in q['marks']:
                    if y != x and abs(rec[x]['year'] - rec[y]['year']) <= 10:
                        G4.add(tuple(sorted((x, y), key=int)))
    months = re.compile(r'January|February|March|April|May|June|July|August|September|October|November|December')
    ks = sorted(rec, key=int)
    for i, x in enumerate(ks):
        for y in ks[i + 1:]:
            dx, dy = rec[x]['date_text'], rec[y]['date_text']
            if dx and dx == dy and re.search(r'\d{1,2}(st|nd|rd|th)?\s*(of\s+)?(' + months.pattern + r')|(' + months.pattern + r')\s+\d{1,2}(st|nd|rd|th)?\b', dx):
                if pid.get(x) is None or pid.get(y) is None or persons[pid[x]]['sur'] != persons[pid[y]]['sur']:
                    G4b.add((x, y))
    return G1, G2, sorted(G3, key=lambda t: (int(t[0]), int(t[1]))), sorted(G4, key=lambda t: (int(t[0]), int(t[1]))), sorted(G4b)
