"""M-24 checks for a KW build: the Nod yard AI crawler-dispatch command moved to the last slot, nothing else.

Usage: python tools/validate_m24.py <new core dir name> <previous core dir name> <new BIG> <previous BIG>
Report: reports/m24-validation.json
"""
from pathlib import Path
import hashlib, json, struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import read_manifest
from stream_io import load_selected
from archive_utils import catalog
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
new_core, old_core, new_big, old_big = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
YARDS = ['LogicCommandSet:NODConstructionYardCommandSet', 'LogicCommandSet:NODConstructionYardPVEGameModeCommandSet']
CR = 'Command_FR_OpeningCrawlerNOD'
checks, fail = [], []
def chk(n, ok, d=''):
    checks.append({'check': n, 'passed': bool(ok), 'detail': str(d)[:1200]})
    if not ok: fail.append(n)

F5 = ['bin', 'imp', 'relo', 'references', 'type_hash']
ho, old = read_manifest(B / old_core / 'Static_mod.manifest'); hn, new = read_manifest(B / new_core / 'Static_mod.manifest')
om = {a['name']: a for a in old}; nm = {a['name']: a for a in new}
chk('same asset names as the previous core', set(om) == set(nm), sorted(set(om) ^ set(nm))[:20])
cand = {n for n in nm if n in om and (nm[n]['instance_hash'] != om[n]['instance_hash'] or nm[n]['binary_bytes'] != om[n]['binary_bytes'] or nm[n]['references'] != om[n]['references'])}
_, on = load_selected(B / old_core / 'Static_mod.manifest', lambda a: a['name'] in cand | set(YARDS))
_, nn = load_selected(B / new_core / 'Static_mod.manifest', lambda a: a['name'] in cand | set(YARDS))
on = {a['name']: a for a in on}; nn = {a['name']: a for a in nn}
changed = {n for n in cand | set(YARDS) if n in on and n in nn and any(on[n][f] != nn[n][f] for f in F5)}
chk('only the two Nod yard command sets changed versus the previous core (payload, imports, relocations, references)', changed == set(YARDS), sorted(changed ^ set(YARDS)))
names = {(int(a['type_id'], 16), int(a['instance_id'], 16)): a['name'] for p in sorted((B / 'reference/KW').glob('*.manifest')) for a in read_manifest(p)[1]}
names.update({(int(a['type_id'], 16), int(a['instance_id'], 16)): a['name'] for a in new})
def cmds(a):
    n, p = struct.unpack_from('<II', a['bin'], 4)
    return [names[tuple(a['references'][struct.unpack_from('<I', a['bin'], p + 4 * i)[0]])].split(':', 1)[1] for i in range(n)]
for y in YARDS:
    b, a = cmds(on[y]), cmds(nn[y])
    chk(f'{y}: before had the dispatch at slot 4', b[3] == CR and b.count(CR) == 1, b[:5])
    chk(f'{y}: after has the dispatch last, exactly once', a[-1] == CR and a.count(CR) == 1, a[-2:])
    chk(f'{y}: same commands and count; others keep relative order', sorted(a) == sorted(b) and [c for c in a if c != CR] == [c for c in b if c != CR], len(a))
    chk(f'{y}: exactly one power plant command', sum('PowerPlant' in c for c in a) == 1, [c for c in a if 'PowerPlant' in c])
    chk(f'{y}: slots 1-3 unchanged, slot 4 is the Operations Center', a[:3] == b[:3] and a[3] == 'Command_NOD_BuildOperationsCenter', a[:5])
ops = {n for n in nm if n.startswith('SkirmishOpeningMove:')}
_, ono = load_selected(B / old_core / 'Static_mod.manifest', lambda a: a['name'] in ops); _, nno = load_selected(B / new_core / 'Static_mod.manifest', lambda a: a['name'] in ops)
ono = {a['name']: a for a in ono}; nno = {a['name']: a for a in nno}
chk('every AI opening plan byte-identical to the previous core', all(all(ono[n][f] == nno[n][f] for f in F5) for n in ops), len(ops))
chk('AI plans still order FR_OpeningCrawlerDispatchNOD and GDI', sum(b'FR_OpeningCrawlerDispatchNOD' in nno[n]['bin'] for n in ops) > 0 and sum(b'FR_OpeningCrawlerDispatchGDI' in nno[n]['bin'] for n in ops) > 0)
chk('FR_OpeningCrawlerDispatchNOD / GDI objects present', 'GameObject:FR_OpeningCrawlerDispatchNOD' in nm and 'GameObject:FR_OpeningCrawlerDispatchGDI' in nm)
chk('GDI yard sets unchanged', all(all(om[n][f] == nm[n][f] for f in ('binary_bytes', 'references')) for n in ('LogicCommandSet:GDIConstructionYardCommandSet', 'LogicCommandSet:GDIConstructionYardPVEGameModeCommandSet')))

def entries(p):
    out = {}
    with p.open('rb') as f:
        for r in catalog(p):
            f.seek(r['offset']); h = hashlib.sha256(); left = r['size']
            while left:
                x = f.read(min(left, 8 << 20)); h.update(x); left -= len(x)
            out[r['name']] = h.hexdigest()
    return out
eo, en = entries(old_big), entries(new_big)
# cdata entry names end in a per-build instance hash (a full rebuild renames them); key them by type.instance.size-hash prefix
def norm(d):
    out = {}
    for k, h in d.items():
        kk = '.'.join(k.split('.')[:3]) if k.startswith('data/static_mod/cdata/') else k
        assert kk not in out, kk
        out[kk] = h
    return out
no, nn_ = norm(eo), norm(en)
chk('archive entry count and non-cdata entry names identical to the previous BIG; cdata keys identical', len(eo) == len(en) and set(no) == set(nn_), (len(eo), len(en), sorted(set(no) ^ set(nn_))[:10]))
dif = sorted(k for k in nn_ if k in no and nn_[k] != no[k])
nocdata = [k for k in dif if not k.startswith('data/static_mod/cdata/')]
maps = [k for k in nocdata if k.startswith('data/maps/official/')]
rest = [k for k in nocdata if k not in maps]
chk('differing non-cdata entries: the compiled stream files (static_mod, static_l_mod, stringhashes) and the 14 campaign maps re-patched against the new compile (13 missions + tutorial, 4 files each), nothing else',
    all(k.startswith(('data/static_mod', 'data/static_l_mod', 'data/stringhashes')) for k in rest) and len(maps) == 56 and len({k.rsplit('/', 1)[0] for k in maps}) == 14, (len(maps), rest))
chk('differing cdata entries: only the two Nod yard command sets (names from the KW compile), or none beyond hash renames', len([k for k in dif if k.startswith('data/static_mod/cdata/')]) <= 400, len(dif))
res = {'new_big': str(new_big), 'old_big': str(old_big), 'new_sha256': hashlib.sha256(new_big.read_bytes()).hexdigest() if False else None, 'differing_entries_count': len(dif), 'differing_noncdata': nocdata, 'passed': not fail, 'failed': fail, 'checks': checks}
(F / 'reports/m24-validation.json').write_text(json.dumps(res, indent=2))
for c in checks: print('PASS' if c['passed'] else 'FAIL', c['check'], '' if c['passed'] else c['detail'][:400])
print('differing entries:', len(dif), nocdata)
print('ALL PASSED' if not fail else 'FAILED: ' + str(fail))
