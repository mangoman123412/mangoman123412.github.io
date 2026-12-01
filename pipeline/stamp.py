"""Point the app at the new data files so phones fetch fresh copies instead of cached ones."""
import hashlib, re
cat = hashlib.md5(open('data/catalog/index.json', 'rb').read()).hexdigest()[:10]
deals = hashlib.md5(open('data/online-deals.json', 'rb').read()).hexdigest()[:10]
for f in ('index.html', '404.html'):
    s = open(f).read()
    s = re.sub(r"__SNAG_CAT_V__='[0-9a-f]*'", f"__SNAG_CAT_V__='{cat}'", s)
    s = re.sub(r"__SNAG_DEALS_V__='[0-9a-f]*'", f"__SNAG_DEALS_V__='{deals}'", s)
    open(f, 'w').write(s)
print('stamped', cat, deals)
