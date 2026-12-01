"""Today's pull → work/raw.json, plus which stores answered (work/pulled.json) and when (work/checked.txt)."""
import json, gzip, time
d = json.load(gzip.open('work/pull.json.gz', 'rt'))
json.dump(d['products'], open('work/raw.json', 'w'))
today = time.strftime('%Y-%m-%d', time.gmtime())
ok = {h: today for h, v in d['report'].items() if isinstance(v, int) and v > 0}
json.dump(ok, open('work/pulled.json', 'w'))
json.dump(sorted(h for h in d['report'] if h not in ok), open('work/failed.json', 'w'))
open('work/checked.txt', 'w').write(d['pulledAt'])
print(len(d['products']), 'products;', len(ok), 'stores answered;', len(d['report']) - len(ok), 'did not')
