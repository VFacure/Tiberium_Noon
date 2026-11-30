"""C-30 checks for a KW build: the AI crawler-dispatch command leaves the human yard sets; AI yards get it from FR_AI_
copies through an AI-only CommandSetUpgrade; nothing else changes.

The new check the item asks for: no command set a human yard can show holds Command_FR_OpeningCrawlerGDI/NOD, the AI
path (FR_AI_ sets) still does, and every opening plan that orders the dispatch resolves to a command in an FR_AI_ set.
Usage: python tools/validate_c30.py <new core dir> <previous core dir> <new BIG> <previous BIG>
Report: reports/c30-validation.json
"""
from pathlib import Path
import hashlib, json, struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import read_manifest
from stream_io import load_selected
from archive_utils import catalog
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
new_core, old_core, new_big, old_big = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
SETS = ['GDIConstructionYardCommandSet', 'NODConstructionYardCommandSet',
        'GDIConstructionYardPVEGameModeCommandSet', 'NODConstructionYardPVEGameModeCommandSet']
OBJS = {'GDIConstructionYard': SETS[0], 'NODConstructionYard': SETS[1],
        'GDIConstructionYardPVEGameMode': SETS[2], 'NODConstructionYardPVEGameMode': SETS[3]}
CMD = {'GDI': 'Command_FR_OpeningCrawlerGDI', 'NOD': 'Command_FR_OpeningCrawlerNOD'}
AI_UPS = [f'Upgrade_{d}AI{m}' for m in ('SinglePlayer', 'MultiPlayer') for d in ('Easy', 'Medium', 'Hard', 'Brutal')]
WANT_CHANGED = {'LogicCommandSet:' + s for s in SETS} | {'GameObject:' + o for o in OBJS}
WANT_ADDED = {'LogicCommandSet:FR_AI_' + s for s in SETS} | {'UpgradeTemplate:Upgrade_BrutalAISinglePlayer', 'UpgradeTemplate:Upgrade_BrutalAIMultiPlayer'}
checks, fail = [], []
def chk(n, ok, d=''):
    checks.append({'check': n, 'passed': bool(ok), 'detail': str(d)[:1200]})
    if not ok: fail.append(n)

def hash_name(s):
    """SAGE SuperFastHash of the lowercase name, as the compiler stores names inside asset bodies."""
    b = s.lower().encode('utf-8'); v = len(b); u = lambda n: n & 0xffffffff
    for p in range(0, len(b) // 4 * 4, 4):
        v = u(v + int.from_bytes(b[p:p + 2], 'little')); v = u(v ^ u((int.from_bytes(b[p + 2:p + 4], 'little') ^ u(v << 5)) << 11)); v = u(v + (v >> 11))
    t = b[len(b) // 4 * 4:]
    if len(t) == 1: v = u(v + t[0]); v = u((v << 10) ^ v); v = u(v + (v >> 1))
    if len(t) == 2: v = u(v + int.from_bytes(t, 'little')); v = u(v ^ (v << 11)); v = u(v + (v >> 17))
    if len(t) == 3: v = u(v + int.from_bytes(t[:2], 'little')); v = u(v ^ u((v ^ (t[2] << 2)) << 16)); v = u(v + (v >> 11))
    v = u(v ^ (v << 3)); v = u(v + (v >> 5)); v = u(v ^ (v << 2)); v = u(v + (v >> 15)); return u(v ^ (v << 10))
hc = lambda blob, name: blob.count(struct.pack('<I', hash_name(name)))

F5 = ['bin', 'imp', 'relo', 'references', 'type_hash']
_, old = read_manifest(B / old_core / 'Static_mod.manifest'); _, new = read_manifest(B / new_core / 'Static_mod.manifest')
om = {a['name']: a for a in old}; nm = {a['name']: a for a in new}
chk('asset names: the previous core plus exactly the four FR_AI_ sets and the two Brutal templates', set(nm) - set(om) == WANT_ADDED and not set(om) - set(nm),
    (sorted(set(nm) - set(om)), sorted(set(om) - set(nm))))
cand = {n for n in nm if n in om and (nm[n]['instance_hash'] != om[n]['instance_hash'] or nm[n]['binary_bytes'] != om[n]['binary_bytes'] or nm[n]['references'] != om[n]['references'])}
sel = cand | WANT_CHANGED | WANT_ADDED | {n for n in nm if n.startswith(('SkirmishOpeningMove:', 'LogicCommandSet:', 'LogicCommand:Command_FR_Opening', 'GameObject:FR_OpeningCrawlerDispatch'))}
_, on = load_selected(B / old_core / 'Static_mod.manifest', lambda a: a['name'] in sel)
_, nn = load_selected(B / new_core / 'Static_mod.manifest', lambda a: a['name'] in sel)
on = {a['name']: a for a in on}; nn = {a['name']: a for a in nn}
changed = {n for n in (cand | WANT_CHANGED) if n in on and n in nn and any(on[n][f] != nn[n][f] for f in F5)}
chk('only the four yard command sets and the four yard objects changed versus the previous core (payload, imports, relocations, references)', changed == WANT_CHANGED, sorted(changed ^ WANT_CHANGED))
names = {(int(a['type_id'], 16), int(a['instance_id'], 16)): a['name'] for p in sorted((B / 'reference/KW').glob('*.manifest')) for a in read_manifest(p)[1]}
names.update({(int(a['type_id'], 16), int(a['instance_id'], 16)): a['name'] for a in new})
def cmds(a):
    n, p = struct.unpack_from('<II', a['bin'], 4)
    return [names[tuple(a['references'][struct.unpack_from('<I', a['bin'], p + 4 * i)[0]])].split(':', 1)[1] for i in range(n)]
for s in SETS:
    cr = CMD['GDI' if s.startswith('GDI') else 'NOD']
    b, h, ai = cmds(on['LogicCommandSet:' + s]), cmds(nn['LogicCommandSet:' + s]), cmds(nn['LogicCommandSet:FR_AI_' + s])
    chk(f'{s}: 070 had the dispatch last', b[-1] == cr and b.count(cr) == 1, b[-2:])
    chk(f'{s} (human): no dispatch; every other command in its 070 slot', h == b[:-1], (len(h), h[-2:]))
    chk(f'FR_AI_{s}: exactly the 070 command list, dispatch last', ai == b, (len(ai), ai[-2:]))
for o, s in OBJS.items():
    a, b = nn['GameObject:' + o]['bin'], on['GameObject:' + o]['bin']
    trig = AI_UPS + ['Upgrade_FR_AIChoice' + c for c in ('Offensive', 'Defensive', 'Support')]
    want = ['ModuleTag_FR_AIDispatchCommandSet', 'FR_AI_' + s] + trig
    chk(f'{o}: body holds the new module, its FR_AI_ set and all eleven AI-only triggers (absent in 070)',
        all(hc(a, n) == 1 and hc(b, n) == 0 for n in want), [n for n in want if hc(a, n) != 1 or hc(b, n) != 0])
    chk(f'{o}: ConflictsWith Upgrade_FSC_FreeCrawlerChosen added; default command set still {s}',
        hc(a, 'Upgrade_FSC_FreeCrawlerChosen') == hc(b, 'Upgrade_FSC_FreeCrawlerChosen') + 1 and hc(a, s) == hc(b, s) >= 1)
    chk(f'{o}: same asset references as 070, body only grows', nn['GameObject:' + o]['references'] == on['GameObject:' + o]['references'] and len(a) > len(b), (len(b), len(a)))
allnames = set(names.values())
for u in AI_UPS: chk(f'{u} resolves (stock or this core)', 'UpgradeTemplate:' + u in allnames)
sets = {n: a for n, a in nn.items() if n.startswith('LogicCommandSet:') and len(a['bin']) >= 12}
holders = sorted(n for n, a in sets.items() if any(c in CMD.values() for c in cmds(a)))
chk('only the four FR_AI_ yard sets hold Command_FR_OpeningCrawlerGDI/NOD (no set a human can show has it)', holders == sorted('LogicCommandSet:FR_AI_' + s for s in SETS), holders)
ops = [n for n in nn if n.startswith('SkirmishOpeningMove:')]
chk('every AI opening plan byte-identical to the previous core', all(all(on[n][f] == nn[n][f] for f in F5) for n in ops), len(ops))
ordering = [n for n in ops if any('FR_OpeningCrawlerDispatch' in names.get(tuple(r), '') for r in nn[n]['references']) or b'FR_OpeningCrawlerDispatch' in nn[n]['bin']]
chk('32 opening plans order the dispatch', len(ordering) == 32, len(ordering))
for side in ('GDI', 'NOD'):
    obj, c = 'GameObject:FR_OpeningCrawlerDispatch' + side, 'LogicCommand:' + CMD[side]
    chk(f'{obj} and {CMD[side]} byte-identical to 070', all(on[x][f] == nn[x][f] for x in (obj, c) for f in F5))
    chk(f'{CMD[side]} builds {obj}', obj in {names.get(tuple(r)) for r in nn[c]['references']})
for n in ('LogicCommandSet:FSC_Consumed_GDIConstructionYardCommandSet', 'LogicCommandSet:FSC_Consumed_NODConstructionYardCommandSet'):
    chk(f'{n} byte-identical to 070', all(on[n][f] == nn[n][f] for f in F5))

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
def norm(d):
    out = {}
    for k, h in d.items():
        kk = '.'.join(k.split('.')[:3]) if k.startswith('data/static_mod/cdata/') else k
        assert kk not in out, kk
        out[kk] = h
    return out
no, nn_ = norm(eo), norm(en)
extra = sorted(set(nn_) - set(no)); gone = sorted(set(no) - set(nn_))
chk('archive: no entry removed; any added entries are cdata of the six new assets', not gone and all(k.startswith('data/static_mod/cdata/') for k in extra) and len(extra) <= 6, (len(eo), len(en), extra[:10], gone[:10]))
dif = sorted(k for k in nn_ if k in no and nn_[k] != no[k])
nocdata = [k for k in dif if not k.startswith('data/static_mod/cdata/')]
maps = [k for k in nocdata if k.startswith('data/maps/official/')]
rest = [k for k in nocdata if k not in maps]
chk('differing non-cdata entries: the compiled stream files and the campaign maps re-patched against the new compile (as in M-24), nothing else',
    all(k.startswith(('data/static_mod', 'data/static_l_mod', 'data/stringhashes')) for k in rest) and len({k.rsplit('/', 1)[0] for k in maps}) <= 14, (len(maps), rest))
res = {'new_big': str(new_big), 'old_big': str(old_big), 'differing_entries_count': len(dif), 'added_entries': extra, 'differing_noncdata': nocdata, 'passed': not fail, 'failed': fail, 'checks': checks}
(F / 'reports/c30-validation.json').write_text(json.dumps(res, indent=2))
for c in checks: print('PASS' if c['passed'] else 'FAIL', c['check'], '' if c['passed'] else c['detail'][:400])
print('differing entries:', len(dif), nocdata[:20])
print('ALL PASSED' if not fail else 'FAILED: ' + str(fail))
