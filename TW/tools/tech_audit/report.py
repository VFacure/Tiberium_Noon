import json, sys
A = json.load(open(sys.argv[1])); T = A['tech']
def n(u): return (T.get(u) or {}).get('name') or u
out = []
for r in A['rows']:
    real = set(r['real']); disp = r['display']; iss = []
    isres = bool(r['researches'])
    if len(disp) != len(set(disp)): iss.append(('DUP', 'display lists the same tech twice'))
    bad = [u for u in disp if u not in real]
    if bad and not isres: iss.append(('DISP', 'display shows a tech with no effect: ' + ', '.join(n(u) + (' (sound/visual only)' if u in r['cosmetic_only'] else '') for u in bad)))
    if isres:
        dids = set(x for d in r['desc_upgrades'] for x in d['ids'])
        extra = [d['text'] for d in r['desc_upgrades'] if d['ids'] and not set(d['ids']) & set(r['researches'])]
        miss = [n(u) for u in r['researches'] if u not in dids and not u.startswith('Upgrade_FSC_')]
        if extra: iss.append(('RES-TEXT', 'text lists research not offered here: ' + ', '.join(extra)))
        if miss and r['desc_has_upgrades_section']: iss.append(('RES-MISS', 'researched here but not in text: ' + ', '.join(miss)))
    else:
        dids = set(x for d in r['desc_upgrades'] for x in d['ids'])
        unk = [d['text'] for d in r['desc_upgrades'] if not d['ids']]
        if unk: iss.append(('TEXT?', 'text names no researchable tech: ' + ', '.join(unk)))
        dbad = [d['text'] for d in r['desc_upgrades'] if d['ids'] and not (set(d['ids']) & real)]
        if dbad: iss.append(('TEXT', 'text claims a tech with no effect: ' + ', '.join(dbad)))
        miss = [n(u) for u in real if u not in dids]
        if r['desc_has_upgrades_section'] and miss: iss.append(('MISS', 'tech with a real effect missing from text: ' + ', '.join(miss)))
    out.append((r, iss))
if len(sys.argv) > 2:
    for r, iss in out:
        if iss:
            print(r['unit'], '| disp', [n(u) for u in r['display']], '| stockdisp', r['stock_display'] and [n(u) for u in r['stock_display']])
            for k, t in iss: print('   ', k, t)
    print(sum(1 for r, i in out if i), 'units with findings of', len(out))
