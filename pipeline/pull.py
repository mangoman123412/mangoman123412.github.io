"""Pull public Shopify product listings (/products.json) from official brand stores. Polite: 1 request/second per store."""
import json, re, sys, time, gzip, urllib.request, concurrent.futures as cf
BAD = re.compile(r'gift ?card|e-?gift|bundle|sample|warranty|insurance|subscription|swatch|membership|donation|mystery|test product|shipping protection|route', re.I)
UA = {'User-Agent': 'SnagCatalogBot/1.0 (+https://mangoman123412.github.io)', 'Accept': 'application/json'}
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.loads(r.read())
def pull(host, pages=20):
    origin = f'https://{host}'; out = []
    for pg in range(1, pages + 1):
        try: d = get(f'{origin}/products.json?limit=250&page={pg}')
        except Exception as e: return host, out, f'{type(e).__name__}: {e}'[:120]
        ps = d.get('products') or []
        if not ps: break
        for p in ps:
            vs = p.get('variants') or []; pr = [float(v['price']) for v in vs if v.get('price') and float(v['price']) > 0]
            if not p.get('images') or not pr or BAD.search(p['title'] + ' ' + (p.get('product_type') or '')): continue
            cm = [float(v['compare_at_price']) for v in vs if v.get('compare_at_price') and float(v['compare_at_price']) > 0]
            tags = p.get('tags'); tags = tags if isinstance(tags, list) else str(tags or '').split(',')
            out.append({'t': p['title'], 'v': p.get('vendor'), 'pt': p.get('product_type'), 'tags': [t.strip() for t in tags][:10], 'h': p['handle'],
                        'img': [i['src'].split('?')[0] for i in p['images'][:3]], 'price': min(pr), 'cmp': max(cm) if cm else None,
                        'opts': [{'n': o['name'], 'v': (o.get('values') or [])[:10]} for o in p.get('options') or []],
                        'sku': vs[0].get('sku') or None, 'bc': vs[0].get('barcode') or None, 'up': p.get('updated_at'), 'origin': origin})
        time.sleep(1)
    return host, out, None
hosts = [h.strip() for h in open(sys.argv[1]) if h.strip() and not h.startswith('#')]
allp, report = [], {}
with cf.ThreadPoolExecutor(14) as ex:
    for host, ps, err in ex.map(pull, hosts):
        allp += ps; report[host] = err or len(ps); print(host, report[host], flush=True)
with gzip.open(sys.argv[2], 'wt') as f: json.dump({'pulledAt': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'report': report, 'products': allp}, f)
print('total', len(allp))
