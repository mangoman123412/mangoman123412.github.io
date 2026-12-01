"""Move each product to the most specific category it really belongs to."""
import re,collections
KIDS=re.compile(r"\b(kids?|kid's|youth|toddlers?|boys?|boy's|girls?|girl's|infants?|baby|babies|junior|juniors|jr|children|child|childrens|children's|grade ?school|pre-?school|little ?kids?|big ?kids?)\b|\((gs|ps|td)\)|\b(gs|ps|td)$")
WOMEN=re.compile(r"\b(women'?s?|womens|wmns|wmn|ladies|lady|w's|female)\b")
MEN=re.compile(r"\b(men'?s?|mens|m's|male)\b")
UNI=re.compile(r"\bunisex\b")
def genders(p):
    t=(p.get('t') or '').lower().replace('’',"'")
    h=(p.get('h') or '').lower().replace('-',' ')
    for src in (t, h, ' '.join(x.lower() for x in (p.get('tags') or []) if 'gender' in x.lower() or len(x)<14)+' '+(p.get('pt') or '').lower()):
        g=set()
        if KIDS.search(src): g.add('k')
        if WOMEN.search(src): g.add('w')
        if MEN.search(src): g.add('m')
        if UNI.search(src) and not g: g|={'m','w'}
        if g: return g
    return set()
def sing(w):
    if w.endswith('ies') and len(w)>4: return w[:-3]+'y'
    if w.endswith(('ches','shes','sses','xes')): return w[:-2]
    if w.endswith('s') and not w.endswith('ss') and len(w)>3: return w[:-1]
    return w
STOP={'and','&','the','of','for','with','a','other'}
def toks(s): return [sing(w) for w in re.findall(r"[a-z0-9]+",s.lower().replace("'s",'').replace("'",'')) if w not in STOP]
ACC={'line','spool','blade','bag','case','cover','strap','mount','filter','belt','cable','adapter','charger','battery','bit','bits','head','pad','stand','holder','hose','nozzle','grip','sleeve','skin','protector','brush','attachment','clip','tip','cap','lid','liner','insole','lace','tube','cartridge','refill','wand','bracket','harness','leash','remote','tray','basket','screen','glass','wrap','string','pick','pedal','pick','stick','knob'}
PARTS=re.compile(r"\b(replacement|spare|repair kit|part|parts|rebuild kit|gasket|o-ring)\b")
def head_core(title):
    t=re.split(r"\s*(?:\bwith\b|\bw/|\bfor\b|:|,|\(|\||\+)\s*|\s+[-–—]\s+|\s+and\s+(?=\d)",title.lower(),1)[0]
    w=toks(t); return w[-1] if w else ''
def deepen(slug,p,cats,kids_of,g=None):
    """Return the list of the most specific slugs for product p starting from slug."""
    g=genders(p) if g is None else g
    text=' '.join([p.get('t') or '',p.get('pt') or '',' '.join(t for t in (p.get('tags') or []) if '::' not in t and '=>' not in t)])
    tt=set(toks(text)); cur=[slug]
    for _ in range(4):
        nxt=[]
        for s in cur:
            ch=kids_of.get(cats[s]['id'],[])
            if not ch: nxt.append(s); continue
            names={c['name'].lower():c for c in ch}
            gender=[c for c in ch if re.match(r"(men's|women's|kids')\s",c['name'].lower())]
            if gender:
                pick=[c['slug'] for c in gender if (c['name'].lower().startswith("men's") and 'm' in g) or (c['name'].lower().startswith("women's") and 'w' in g) or (c['name'].lower().startswith("kids'") and 'k' in g)]
                if 'k' in g: pick=[c['slug'] for c in gender if c['name'].lower().startswith("kids'")] or pick
                nxt += pick or [s]; continue
            acc=names.get('accessories'); rep=next((c for n,c in names.items() if n=='replacement parts' or n.endswith(' parts')),None)
            acc=acc or next((c for n,c in names.items() if n.endswith(' accessories')),None)
            hc=effective_head(p.get('t') or '')[0]; parent_head=toks(cats[s]['name'])[-1:] or ['']
            if rep and PARTS.search((p.get('t') or '').lower()): nxt.append(rep['slug']); continue
            if acc and hc in ACC and hc not in toks(cats[s]['name']) and not cats[s]['name'].lower().endswith('accessories'): nxt.append(acc['slug']); continue
            best=None;bs=0
            for c in ch:
                if c in (acc,rep): continue
                ct=[w for w in toks(c['name']) if w not in ('men','women','kid')]
                if ct and all(w in tt for w in ct) and (len(ct)>=2 or ct[-1]==hc):
                    sc=len(ct)+(2 if ct[-1]==hc else 0)
                    if sc>bs: best,bs=c,sc
            nxt.append(best['slug'] if best else s)
        nxt=list(dict.fromkeys(nxt))
        if nxt==cur: break
        cur=nxt
    return cur

def package(p):
    t=(p.get('t') or '').lower()
    if ' + ' in t and 'binding' in t:
        return 'snowboard-packages' if 'snowboard' in t else 'ski-packages'
    return None

AMBIG={'starter','plate','wheel','wedge','ramp','mirror','suit','driver','conditioner','mask','pad','tool','care','box','play','food','control','shoe','glove','bowl','canvas','runner','trainer','jersey','grill','slipper','set','kit','scale','scraper','cover','base','head','stand','light','monitor','mouse','key','board','cutter','chip','bar','oven','stick','iron','wood','club','ball','hub','bag','case','strap','frame','fork','bell','chain','tube','line','bit'}
PET=re.compile(r'\b(dog|dogs|cat|cats|pet|pets|puppy|kitten)\b')
APPAREL={'hat','shirt','tee','hoodie','sweatshirt','beanie','sock','jacket','crewneck','sweater','pant','jogger','short'}
DIRECT={'cooler':'camping-coolers','tumbler':'water-bottles','bottle':'water-bottles'}
GROUP={'set','kit','pack','bundle','combo','piece','pc','pk','collection','duo','trio','2pack','3pack'}
_IDX=None
def _index(cats,byid):
    global _IDX
    if _IDX is None:
        _IDX=collections.defaultdict(list)
        for c in cats.values():
            n=c['name'].lower()
            if n in ('accessories','replacement parts') or n.endswith(' parts') or n.startswith(('other ','more ',"men's ","women's ","kids' ")): continue
            t=[w for w in toks(c['name']) if w not in ('men','women','kid')]
            if t: _IDX[t[-1]].append((c,t))
    return _IDX
def dept(c,byid):
    while c.get('parentId'): c=byid[c['parentId']]
    return c['slug']
def path_toks(s,cats,byid):
    out=set();c=cats[s]
    while c: out|=set(toks(c['name'])); c=byid.get(c.get('parentId'))
    return out
def effective_head(title):
    core=toks(re.split(r"\s*(?:\bwith\b|\bw/|\bfor\b|:|,|\(|\||\+)\s*|\s+[-–—]\s+",title.lower(),1)[0])
    core=[w for w in core if not re.fullmatch(r'\d+[a-z]{0,3}',w)]
    while core and core[-1] in GROUP: core=core[:-1]
    return (core[-1] if core else ''), set(core)
def place(cat,p,cats,kids,byid):
    pk=package(p)
    if pk and pk in cats: return deepen(pk,p,cats,kids)
    h,core=effective_head(p.get('t') or '')
    if h in DIRECT and DIRECT[h] in cats and h not in path_toks(cat,cats,byid) and not re.search(r'replacement|spout|spray|secondary',(p.get('t') or '').lower()) and dept(cats[cat],byid)!=dept(cats[DIRECT[h]],byid) or False: return deepen(DIRECT[h],p,cats,kids)
    if h and h not in AMBIG and h not in path_toks(cat,cats,byid):
        best=None;bs=0;d0=dept(cats[cat],byid)
        for c,t in _index(cats,byid).get(h,[]):
            same=dept(c,byid)==d0
            if not same and PET.search((p.get('t') or '').lower()) and not c['slug'].startswith(('dog','cat','pet')): continue
            if not same and len(t)<2 and h not in APPAREL: continue
            if all(w in core for w in t):
                sc=len(t)*2+(3 if dept(c,byid)==d0 else 0)+(1 if c['childCount'] else 0)
                if sc>bs: best,bs=c,sc
        if best: cat=best['slug']
    return deepen(cat,p,cats,kids)

SHOE_TYPE=[(r"football cleat","football-cleats"),(r"\binsoles?\b","insoles"),(r'trail running shoe|trail runner',"trail-running-shoes"),(r'basketball shoe',"athletic-shoes-basketball-shoes"),
 (r'running shoe',"athletic-shoes-running-shoes"),(r'training shoe|trainer shoe',"training-shoes"),(r'golf shoe',"athletic-shoes-golf-shoes"),
 (r'skate shoe',"skate-shoes"),(r'tennis shoe',"tennis-shoes"),(r'walking shoe',"walking-shoes"),(r'hiking shoe',"hiking-shoes"),
 (r'soccer cleat|football boot|\bfg\b cleat',"soccer-cleats"),(r'lifestyle shoe',"sneakers"),(r'\bslippers?\b',"slippers"),(r'\bslides?\b(?! sandal)',"slides"),(r'\bclogs?\b',"clogs"),(r'\bloafers?\b',"loafers")]
_place=place
def place(cat,p,cats,kids,byid):
    if dept(cats[cat],byid)=='shoes-and-footwear' and not package(p):
        t=(p.get('t') or '').lower()
        for rx,s in SHOE_TYPE:
            if re.search(rx,t) and s in cats: return deepen(s,p,cats,kids)
    return _place(cat,p,cats,kids,byid)
