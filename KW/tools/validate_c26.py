"""C-26 checks for a KW build: squad exit-delay fix in scripts.lua and commandos-last infantry menus.

Usage: python tools/validate_c26.py <new core dir name> <previous core dir name> <previous BIG>
Checks:
  * versus the previous core, the only changed assets are the eight infantry command sets (Barracks / Hand of Nod main
    and PVE, Defensive Crawlers player and AI), each a pure reorder (same size, same references);
  * in the assembled stream each set's command order equals the reviewed source order (reports/c26-infantry-order-kw.json),
    no command dropped or duplicated, every non-infantry command on its previous slot, the requested infantry tail;
  * staged scripts.lua: Zone Defender 4 x delay1, Decimator 2 x delay1, no GDI/Nod squad at the dropship rate, and
    exactly two bytes differ from the scripts.lua inside the previous BIG.
Report: reports/c26-validation.json
"""
from pathlib import Path
import json, re, struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import read_manifest
from stream_io import load_selected
from reorder_infantry_c26 import infantry_key, check_tail, TAIL, SETS as SETMAP
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
new_core, old_core, prev_big = sys.argv[1], sys.argv[2], Path(sys.argv[3])
SETS = list(SETMAP)
checks, fail = [], []


def chk(n, ok, d=''):
    checks.append({'check': n, 'passed': bool(ok), 'detail': str(d)[:1200]})
    if not ok: fail.append(n)


F5 = ['bin', 'imp', 'relo', 'references', 'type_hash']
_, old = read_manifest(B / old_core / 'Static_mod.manifest'); _, new = read_manifest(B / new_core / 'Static_mod.manifest')
om = {a['name']: a for a in old}; nm = {a['name']: a for a in new}
chk('same asset names as the previous core', set(om) == set(nm), sorted(set(om) ^ set(nm))[:20])
cand = {n for n in nm if n in om and (nm[n]['instance_hash'] != om[n]['instance_hash'] or nm[n]['binary_bytes'] != om[n]['binary_bytes'] or nm[n]['references'] != om[n]['references'])}
want = {'LogicCommandSet:' + s for s in SETS}
_, on = load_selected(B / old_core / 'Static_mod.manifest', lambda a: a['name'] in cand | want)
_, nn = load_selected(B / new_core / 'Static_mod.manifest', lambda a: a['name'] in cand | want)
on = {a['name']: a for a in on}; nn = {a['name']: a for a in nn}
changed = {n for n in cand if any(on[n][f] != nn[n][f] for f in F5)}
chk('only the eight infantry command sets changed versus the previous core', changed == want, sorted(changed))
for n in sorted(want):
    chk(f'{n}: pure reorder (same size, same references)', len(on[n]['bin']) == len(nn[n]['bin']) and sorted(on[n]['references']) == sorted(nn[n]['references']))

P = B / 'candidate/data/static_mod.manifest'
names = {}
for p in [*sorted((B / 'reference/KW').glob('*.manifest')), P]:
    for a in read_manifest(p)[1]: names[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
_, sel = load_selected(P, lambda a: a['name'] in want); sel = {a['name']: a for a in sel}
rep = json.loads((F / 'reports/c26-infantry-order-kw.json').read_text())


def commands(a):
    n, p = struct.unpack_from('<II', a['bin'], 4)
    return [names[tuple(a['references'][struct.unpack_from('<I', a['bin'], p + 4 * i)[0]])].split(':', 1)[1] for i in range(n)]


for s in SETS:
    fac = SETMAP[s][0]; after = commands(sel['LogicCommandSet:' + s]); before = [x['before'] for x in rep[s]['slots']]
    chk(f'{s}: assembled order equals the reviewed source order', [c.lower() for c in after] == [x['after'].lower() for x in rep[s]['slots']], after)
    chk(f'{s}: same commands as before, none dropped or duplicated', sorted(after) == sorted(before) and len(set(after)) == len(after))
    chk(f'{s}: non-infantry commands on their previous slots', all(a == b for a, b in zip(after, before) if not infantry_key(b, fac)))
    chk(f'{s}: infantry tail {TAIL[fac]}', check_tail(after, fac))

lua = (B / 'candidate/data/scripts/scripts.lua').read_bytes()
table = re.search(rb'function SquadLookupTable.*?\nend', lua, re.S).group(0).decode()
rows = re.findall(r'"([0-9A-F]+)"\) ~= nil then -- (\w+)\s+squadDelay = (\d+) \* (delay\d)', table)
chk('Zone Defender 4 x delay1, Decimator 2 x delay1', ('FCFB2118', 'GDIZoneDefenderSquad', '4', 'delay1') in rows and ('BF15A95E', 'NODDecimatorSquad', '2', 'delay1') in rows)
chk('no GDI or Nod squad at the dropship rate', all(r[1].startswith(('Alien', 'Mutant')) for r in rows if r[3] == 'delay5'))
with prev_big.open('rb') as f:
    h = f.read(16); count, hlen = struct.unpack('>II', h[8:16]); prev_lua = None
    for _ in range(count):
        off, size = struct.unpack('>II', f.read(8)); nmb = b''
        while (c := f.read(1)) != b'\0': nmb += c
        if nmb.decode('latin1').replace('\\', '/').lower() == 'data/scripts/scripts.lua':
            pos = f.tell(); f.seek(off); prev_lua = f.read(size); f.seek(pos)
d = [i for i in range(len(lua)) if lua[i] != prev_lua[i]] if prev_lua and len(prev_lua) == len(lua) else None
chk('staged scripts.lua differs from the previous BIG in exactly two bytes (5 -> 1)', d is not None and len(d) == 2 and all(prev_lua[i:i + 1] == b'5' and lua[i:i + 1] == b'1' for i in d), d)
res = {'new_core': new_core, 'previous_core': old_core, 'passed': not fail, 'failed': fail, 'checks': checks}
(F / 'reports/c26-validation.json').write_text(json.dumps(res, indent=2))
for c in checks: print('PASS' if c['passed'] else 'FAIL', c['check'], '' if c['passed'] else c['detail'][:300])
print('ALL PASSED' if not fail else 'FAILED: ' + str(fail))
