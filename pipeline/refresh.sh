#!/usr/bin/env bash
# Daily catalog refresh: pull every store's public product list, sort, build, split, publish.
set -euo pipefail
mkdir -p work
python3 pipeline/pull.py pipeline/stores.txt work/pull.json.gz
python3 pipeline/merge.py
python3 pipeline/map.py > work/map.log 2>&1 || { tail -20 work/map.log; exit 1; }
python3 pipeline/build.py > work/build.log; tail -c 300 work/build.log; echo
python3 pipeline/carry.py
# Safety: don't publish a catalog that shrank by more than a third (a bad pull day).
python3 - <<'PY'
import json
new = len(json.load(open('work/catalog-extra.json'))); old = json.load(open('data/catalog/index.json'))['total']
print('catalog', old, '->', new)
assert new >= old * 0.66, 'catalog shrank too much; keeping yesterday'
PY
python3 pipeline/shard.py
python3 pipeline/build_deals.py > work/deals.log; head -c 200 work/deals.log; echo
python3 pipeline/stamp.py
