"""Stores that didn't answer today keep their last listing (with its original 'checked' date) for up to 21 days."""
import json, glob, os, time
failed = set(json.load(open('work/failed.json')))
recs = json.load(open('work/catalog-extra.json')); have = {r['i'] for r in recs}
cutoff = time.strftime('%Y-%m-%d', time.gmtime(time.time() - 21 * 86400))
kept = 0
for f in glob.glob('data/catalog/*.json'):
    if os.path.basename(f) in ('index.json', 'search.json', 'featured.json', 'shelves.json'): continue
    for r in json.load(open(f)):
        host = (r.get('u') or '').split('/')[2] if r.get('u') else None
        if host in failed and r['i'] not in have and (r.get('d') or '') >= cutoff:
            recs.append(r); have.add(r['i']); kept += 1
json.dump(recs, open('work/catalog-extra.json', 'w'), separators=(',', ':'))
print('carried over', kept, 'products from', len(failed), 'stores that did not answer')
