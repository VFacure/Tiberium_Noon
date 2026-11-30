"""C-25 checks for a KW build: the four moved infantry are producible from the INFANTRY queues, their squad members agree.

Usage: python tools/validate_c25_spawn.py <new core dir name> <previous core dir name>
Reads the compiled cores under _Build and the assembled stream in _Build/candidate/data.
Checks:
  * versus the previous core, the only changed assets are the two squad members, and only their ProductionQueueType byte
    (KW GameObject offset 324: 2 = INFANTRY, 3 = VEHICLE) changed, from 3 to 2;
  * the four units and the members of every INFANTRY squad say INFANTRY (source and compiled byte);
  * every reference of the four units and of the members resolves (mod stream or stock link catalogue);
  * each unit has an FSC construct command that references exactly that object, listed in the Barracks / Hand of Nod
    (main and PVE) and in the player and AI Defensive Crawler sets, and each of those structures has an INFANTRY queue;
  * AI opening plans: every SkirmishOpeningMove is byte-identical to the previous core (32 carry FR_OpeningCrawler orders,
    none orders NODDropZone, as recorded for 064..066).
"""
from pathlib import Path
import json, re, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import read_manifest
from stream_io import load_selected
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; S = B / 'source'
new_core, old_core = sys.argv[1], sys.argv[2]
QOFF = 324
UNITS = {'GDIZoneDefenderSquad': 'GDI', 'GDICommando_EA': 'GDI', 'NODDecimatorSquad': 'NOD', 'NODObliterator': 'NOD'}
MEMBERS = {'GDIZoneDefender': 'GDIZoneDefenderSquad', 'NODDecimator': 'NODDecimatorSquad'}
SETS = {'GDI': ['GDIBarracksCommandSet', 'GDIBarracksPVEGameModeCommandSet', 'FSC_GDIDefensiveCrawler_DeployedCommandSet', 'FR_AI_FSC_GDIDefensiveCrawler_DeployedCommandSet'],
        'NOD': ['NODHandOfNODCommandSet', 'NODHandOfNODPVEGameModeCommandSet', 'FSC_NODDefensiveCrawler_DeployedCommandSet', 'FR_AI_FSC_NODDefensiveCrawler_DeployedCommandSet']}
checks, fail = [], []
def chk(n, ok, d=''):
    checks.append({'check': n, 'passed': bool(ok), 'detail': str(d)[:1200]})
    if not ok: fail.append(n)

# --- compiled core: diff versus previous build
F5 = ['bin', 'imp', 'relo', 'references', 'type_hash']
ho, old = read_manifest(B / old_core / 'Static_mod.manifest'); hn, new = read_manifest(B / new_core / 'Static_mod.manifest')
om = {a['name']: a for a in old}; nm = {a['name']: a for a in new}
chk('same asset names as the previous core', set(om) == set(nm), sorted(set(om) ^ set(nm))[:20])
cand = {n for n in nm if n in om and (nm[n]['instance_hash'] != om[n]['instance_hash'] or nm[n]['binary_bytes'] != om[n]['binary_bytes'] or nm[n]['references'] != om[n]['references'])}
want = {'GameObject:' + m for m in MEMBERS}
_, on = load_selected(B / old_core / 'Static_mod.manifest', lambda a: a['name'] in cand | want)
_, nn = load_selected(B / new_core / 'Static_mod.manifest', lambda a: a['name'] in cand | want)
on = {a['name']: a for a in on}; nn = {a['name']: a for a in nn}
changed = {n for n in cand if any(on[n][f] != nn[n][f] for f in F5)}
chk('only the two squad members changed versus the previous core', changed == want, sorted(changed))
for n in sorted(want):
    a, b = on[n]['bin'], nn[n]['bin']
    d = [i for i in range(len(a)) if a[i] != b[i]] if len(a) == len(b) else None
    chk(f'{n}: only the queue byte changed, VEHICLE (3) -> INFANTRY (2)', d == [QOFF] and a[QOFF] == 3 and b[QOFF] == 2, d)

# --- assembled stream: the runtime payloads
P = B / 'candidate/data/static_mod.manifest'
h, assets = read_manifest(P)
idx = {(int(a['type_id'], 16), int(a['instance_id'], 16)): a['name'] for a in assets}
stock = set()
for mp in [B / 'reference/compiler-union.manifest', B / 'reference/compiler-modes.manifest']:
    stock.update((int(a['type_id'], 16), int(a['instance_id'], 16)) for a in read_manifest(mp)[1])
look = {'GameObject:' + n for n in list(UNITS) + list(MEMBERS)} | {'LogicCommand:Command_FSC_Construct_' + n for n in UNITS} | {'LogicCommand:Command_Construct' + n for n in UNITS} | {'LogicCommandSet:' + s for v in SETS.values() for s in v}
_, sel = load_selected(P, lambda a: a['name'] in look); sel = {a['name']: a for a in sel}
chk('all units, members, commands and command sets are in the assembled stream', look <= set(sel), sorted(look - set(sel)))
for n in list(UNITS) + list(MEMBERS):
    a = sel['GameObject:' + n]
    chk(f'GameObject:{n}: compiled ProductionQueueType INFANTRY (2), single object image', a['bin'][QOFF] == 2 and a['bin'][320:324] == b'\xff\xff\xff\x7f'
        and [k for k in range(0, len(a['bin']) - 16) if a['bin'][k:k + 16] == a['bin'][:16]] == [0], a['bin'][QOFF])
    miss = [f'{t:08x}:{i:08x}' for t, i in a['references'] if (t, i) not in idx and (t, i) not in stock]
    chk(f'GameObject:{n}: every reference resolves (mod stream or stock catalogue)', not miss, miss[:10])
for n, side in UNITS.items():
    cmds = ['LogicCommand:Command_FSC_Construct_' + n, 'LogicCommand:Command_Construct' + n]
    for cn in cmds:
        c = sel[cn]
        chk(f'{cn} builds exactly GameObject:{n}', [idx.get(r) for r in c['references']] == ['GameObject:' + n], [idx.get(r) for r in c['references']])
    for s in SETS[side]:
        cs = sel['LogicCommandSet:' + s]
        chk(f'{s} lists a construct command for {n}', any(idx.get(r) in cmds for r in cs['references']))

# --- source: every INFANTRY squad's members are INFANTRY; producers have an INFANTRY queue
objs = {}
for f in list((S / 'kw-converted').glob('render_GameObject_*.xml')) + list((S / 'assets').glob('GameObject_*.xml')) + list((S / 'kw-generated').glob('*.xml')):
    t = f.read_text(encoding='utf-8')
    for m in re.finditer(r'<GameObject id="([^"]+)"([^>]*)>', t):
        body = t[m.start():t.find('</GameObject>', m.start())]
        q = re.search(r'ProductionQueueType="(\w+)"', m.group(2))
        objs.setdefault(m.group(1), (q.group(1) if q else None, re.findall(r'<InitialPayload Name="([^"]+)"', body), body))
bad = [(n, p, objs.get(p, (None,))[0]) for n, (q, pl, _) in objs.items() if q == 'INFANTRY' for p in pl if objs.get(p, (None,))[0] != 'INFANTRY']
chk('source: every INFANTRY squad has INFANTRY members', not bad, bad)
for side in ('GDI', 'NOD'):
    for prod in ([f'{side}Barracks'] if side == 'GDI' else ['NODHandOfNOD']) + [f'FSC_{side}DefensiveCrawler_Deployed', f'FR_AI_FSC_{side}DefensiveCrawler_Deployed']:
        body = objs.get(prod, (None, None, ''))[2]
        chk(f'source: {prod} has an INFANTRY ProductionUpdate', re.search(r'<ProductionUpdate[^>]*Type="INFANTRY"', body) is not None)

# --- AI opening plans unchanged
ops = {n for n in nm if n.startswith('SkirmishOpeningMove:')}
_, oo = load_selected(B / old_core / 'Static_mod.manifest', lambda a: a['name'] in ops)
_, no = load_selected(B / new_core / 'Static_mod.manifest', lambda a: a['name'] in ops)
oo = {a['name']: a for a in oo}; no = {a['name']: a for a in no}
chk('AI opening plans byte-identical to the previous core', ops and all(all(oo[n][f] == no[n][f] for f in F5) for n in ops), len(ops))
fr = sorted(n for n in ops if any((idx.get(r) or '').find('FR_OpeningCrawler') >= 0 for r in no[n]['references']) or b'FR_OpeningCrawler' in no[n]['bin'])
dz = sorted(n for n in ops if any(idx.get(r) == 'GameObject:NODDropZone' for r in no[n]['references']))
chk('32 opening plans carry FR_OpeningCrawler orders; none orders NODDropZone', len(fr) == 32 and not dz, (len(fr), dz))

res = {'new_core': new_core, 'previous_core': old_core, 'passed': not fail, 'failed': fail, 'checks': checks}
(F / 'reports/c25-spawn-validation.json').write_text(json.dumps(res, indent=2) + '\n')
for c in checks: print('PASS' if c['passed'] else 'FAIL', c['check'], '' if c['passed'] else c['detail'][:300])
print('ALL PASSED' if not fail else 'FAILED: ' + str(fail)); sys.exit(1 if fail else 0)
