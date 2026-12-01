import json,re,collections
cats=json.load(open('pipeline/categories.json'))
byid={c['id']:c for c in cats}
kids=collections.defaultdict(list)
for c in cats:
    if c['parentId']: kids[c['parentId']].append(c)
def dept_of(c):
    while c['parentId']: c=byid[c['parentId']]
    return c['slug']
STOP={'and','the','of','for','with','a','an','in','on','to','by','&','-','set','kit','new','pack'}
def sing(w):
    if len(w)>4 and w.endswith('ies'): return w[:-3]+'y'
    if len(w)>4 and re.search(r'(sses|shes|ches|xes)$',w): return w[:-2]
    if len(w)>3 and w.endswith('s') and not w.endswith('ss'): return w[:-1]
    return w
def toks(s):
    s=s.lower().replace("’","'").replace("women's",'womens').replace("men's",'mens').replace("kids'",'kids').replace("kid's",'kids')
    s=re.sub(r'(short|long)[- ]sleeved?','sleeve',s)
    s=re.sub(r'[^a-z0-9 ]+',' ',s)
    return {sing(w) for w in s.split() if w not in STOP}
GENERIC=re.compile(r"^(accessories|replacement parts|men's|women's|kids'|other|more)$",re.I)
terms=[]
for c in cats:
    if not c['active'] or c['depth']==0 or GENERIC.match(c['name']): continue
    for t in [c['name']]+c.get('synonyms',[]):
        tk=toks(t)
        if not tk: continue
        terms.append((frozenset(tk),c,t==c['name']))
dept_cache={}
def dept(c):
    if c['id'] not in dept_cache: dept_cache[c['id']]=dept_of(c)
    return dept_cache[c['id']]
raw=json.load(open('work/raw.json'))
byslug={c['slug']:c for c in cats}
import re as _re

SHOE_HOSTS={'www.feature.com', 'www.shopnicekicks.com', 'www.hanon-shop.com', 'www.afew-store.com', 'www.wellgosh.com', 'www.allikestore.com', 'www.overkillshop.com', 'www.titolo.ch', 'www.patta.nl', 'www.consortium.co.uk', 'www.sevenstore.com', 'www.urbanindustry.co.uk','cncpts.com','extrabutterny.com','undefeated.com','www.dtlr.com','www.jimmyjazz.com','www.socialstatuspgh.com','www.a-ma-maniere.com','www.notre-shop.com','sneakerpolitics.com','www.atmosusa.com','www.packershoes.com','www.onenessboutique.com','www.lapstoneandhammer.com','wishatl.com','www.baitme.com','www.xhibition.co','www.unknwn.com','www.shoepalace.com','kith.com','bdgastore.com','thursdayboots.com','olukai.com','kizik.com','xeroshoes.com','www.oofos.com','www.allbirds.com','www.evo.com'}
SHOE_PT=_re.compile(r'sneaker|shoe|footwear|running|basketball|retro|lifestyle|boot|sandal|slide|loafer|clog|mule|heel|slipper|flats|cleat|trainer',_re.I)
RUN=_re.compile(r'running|\brun\b|runner|pegasus|vomero|invincible|structure|zoomx|alphafly|vaporfly|streakfly|infinity|1080|880|fresh foam|fuelcell|\brebel\b|sc elite|kayano|nimbus|novablast|cumulus|superblast|megablast|clifton|bondi|\bmach\b|speedgoat|\bghost\b|glycerin|adrenaline|endorphin|kinvara|\btriumph\b|cloudmonster|cloudsurfer|ultraboost|adizero|\bboston\b|evo sl|wave rider|deviate|velocity nitro|magnify|gel-?\d|tree runner|dasher|wool runner',_re.I)
BASK=_re.compile(r'basketball|lebron|\bkd ?\d|giannis|\bcurry\b|sabrina|\bja ?\d|harden|\bdame\b|\bluka\b|tatum|zion|\bgt cut\b|\bgt jump\b|anthony edwards|\bae ?1\b',_re.I)
def gender(t,tags):
    T=(t+' '+' '.join(tags or [])).lower()
    if _re.search(r"\b(gs|ps|td|grade school|pre-?school|toddler|kids'?|youth|big kids|little kids|infant)\b",T): return 'kids'
    if _re.search(r"\b(women'?s?|wmns|womens)\b",T): return 'womens'
    if _re.search(r"\b(men'?s?|mens)\b",T): return 'mens'
    return None
def shoe_slug(host,pt,t,tags):
    T=(t+' '+pt).lower()
    if not (SHOE_PT.search(pt) or host in ('kizik.com','xeroshoes.com','www.oofos.com') or (host in ('www.allbirds.com','olukai.com','thursdayboots.com') and _re.search(r'shoe|boot|sandal|slide|sneaker|runner|loafer|slipper|flip|chukka|oxford|derby|mule|clog|lounger|dasher|cruiser|tree|wool|piper',T))):
        return None
    if _re.search(r'\bsock|lace kit|shoelace|insole|cleaner|protector|keychain|cap\b|hat\b|tee\b|shirt|hoodie|short\b|jacket',T): return None
    g=gender(t,tags)
    def gs(base):
        return base+'-'+g+'-'+base.split('-')[-2]+'-'+base.split('-')[-1] if False else base
    if _re.search(r'golf',T): return 'athletic-shoes-golf-shoes'
    if _re.search(r'\btennis\b|pickleball',T): return 'tennis-shoes'
    if _re.search(r'trail',T) and RUN.search(T): return 'trail-running-shoes'
    if 'running' in pt.lower() or RUN.search(T):
        return {'mens':'athletic-shoes-running-shoes-mens-running-shoes','womens':'athletic-shoes-running-shoes-womens-running-shoes','kids':'athletic-shoes-running-shoes-kids-running-shoes'}.get(g,'athletic-shoes-running-shoes')
    if 'basketball' in pt.lower() or BASK.search(T): return 'athletic-shoes-basketball-shoes'
    if _re.search(r'metcon|training|trainer\b|cross-?train',T): return 'training-shoes'
    if _re.search(r'\bsb\b|skate',T): return 'skate-shoes'
    if _re.search(r'hik',T): return {'mens':'boots-hiking-boots-mens-hiking-boots','womens':'boots-hiking-boots-womens-hiking-boots'}.get(g,'boots-hiking-boots')
    if _re.search(r'slipper|moccasin',T): return 'slippers'
    if _re.search(r'\bslide',T): return 'slides'
    if _re.search(r'sandal|flip|thong',T): return 'sandals'
    if _re.search(r'clog|mule',T): return 'clogs'
    if _re.search(r'loafer|penny',T): return 'loafers'
    if _re.search(r'\bheel|pump\b',T): return 'heels'
    if _re.search(r'\bflat\b|ballet',T): return 'flats'
    if _re.search(r'boot',T):
        if _re.search(r'work|steel|safety',T): return 'work-boots'
        if _re.search(r'rain',T): return 'rain-boots'
        if _re.search(r'winter|snow|insulated',T): return 'winter-boots'
        if _re.search(r'chelsea|captain|dress|chukka|president',T): return 'dress-boots'
        return 'boots'
    if _re.search(r'oxford|derby|dress shoe|brogue',T): return 'dress-shoes'
    if _re.search(r'walk',T): return 'walking-shoes'
    if _re.search(r'slip-?on|lounger|kizik',T) or host=='kizik.com': return 'slip-ons'
    if host=='www.oofos.com': return 'sandals'
    return 'sneakers'

def fallback(host,pt,t):
    T=t.lower(); P=pt.lower()
    if host=='www.allbirds.com' and P in ('shoes',''):
        if _re.search(r'runner|dasher|trail', T): return 'running-shoes'
        if _re.search(r'lounger|slip|breezer', T): return 'slip-ons'
        if _re.search(r'sock', T): return None
        return 'sneakers'
    if host=='hyperice.com': return 'massage-devices'
    if host=='www.awaytravel.com':
        if 'duffel' in T: return 'duffel-bags'
        if 'backpack' in T: return 'backpacks'
        if P=='luggage' or _re.search(r'carry-on|checked|trunk|suitcase', T): return 'suitcases'
        return 'travel-accessories'
    if host=='www.nomadgoods.com' and 'band' in P: return 'smartwatches-accessories'
    if host in ('www.chemicalguys.com','www.adamspolishes.com'): return 'car-cleaning-products'
    if host=='www.calpaktravel.com': return 'suitcases' if _re.search(r'carry-on|luggage|suitcase|checked',T) else 'travel-accessories'
    if host=='kyliecosmetics.com': return 'lipstick' if _re.search(r'lip',T) else None
    if host=='www.cotopaxi.com' and P=='equipment': return 'backpacks' if _re.search(r'pack|bag', T) else 'travel-accessories'
    if host=='www.radpowerbikes.com': return 'bike-parts' if 'part' in P else 'cycling-accessories'
    if host=='www.ooni.com': return 'pizza-ovens-accessories'
    if host=='www.wenproducts.com':
        if 'hydraulic' in T: return 'hydraulics-and-pneumatics'
        if 'log splitter' in T: return 'log-splitters'
        if 'generator' in T: return 'generators'
        if 'pressure washer' in T: return 'pressure-washers'
    if host=='www.melissaanddoug.com' and _re.search(r'sticker|activity|craft|color', P): return 'arts-and-crafts-kits'
    return None

PTRULES=[(r'^surfboards?$','surfboards'),(r'snowboards?$','all-mountain-snowboards'),(r'earrings?','earrings'),(r'necklaces?','necklaces'),(r'bracelets?|anklets?','bracelets'),(r'^rings?$','rings'),
 (r'\bdies\b|\bdie\b','cutting-dies'),(r'clear stamps?|stamp set','clear-stamps'),(r'stencils?','stencils'),(r'ink pad|ink cube','ink-pads'),(r'greeting cards?|cards$','greeting-cards'),(r'wallpaper','wallpaper'),
 (r'apron','aprons'),(r'baby bow|\bbows?\b','baby-hair-bows'),(r'one pieces?|bodysuit|romper','baby-bodysuits'),(r'footie|sleeper|pajama','baby-pajamas'),(r'swaddle|sleep bag|sleep sack','swaddles-sleep-sacks'),
 (r'^hood$|hoodie','hoodies'),(r'strapback|snapback|^fitted$|trucker','hats'),(r'^amplifiers?$','guitar-amplifiers'),(r'table lamp','table-lamps'),(r'floor lamp','floor-lamps'),(r'pendant|chandelier','pendant-lights'),(r'sconce','wall-sconces'),
 (r'^crochet$','crochet-kits'),(r'^knitting$','knitting-kits'),(r'marketplace pattern|gift|e-?card|digital pattern|^pattern',None),(r'sports? bras?|\bbras?\b|bralette','sports-bras'),
 (r'brushless quad|whoop|tiny ?whoop|bnf|\brtf\b','fpv-drones'),(r'propeller|\bprops?\b','propellers'),(r'\bframe\b','fpv-frames'),(r'\bmotors?\b','drone-motors'),
 (r'flight controller|\baio\b','flight-controllers'),(r'goggles?','fpv-goggles'),(r'lipo|\bbatter(y|ies)\b.*(fpv|drone|quad)|(fpv|drone).*batter','drone-batteries'),
 (r'(dji|nd|cpl|uv|mist|variable).*filter|filter kit|lens filter','lens-filters'),(r'cages? ?(&|and)? ?rigs?|camera cage','camera-cages-rigs'),(r'led panel','led-panel-lights'),(r'continuous light|video light|cob light|rgb light','continuous-lights'),
 (r'^telescopes?$','telescopes'),(r'^binoculars?$','binoculars'),(r'eyepiece','eyepieces'),(r'telescope mount|\bmounts?\b.*(goto|equatorial)','telescope-mounts'),
 (r'skeins?|\byarn\b','yarn'),(r'crochet kit|crochet.*kit','crochet-kits'),(r'knit.*kit|^kits$','knitting-kits'),(r'needles?','knitting-needles'),(r'crochet hook','crochet-hooks'),
 (r'bar soap','bar-soap'),(r'deodorant','deodorant'),(r'beard oil','beard-oil'),(r'beard balm','beard-balm'),(r'beard wash','beard-wash'),(r'shav(e|ing) cream|shave gel','shaving-cream'),(r'body wash','body-wash'),
 (r'pomade','pomade'),(r'\bclay\b','hair-clay'),(r'(texture|texturi[sz]ing|styling|volume|hair) powder','texture-powder'),(r'sea salt|salt spray','sea-salt-spray'),
 (r'\bwax\b','hair-wax'),(r'\bpaste\b|fiber','hair-paste'),(r'grooming tonic|hair tonic|pre-?styler','grooming-tonic'),(r'dry shampoo','dry-shampoo'),(r'\bcombs?\b','combs-brushes'),
 (r'hoodie','hoodies'),(r'sweatpant|jogger','joggers'),(r'legging','leggings'),(r'pullover|sweatshirt|crewneck|fleece','sweatshirts'),(r'polo','polo-shirts'),(r'henley','henleys'),(r'flannel','flannel-shirts'),
 (r'overshirt|shirt jacket|shacket','overshirts'),(r'button[- ]?(up|down)|woven|oxford','button-down-shirts'),(r'long sleeve','long-sleeve-shirts'),(r'\btanks?\b','tank-tops'),
 (r'\btees?\b|t-shirt|short sleeve','t-shirts'),(r'\bknits?\b|sweater|cardigan','sweaters'),(r'\bjeans?\b|denim','jeans'),(r'chino','chinos'),(r'swim|boardshort|trunks','swim-trunks'),
 (r'shorts?\b','shorts'),(r'\bpants?\b|trouser|bottoms','pants'),(r'\bvests?\b','vests'),(r'jacket|outerwear|coat|parka|anorak','jackets'),(r'beanie','beanies'),(r'\bhats?\b|\bcaps?\b|snapback|trucker','hats'),
 (r'\bsocks?\b','socks'),(r'\btote','tote-bags'),(r'keychain|key ?ring','keychains'),(r'wallet','wallets'),(r'\bbelts?\b','belts'),(r'sunglass|\bglasses\b','sunglasses'),(r'bandana','bandanas'),
 (r'fender','bike-fenders'),(r'basket','bike-baskets'),(r'(e-?bike|bike).*batter|batter.*(e-?bike)','e-bike-batteries'),(r'\block\b','bike-locks'),(r'\blights?\b','bike-lights'),(r'\bracks?\b','bike-racks'),(r'helmet','bike-helmets')]
WOMEN={'tank-tops':'womens-tank-tops','sweatshirts':'womens-sweatshirts','pants':'womens-pants'}
BIKE_HOSTS={'lectricebikes.com','www.aventon.com','super73.com','prioritybicycles.com','www.radpowerbikes.com'}
def ptmap(host,pt,t):
    P=(pt or '').lower(); T=t.lower(); both=P+' | '+T
    for rx,slug in PTRULES:
        if re.search(rx,P) or (slug and slug.startswith(('bike-','e-bike')) and host in BIKE_HOSTS and re.search(rx,T)) or (rx in (r'pomade',r'\bclay\b',r'(texture|texturi[sz]ing|styling|volume|hair) powder',r'sea salt|salt spray',r'\bwax\b',r'\bpaste\b|fiber',r'grooming tonic|hair tonic|pre-?styler',r'dry shampoo') and host in HAIR_HOSTS and re.search(rx,T) and not APPAREL_T.search(T)):
            if slug is None: return None
            if slug in WOMEN and re.search(r"women|ladies|\bw's\b",both): slug=WOMEN[slug]
            if slug.startswith('bike-') and host not in BIKE_HOSTS: continue
            if slug in ('yarn','crochet-kits','knitting-kits','knitting-needles','crochet-hooks') and host not in ('www.lionbrand.com','www.weareknitters.com','hobbii.com','www.purlsoho.com'): continue
            if slug in ('baby-hair-bows','baby-bodysuits','baby-pajamas','swaddles-sleep-sacks') and host not in ('kytebaby.com','sollybaby.com','meetlalo.com','copperpearl.com','poshpeanut.com','www.kickeepants.com','www.hatch.co'): continue
            if slug in ('cutting-dies','clear-stamps','stencils','ink-pads') and host not in ('altenew.com','www.lawnfawn.com','www.spellbinderspaperarts.com'): continue
            if slug in HAIR_SLUGS and host not in HAIR_HOSTS and slug not in ('beard-oil','beard-balm','beard-wash','shaving-cream','dry-shampoo'): continue
            if slug in ('fpv-frames','drone-motors','propellers','flight-controllers','fpv-goggles','drone-batteries','fpv-drones') and host!='betafpv.com': continue
            return slug if slug in byslug else None
    if host in BIKE_HOSTS and re.search(r'accessor|component|part',P): return 'bike-parts'
    if re.search(r'^accessories$',P) and 'celestron' in host: return 'telescope-accessories'
    return None
HAIR_HOSTS={'www.hanzdefuko.com','layrite.com','suavecito.com','reuzel.com','byvilain.com','www.igkhair.com','theouai.com','patternbeauty.com','www.verbproducts.com','www.olaplex.com','www.beardbrand.com'}
APPAREL_T=re.compile(r'hoodie|sweat|\bhat\b|\btee\b|shirt|\bcap\b|jacket|beanie|\bsocks?\b|shorts?\b|pants?\b|jogger|crewneck|bandana|tote|\bbag\b|candle|mug|sticker|poster|towel|apron',re.I)
HAIR_SLUGS={'pomade','hair-clay','texture-powder','sea-salt-spray','hair-wax','hair-paste','grooming-tonic','dry-shampoo','combs-brushes','beard-oil','beard-balm','beard-wash','shaving-cream'}
BLOCK={'starters','refrigerators-replacement-parts','hair-color','blouses','iphones','smartphones','android-phones','samsung-galaxy-phones','steering-parts'}
mapcfg=json.load(open('pipeline/brands.json'))
out=[];miss=collections.Counter()
for p in raw:
    host=p['origin'].replace('https://','')
    b=mapcfg.get(host)
    if not b: continue
    title=p['t']
    if re.search(r'\b(used|demo|blem|refurbished|seconds)\b',title,re.I) and '- ' in title: continue
    if host in SHOE_HOSTS:
        ss=shoe_slug(host,p.get('pt') or '',title,p.get('tags'))
        if ss and ss in byslug:
            out.append({'p':p,'brand':(b['name'] or p['v'] or '').strip(),'cat':ss,'dept':dept(byslug[ss]),'score':50}); continue
    titletok=toks(title)
    text=titletok|toks(p.get('pt') or '')
    tagtext=toks(' '.join(p.get('tags') or [])[:300])
    best=None
    for tk,c,isname in terms:
        if dept(c) not in b['depts']: continue
        head=sing(re.sub(r'[^a-z0-9 ]+',' ',c['name'].lower()).split()[-1]) if c['name'] else ''
        if c['slug'] in BLOCK: continue
        if tk<=text: s=len(tk)*10+c['depth']*2+(3 if c['childCount']==0 else 0)+(1 if isname else 0)+(4 if head in titletok else -6)
        elif tk<=(text|tagtext): s=len(tk)*6+c['depth']*2+(3 if c['childCount']==0 else 0)
        else: continue
        if not best or s>best[0]: best=(s,c)
    if ' + ' in title and re.search(r'binding',title,re.I):
        slug='snowboard-packages' if re.search(r'snowboard',title,re.I) else 'ski-packages'
        cc=next((c for c in cats if c['slug']==slug),None)
        if cc: best=(40,cc)
    if not best or best[0]<16:
        fb=fallback(host,p.get('pt') or '',title)
        if fb:
            cc=byslug.get(fb)
            if cc: best=(20,cc)
    if not best or best[0]<16:
        pm=ptmap(host,p.get('pt') or '',title)
        if pm: best=(18,byslug[pm])
    if not best or best[0]<16:
        miss[(host,p.get('pt'))]+=1; continue
    if host in HAIR_HOSTS and not APPAREL_T.search(title):
        pm=ptmap(host,'',title)
        if pm and pm in HAIR_SLUGS: best=(30,byslug[pm])
    out.append({'p':p,'brand':b['name'] or p['v'],'cat':best[1]['slug'],'dept':dept(best[1]),'score':best[0]})
json.dump(out,open('work/mapped.json','w'))
c=collections.Counter(x['cat'] for x in out)
print('mapped',len(out),'categories',len(c))
print(c.most_common(20))
print(miss.most_common(25))
