#!/usr/bin/env python3
"""Generates grains.js (inline grain data + deterministic predicted labels) from ../renders/tray_grains.json."""
import json, math, os
here = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(here, '..', 'renders', 'tray_grains.json')))
g = d['grains']
h = lambda i: (i * 2654435761 + 97) % 4294967296
d50 = sorted([x['id'] for x in g if x['cls'] == 'dhan50'], key=h)
d28 = sorted([x['id'] for x in g if x['cls'] == 'dhan28'], key=h)
unf = set(d50[:19]); mis = set(d28[:4])
out = []
for x in g:
    c = x['cls']
    if c == 'dhan50': p = 'u' if x['id'] in unf else 'c'
    elif c == 'dhan28': p = 'c' if x['id'] in mis else 'o'
    else: p = 'f'
    out.append([x['id'], round(x['px'], 1), round(x['py'], 1), round(-math.degrees(x['angle']), 1),
                round(x['L'] * d['px_per_cm'], 1), round(x['W'] * d['px_per_cm'], 1), p, c,
                round(x['L'] * 10, 1), round(x['W'] * 10, 1)])
counts = {k: sum(1 for o in out if o[6] == k) for k in 'cofu'}
# most isolated correctly-labelled dhan28 grain in the upper-middle of the tray -> default selection
def iso(x):
    return min(math.hypot(x['px'] - y['px'], x['py'] - y['py']) for y in g if y['id'] != x['id'])
cand = [x for x in g if x['cls'] == 'dhan28' and x['id'] not in mis and 500 < x['py'] < 1500 and 300 < x['px'] < 1200]
sel = max(cand, key=iso)['id']
js = 'window.GT={W:%d,H:%d,counts:%s,sel:%d,grains:%s};\n' % (d['width'], d['height'], json.dumps(counts), sel, json.dumps(out, separators=(',', ':')))
open(os.path.join(here, 'grains.js'), 'w').write(js)
print(counts, 'sel', sel, [o for o in out if o[0] == sel])
