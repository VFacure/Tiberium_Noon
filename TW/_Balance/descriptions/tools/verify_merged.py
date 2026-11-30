#!/usr/bin/env python
"""STEP 3 read-back: python verify_merged.py <merged mod.str> <base mod.str>
Reads the MERGED table (not the override JSON) and judges, per override entry, the text the game will actually show for
that object's Type:/Desc: labels against DESCRIPTION_STANDARD.md. Also diffs merged vs base: only Type:/Desc: labels may differ."""
import sys, os, json, glob, collections
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_descriptions as G
merged = G.parse_str(open(sys.argv[1], 'rb').read()); base = G.parse_str(open(sys.argv[2], 'rb').read())
OV = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'overrides')
L = ['# Merged-table read-back (STEP 3)', '', f'Merged table `{sys.argv[1]}` ({len(merged)} labels) judged label by label against `DESCRIPTION_STANDARD.md`; base `{sys.argv[2]}` ({len(base)} labels).', '']
EXTRA = tuple(sorted({x for f in glob.glob(os.path.join(OV, '*.json')) if not f.endswith(('_stats.json','resolved-labels.json')) for x in json.load(open(f, encoding='utf-8')).get('type_extra', [])}))
ACCEPTED = {'NeutralExpansionOutpost_Destroyed': 'destroyed husk (kind unit) shares Type:Outpost with the three buildable Mini-MCV outposts'}
ok = True; tot = collections.Counter(); fails = []; shared = []
mx = {'unit': 0, 'structure': 0, 'unit_obj': '', 'structure_obj': ''}
for f in sorted(glob.glob(os.path.join(OV, '*.json'))):
    if f.endswith('_stats.json') or f.endswith('resolved-labels.json'): continue
    d = json.load(open(f, encoding='utf-8')); extra = tuple(d.get('type_extra', []))
    for e in d['entries']:
        n = len(e['ids'])
        if not e['desc_key'] or not e['type_key']:
            tot[(d['faction'], 'no label to fill (empty attribute)')] += n; continue
        t = merged.get(e['type_key'].lower(), ('', None))[1]; s = merged.get(e['desc_key'].lower(), ('', None))[1]
        if t is None or s is None: tot[(d['faction'], 'MISSING label in merged table')] += n; fails.append((e['primary'], 'label missing')); continue
        probs = G.validate_text(e['kind'], t, s, EXTRA)
        same = (t == e['type'] and s == e['desc'])
        if probs and e['primary'] in ACCEPTED: tot[(d['faction'], 'accepted exception (shared label)')] += n; shared.append(e['primary'] + ' [' + ACCEPTED[e['primary']] + ']')
        elif probs: tot[(d['faction'], 'non-compliant')] += n; fails.append((e['primary'], probs))
        elif same: tot[(d['faction'], 'compliant, text as curated')] += n
        else: tot[(d['faction'], 'compliant, shared-label text differs from curated')] += n; shared.append(e['primary'])
        lines = 2 + len(s.split(G.NL))
        if lines > mx[e['kind']]: mx[e['kind']] = lines; mx[e['kind'] + '_obj'] = e['primary']
L += ['| Faction | Result | Objects |', '|---|---|---:|']
for (fac, r), v in sorted(tot.items()): L.append(f'| {fac} | {r} | {v} |')
L += ['', f'Longest unit text: {mx["unit"]} lines ({mx["unit_obj"]}). Longest structure text: {mx["structure"]} lines ({mx["structure_obj"]}).', '']
if shared: L += [f'Entries whose label is shared with other objects and shows another object\'s (or the common) text: {len(shared)}: ' + ', '.join(sorted(set(shared))), '']
for pid, p in fails: L.append(f'- FAIL {pid}: {p}'); ok = False
changed = [k for k in set(base) | set(merged) if base.get(k, (0, None))[1] != merged.get(k, (0, None))[1]]
bad = [k for k in changed if not (k.startswith('type:') or k.startswith('desc:'))]
L += ['## Diff against base', '', f'- labels differing or new: {len(changed)} (of {len(merged)}); labels outside Type:/Desc: that differ: {len(bad)}' + (': ' + ', '.join(bad[:20]) if bad else ''), '']
if bad: ok = False
open(os.path.join(OV, 'MERGED_READBACK.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L)); sys.exit(0 if ok else 1)
