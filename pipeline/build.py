import json,re,collections,hashlib
m=json.load(open('work/mapped.json'))
PULLED=json.load(open('work/pulled.json'))
# Extra rules for product types the general mapper missed (each needs a clear product word in the title).
import re as _re
_EXTRA=[(r'avalanche (beacon|transceiver)|barryvox|bca tracker|\bbeacon\b.*(mammut|bca|ortovox|pieps)','avalanche-beacons'),
 (r'rescue package|avalanche (safety )?(kit|package)','avalanche-and-winter-safety'),(r'avalanche probe','avalanche-probes'),(r'avalanche shovel','avalanche-shovels'),
 (r'^(?!.*\b(nba|lakers|celtics|knicks|warriors|bulls|heat)\b).*(soccer|futbol|\bfc\b|stadium|national team|replica).*jers[e]?y','soccer-jerseys'),(r'soccer ball|futbol','soccer-balls'),
 (r'^(?!.*\b(baby|kids|toddler|infant)\b).*(\bcoverall|work (shirt|pant|jacket)|\bbib overall|carpenter pant|double knee|workwear)','workwear'),
 (r'\bsnowshoes?\b','snowshoes'),(r'\bsled\b(?! harness| spares)','sleds')]
_used={(x['p']['origin'],x['p']['h']) for x in m}
for _x in json.load(open('work/raw.json')):
    if (_x['origin'],_x['h']) in _used or not _x.get('img'): continue
    _t=(_x['t']+' '+(_x.get('pt') or '')).lower()
    if 'used' in _x['t'].lower().split(' - ')[-1:][0] and 'used' in _x['t'].lower(): continue
    for _rx,_cat in _EXTRA:
        if _re.search(_rx,_t): m.append({'cat':_cat,'p':_x,'score':20,'brand':(_x.get('v') or '').strip() or 'Unknown'}); break
cats={c['slug']:c for c in json.load(open('pipeline/categories.json'))}
OLD={'replacement-parts-2':'tools','product-accessories':'electronics','hobbies':'gaming','electronics-and-computing':'electronics','skiing-snowboarding-and-winter-sports':'ski-snowboard','outdoor-camping-and-hiking':'outdoor','cycling-and-personal-transportation':'outdoor','sports-and-recreation':'fitness','clothing-fashion-and-accessories':'clothing','shoes-and-footwear':'shoes','home-furniture-and-interior-design':'home-kitchen','kitchen-appliances-and-dining':'home-kitchen','tools-construction-and-hardware':'tools','automotive-motorcycle-and-vehicle-parts':'automotive','garden-lawn-and-outdoor-living':'tools','pets-and-animal-supplies':'home-kitchen','toys-games-and-collectibles':'gaming','beauty-grooming-and-personal-care':'home-kitchen','office-school-and-commercial-products':'electronics','music-art-and-creative-hobbies':'electronics','travel-luggage-and-everyday-carry':'outdoor','health-mobility-and-accessibility':'fitness','agriculture-industrial-and-specialty-equipment':'tools'}
SRC={'www.evo.com':('evo','retailer'),'www.shoepalace.com':('Shoe Palace','retailer'),'kith.com':('Kith','retailer'),'bdgastore.com':('Bodega','retailer')}
def stem(t):
    t=re.split(r' \| | — ', t)[0]
    t=re.sub(r' in [A-Z][\w /&\'-]+$','',t)
    t=re.sub(r' - (?!Men|Women|Kid)[^-]+$','',t)  # drop trailing colourway
    t=re.sub(r'\s*\([^)]*\)\s*$','',t)
    return t.strip()
def clean_model(t,brand):
    t=stem(t)
    t=re.sub(r'^(Men\'s|Women\'s|Kids\'|Unisex)\s+','',t)
    t=re.sub(r'^'+re.escape(brand)+r'\s+','',t,flags=re.I)
    t=t.strip(' -')
    if sum(c.isupper() for c in t) > 0.7*max(1,sum(c.isalpha() for c in t)):
        # SHOUTY RETAILER TITLES → Title Case, keeping codes like "1080v14", "GT-2000", "OG", "SP" intact
        keep={'OG','SP','SE','PRM','QS','LX','GTX','GS','PS','TD','NRG','ACG','SB','EVO','II','III','IV','XL','4D','GT','MID','LOW','HIGH'}
        def fix(w):
            core=w.strip('"()')
            if core.upper() in keep or any(ch.isdigit() for ch in core): return w.upper() if core.upper() in keep else w
            return w.capitalize() if w.isupper() else w
        t=' '.join(fix(w) for w in t.split())
        t=t.replace(' Mid',' Mid').replace(' Low',' Low').replace(' High',' High')
    return t
BRANDFIX={'NIKE':'Nike','NEWBALANCE':'New Balance','NEW BALANCE':'New Balance','ADIDAS':'adidas','ON RUNNING':'On','ON':'On','SALOMON':'Salomon','PUMA':'PUMA','JORDAN':'Jordan','CONVERSE':'Converse','VANS':'Vans','REEBOK':'Reebok','SAUCONY':'Saucony','BROOKS':'Brooks','CROCS':'Crocs','UGG':'UGG','TIMBERLAND':'Timberland','CLARKS':'Clarks','BIRKENSTOCK':'Birkenstock','DR. MARTENS':'Dr. Martens','HOKA ONE ONE':'HOKA','MIZUNO':'Mizuno','UNDER ARMOUR':'Under Armour','NIKE SB':'Nike SB','AIR JORDAN':'Jordan','JORDAN BRAND':'Jordan','NIKE JORDAN':'Jordan','LACOSTE':'Lacoste','FILA':'FILA'}
def fixbrand(x):
    x=x.strip()
    if x.upper() in BRANDFIX: return BRANDFIX[x.upper()]
    if x.isupper() and len(x)>4 and x not in ('ASICS','HOKA','UGG','PUMA','FILA','KEEN','YETI'): return x.title()
    return x
import sys; sys.path.insert(0,'pipeline')
from deepen import place
BYID={c['id']:c for c in cats.values()}
KIDS_OF=collections.defaultdict(list)
for c in cats.values(): KIDS_OF[c.get('parentId')].append(c)
extra={}
items=collections.defaultdict(list)
seen=set()
for x in sorted(m,key=lambda x:-x['score']):
    p=x['p']; brand=fixbrand(x['brand'])
    host=p['origin'].replace('https://','')
    model=clean_model(p['t'],brand)
    key=(brand.lower(),re.sub(r'\W+','',model.lower()))
    if not model: continue
    slugs=place(x['cat'],p,cats,KIDS_OF,BYID)
    if key in seen:
        extra[key].update(slugs); continue
    seen.add(key); extra[key]=set(slugs); x['_key']=key
    items[slugs[0]].append((x,brand,model,host))
out=[];per=collections.Counter()
for cat,lst in items.items():
    # brand diversity first
    lst.sort(key=lambda r:(per[(cat,r[1])],-r[0]['score']))
    chosen=[];bc=collections.Counter()
    _c=cats[cat]
    while _c['parentId']: _c=BYID[_c['parentId']]
    d0=_c['slug']
    for r in lst:
        cap=10**9
        if len(chosen)>=cap: break
        pass
        bc[r[1]]+=1; chosen.append(r)
    for x,brand,model,host in chosen:
        p=x['p']
        cat0=cats[cat]; d=cat0
        while d['parentId']: d=BYID[d['parentId']]
        yr=re.search(r'\b(202[3-7])\b',p['t'])
        src,st=SRC.get(host,(brand,'manufacturer'))
        opts={}
        for o in p.get('opts') or []:
            n=o['n'].strip().lower()
            if n in ('title','default title') or not o['v'] or o['v']==['Default Title']: continue
            opts[n]=o['v'][:8]
        pid=re.sub(r'[^a-z0-9]+','-',(brand+' '+model+(' '+yr.group(1) if yr and yr.group(1) not in model else '')).lower()).strip('-')[:70]
        bc_=p.get('bc') or ''
        rec={'i':pid,'c':OLD[d['slug']],'s':[cat]+sorted(extra[x['_key']]-{cat}),'b':brand,'m':model,'p':round(p['cmp'] if p.get('cmp') and p['cmp']>p['price'] else p['price'],2),
             'img':p['img'][:2],'src':src,'st':st}
        rec['u']=p['origin']+'/products/'+p['h']
        if p.get('cmp') and p['cmp']>p['price']*1.01: rec['q']=round(p['price'],2)
        rec['d']=PULLED.get(p['origin'].replace('https://',''),'2026-11-29')
        if yr: rec['y']=yr.group(1)
        if opts: rec['o']=opts
        if re.fullmatch(r'\d{12,14}',bc_): rec['g']=bc_
        if p.get('sku'): rec['k']=str(p['sku'])[:40]
        out.append(rec)
ids=collections.Counter(r['i'] for r in out)
seen_id=collections.Counter()
for r in out:
    if ids[r['i']]>1:
        seen_id[r['i']]+=1; r['i']=r['i'][:60]+'-'+str(seen_id[r['i']])
json.dump(out,open('work/catalog-extra.json','w'),separators=(',',':'))
import os
print(len(out),'products in',len({r['s'][0] for r in out}),'categories; bytes',os.path.getsize('work/catalog-extra.json'))
print(collections.Counter(r['b'] for r in out).most_common(30))
