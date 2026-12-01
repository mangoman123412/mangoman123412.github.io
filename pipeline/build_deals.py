"""Real online sales from official stores: items whose store lists a lower price than its own compare-at price.
Input: raw.json (Shopify products.json pulls, 2026-11-29). Output: src/data/online-deals.json"""
import json,re,collections,statistics,sys
sys.path.insert(0,'pipeline')
from deepen import place
raw=json.load(open('work/raw.json')); mapped=json.load(open('work/mapped.json')); brands=json.load(open('pipeline/brands.json'))
cats={c['slug']:c for c in json.load(open('pipeline/categories.json'))}
BYID={c['id']:c for c in cats.values()}; KIDS=collections.defaultdict(list)
for c in cats.values(): KIDS[c.get('parentId')].append(c)
def dept(s):
    c=cats[s]
    while c.get('parentId'): c=BYID[c['parentId']]
    return c['slug']
NAMES={'www.evo.com':'evo','kith.com':'Kith','www.shoepalace.com':'Shoe Palace','bdgastore.com':'Bodega','www.donnerdeal.com':'Donner','www.wenproducts.com':'WEN'}
CHECKED=open('work/checked.txt').read().strip()  # earliest pull of the day (3:09 PM CST) — conservative
where={}
for x in mapped:
    where[(x['p']['origin'],x['p']['h'])]=place(x['cat'],x['p'],cats,KIDS,BYID)[0]
by=collections.defaultdict(list); allsale=collections.Counter(); vend=collections.Counter()
for x in raw:
    o=x['origin']; host=o.replace('https://','')
    vend[(host,x.get('v'))]+=1
    p,w=x.get('price'),x.get('cmp')
    if not p or not w or w<=p*1.02 or p<3 or not x.get('img'): continue
    allsale[host]+=1
    by[host].append(x)
out=[]
for host,items in by.items():
    name=NAMES.get(host) or (brands.get(host) or {}).get('name') or max(((v,n) for (h,v),n in vend.items() if h==host), key=lambda t:t[1])[0]
    seen=set(); deals=[]
    for x in sorted(items,key=lambda x:-(x['cmp']-x['price'])*min(1-x['price']/x['cmp'],0.6)):
        stem=re.sub(r'\s*[-–|(].*$','',x['t']).strip().lower()
        if stem in seen: continue
        seen.add(stem)
        c=where.get((x['origin'],x['h']))
        d={'t':x['t'].strip()[:110],'b':(x.get('v') or name).strip()[:40],'img':x['img'][0],'p':round(x['price'],2),'w':round(x['cmp'],2),'u':x['origin']+'/products/'+x['h']}
        if c: d['c']=c; d['d']=dept(c)
        deals.append(d)
        if len(deals)>=48: break
    pcts=[1-x['price']/x['cmp'] for x in items]
    depts=collections.Counter(d.get('d') for d in deals if d.get('d'))
    out.append({'id':re.sub(r'^www\.','',host).split('.')[0],'name':name,'url':'https://'+host,'host':host,
      'depts':[k for k,_ in depts.most_common()] or (brands.get(host) or {}).get('depts',[]),
      'onSale':allsale[host],'maxPct':round(max(pcts)*100),'medPct':round(statistics.median(pcts)*100),
      'checkedAt':CHECKED,'deals':deals})
out.sort(key=lambda s:-s['onSale'])
json.dump(out,open('data/online-deals.json','w'),separators=(',',':'))
import os
print(len(out),'stores',sum(len(s['deals']) for s in out),'deals',os.path.getsize('data/online-deals.json'),'bytes')
print(collections.Counter(re.sub(r'https://([^/]+)/.*',r'\1',d['img']) for s in out for d in s['deals']).most_common(6))
print([(s['name'],s['onSale'],s['medPct']) for s in out][:60])
