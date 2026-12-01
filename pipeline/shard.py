"""Split the catalog into small files the app loads on demand:
  catalog/<shard>.json  products whose main category sits under that level-2 category (or department)
  catalog/index.json    { shards: {name: count}, cats: {slug: [shards]}, n: {slug: subtree count} }
  catalog/search.json   [[id, "brand model", shardIndex, gtin?], ...] for search and lookups by id
  catalog/featured.json a spread of products for the home screen and deals."""
import json, collections, os, sys, shutil
SNAG = 'work'
cats = json.load(open('pipeline/categories.json')); bs = {c['slug']: c for c in cats}; bi = {c['id']: c for c in cats}
kids = collections.defaultdict(list)
for c in cats: kids[c.get('parentId')].append(c['slug'])
def level2(slug):
    c = bs.get(slug)
    if not c: return 'misc'
    chain = [c]
    while chain[-1].get('parentId'): chain.append(bi[chain[-1]['parentId']])
    return chain[-2]['slug'] if len(chain) >= 2 else chain[-1]['slug']
def ancestors(slug):
    out = []; c = bs.get(slug)
    while c: out.append(c['slug']); c = bi.get(c.get('parentId'))
    return out
recs = json.load(open(f'{SNAG}/catalog-extra.json'))
out = 'data/catalog'; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
def level(slug, d):
    c = bs.get(slug)
    if not c: return None
    chain = [c]
    while chain[-1].get('parentId'): chain.append(bi[chain[-1]['parentId']])
    return chain[-d]['slug'] if len(chain) >= d else None
MAX = 2500
key = {r['i']: level2(r['s'][0]) for r in recs}
big = {k for k, v in collections.Counter(key.values()).items() if v > MAX}
for r in recs:  # big level-2 groups split one level deeper
    if key[r['i']] in big: key[r['i']] = level(r['s'][0], 3) or key[r['i']]
grp = collections.defaultdict(list)
for r in recs: grp[key[r['i']]].append(r)
shards = {}
for k, v in grp.items():  # anything still too big is cut into numbered parts
    if len(v) <= MAX: shards[k] = v
    else:
        for j in range(0, len(v), MAX): shards[f'{k}--{j // MAX + 1}'] = v[j:j + MAX]
        for r in v: key[r['i']] = None
for k, v in shards.items():
    for r in v: key[r['i']] = k
names = sorted(shards, key=lambda k: -len(shards[k])); idx = {k: i for i, k in enumerate(names)}
catshards = collections.defaultdict(set); n = collections.Counter()
for k in names:
    for r in shards[k]:
        seen = set()
        for s in r['s']:
            catshards[s].add(k)
            for a in ancestors(s):
                if a not in seen: n[a] += 1; seen.add(a)
    json.dump(shards[k], open(f'{out}/{k}.json', 'w'), separators=(',', ':'))
search = [[r['i'], idx[key[r['i']]]] + ([r['g']] if r.get('g') else []) for k in names for r in shards[k]]
json.dump(search, open(f'{out}/search.json', 'w'), separators=(',', ':'))
featured = [r for k in names for j, r in enumerate(shards[k]) if j % max(1, len(shards[k]) // 12) == 0][:900]
json.dump(featured, open(f'{out}/featured.json', 'w'), separators=(',', ':'))
json.dump({'shards': {k: len(shards[k]) for k in names}, 'order': names, 'cats': {s: sorted(v) for s, v in catshards.items()}, 'n': dict(n), 'total': len(recs)},
          open(f'{out}/index.json', 'w'), separators=(',', ':'))
sz = lambda f: os.path.getsize(f'{out}/{f}')
print(len(recs), 'products in', len(names), 'shards; biggest', max(sz(f'{k}.json') for k in names) // 1024, 'KB; search', sz('search.json') // 1024, 'KB; index', sz('index.json') // 1024, 'KB; featured', sz('featured.json') // 1024, 'KB')

# Row previews: up to 13 products for every category (its own, then mixed in from its children), in one file.
direct = collections.defaultdict(list)
for k in names:
    for r in shards[k]:
        for s in r['s']: direct[s].append(r['i'])
byid = {r['i']: r for r in recs}
picks = {}
for c in sorted(cats, key=lambda c: -c['depth']):
    own = direct.get(c['slug'], [])[:13]
    pools = [picks.get(k, []) for k in kids[c['slug']]]
    out_ids = list(dict.fromkeys(own)); i = 0
    while len(out_ids) < 13 and any(i < len(p) for p in pools):
        for p in pools:
            if i < len(p) and p[i] not in out_ids: out_ids.append(p[i])
            if len(out_ids) >= 13: break
        i += 1
    if out_ids: picks[c['slug']] = out_ids
ids = sorted({i for v in picks.values() for i in v})
json.dump([byid[i] for i in ids], open(f'{out}/shelves.json', 'w'), separators=(',', ':'))
print('row previews:', len(ids), 'products,', os.path.getsize(f'{out}/shelves.json') // 1024, 'KB')
