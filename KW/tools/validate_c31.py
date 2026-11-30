"""C-31 checks for a KW build: the real Nod War Factory is back in the Nod yard.

EA's internal id for the Nod War Factory is NODDropZone (stock cnc3.csf NAME:NODDropZone = "War Factory"), built by
Command_NOD_BuildDropZone(+PVEGameMode). C-15 mistook it for the Firestorm NPC Drop Zone and removed it. This build puts
it back in slot 4 (after Hand of Nod) of the Nod yard, PVE yard, crane, consumed and FR_AI_ sets and reverts C-15's 42
AI orders. Checks: exactly those 7 sets and 14 plans changed; every other entry in its previous slot; the C-30 dispatch
hide still holds; every Drop Zone / Dropship Bay asset byte-identical; the NPC Dropship Bay is not buildable; GDI and
Scrin sets unchanged; the AI can build what its plans order.
Usage: python tools/validate_c31.py <new core dir> <previous core dir> <new BIG> <previous BIG>
Report: reports/c31-validation.json
"""
from pathlib import Path
import hashlib, json, struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import read_manifest
from stream_io import load_selected
from archive_utils import catalog
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
new_core, old_core, new_big, old_big = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
SETS = {'NODConstructionYardCommandSet': '', 'NODConstructionYardPVEGameModeCommandSet': 'PVEGameMode',
        'FR_AI_NODConstructionYardCommandSet': '', 'FR_AI_NODConstructionYardPVEGameModeCommandSet': 'PVEGameMode',
        'NODCraneCommandSet': '', 'NODCranePVEGameModeCommandSet': 'PVEGameMode', 'FSC_Consumed_NODConstructionYardCommandSet': ''}
PLANS = {f'SkirmishOpeningMove:{p}{m}_FS' for p in ('NODAvatarRush', 'NODBrutalCrane', 'NODBrutalOverlord', 'NODStandardCrane2', 'NODStandardCrane', 'NODVenomRush')
         for m in ('', 'PVEGameMode')} | {'SkirmishOpeningMove:NOD_EASY_FS', 'SkirmishOpeningMove:NOD_EASY_PVEGameMode_FS'}
DISPATCH = {'Command_FR_OpeningCrawlerGDI', 'Command_FR_OpeningCrawlerNOD'}
HUMAN_YARDS = ['GDIConstructionYardCommandSet', 'GDIConstructionYardPVEGameModeCommandSet', 'NODConstructionYardCommandSet', 'NODConstructionYardPVEGameModeCommandSet']
WANT_CHANGED = {'LogicCommandSet:' + s for s in SETS} | PLANS
checks, fail = [], []


def chk(n, ok, d=''):
    checks.append({'check': n, 'passed': bool(ok), 'detail': str(d)[:1200]})
    if not ok: fail.append(n)


F5 = ['bin', 'imp', 'relo', 'references', 'type_hash']
_, old = read_manifest(B / old_core / 'Static_mod.manifest'); _, new = read_manifest(B / new_core / 'Static_mod.manifest')
om = {a['name']: a for a in old}; nmm = {a['name']: a for a in new}
chk('asset names identical to the previous core (nothing added or removed)', set(nmm) == set(om), sorted(set(nmm) ^ set(om))[:20])
cand = {n for n in nmm if n in om and (nmm[n]['instance_hash'] != om[n]['instance_hash'] or nmm[n]['binary_bytes'] != om[n]['binary_bytes'] or nmm[n]['references'] != om[n]['references'])}
interesting = lambda n: (n.startswith(('SkirmishOpeningMove:', 'LogicCommandSet:', 'LogicCommand:', 'GameObject:FR_OpeningCrawlerDispatch'))
                         or any(k in n.lower() for k in ('dropzone', 'dropshipbay', 'techbuildingdropship', 'warmech', 'constructionyard')))
sel = cand | WANT_CHANGED | {n for n in nmm if interesting(n)}
_, on = load_selected(B / old_core / 'Static_mod.manifest', lambda a: a['name'] in sel)
_, nn = load_selected(B / new_core / 'Static_mod.manifest', lambda a: a['name'] in sel)
on = {a['name']: a for a in on}; nn = {a['name']: a for a in nn}
eq = lambda n: n in on and n in nn and all(on[n][f] == nn[n][f] for f in F5)
changed = {n for n in (cand | WANT_CHANGED) if n in on and n in nn and not eq(n)}
chk('only the 7 Nod yard/crane/consumed/FR_AI_ sets and the 14 Nod AI plans changed versus the previous core', changed == WANT_CHANGED, sorted(changed ^ WANT_CHANGED))
names = {(int(a['type_id'], 16), int(a['instance_id'], 16)): a['name'] for p in sorted((B / 'reference/KW').glob('*.manifest')) for a in read_manifest(p)[1]}
names.update({(int(a['type_id'], 16), int(a['instance_id'], 16)): a['name'] for a in new})
allnames = set(names.values())
refs = lambda a: {names.get(tuple(r), '?') for r in a['references']}


def cmds(a):
    n, p = struct.unpack_from('<II', a['bin'], 4)
    return [names[tuple(a['references'][struct.unpack_from('<I', a['bin'], p + 4 * i)[0]])].split(':', 1)[1] for i in range(n)]


for s, suf in SETS.items():
    wf = 'Command_NOD_BuildDropZone' + suf
    a, b = cmds(nn['LogicCommandSet:' + s]), cmds(on['LogicCommandSet:' + s])
    chk(f'{s}: Nod War Factory ({wf}) in slot 4 right after Hand of Nod; every other entry as before',
        a[:3] == ['Command_NOD_BuildPowerPlant' + suf, 'Command_NOD_BuildRefinery' + suf, 'Command_NOD_BuildBarracks' + suf]
        and a[3] == wf and a.count(wf) == 1 and wf not in b and a[:3] + a[4:] == b and a[4] == 'Command_NOD_BuildOperationsCenter', a[:6])
    chk(f'{s}: Warmech Facility still present once', a.count('Command_NOD_BuildWarmechFacility' + suf) == 1)
for suf in ('', 'PVEGameMode'):
    c = 'LogicCommand:Command_NOD_BuildDropZone' + suf
    chk(f'{c} resolves and, where defined in this core, builds GameObject:NODDropZone{suf}',
        c in allnames and (c not in nn or 'GameObject:NODDropZone' + suf in refs(nn[c])))
sets = {n: a for n, a in nn.items() if n.startswith('LogicCommandSet:') and len(a['bin']) >= 12}
holders = sorted(n for n, a in sets.items() if DISPATCH & set(cmds(a)))
chk('C-30: only the four FR_AI_ yard sets hold the crawler dispatch (no human-visible set)', holders == sorted('LogicCommandSet:FR_AI_' + s for s in HUMAN_YARDS), holders)
for s in ('FR_AI_NODConstructionYardCommandSet', 'FR_AI_NODConstructionYardPVEGameModeCommandSet'):
    chk(f'C-30: {s} keeps the dispatch last', cmds(sets['LogicCommandSet:' + s])[-1] == 'Command_FR_OpeningCrawlerNOD')
for o in ('NODConstructionYard', 'NODConstructionYardPVEGameMode', 'GDIConstructionYard', 'GDIConstructionYardPVEGameMode'):
    chk(f'C-30: GameObject:{o} byte-identical to the previous core', eq('GameObject:' + o))
dz = sorted(n for n in on if any(k in n.lower() for k in ('dropzone', 'dropshipbay', 'techbuildingdropship')) and not n.startswith('SkirmishOpeningMove:'))
chk(f'every Drop Zone / Dropship Bay asset in the core ({len(dz)}) byte-identical to the previous core', bool(dz) and all(eq(n) for n in dz), [n for n in dz if not eq(n)] or dz)
bay = {n for n in allnames if 'dropshipbay' in n.lower() and n.startswith('GameObject:')}
builders = {n.split(':', 1)[1] for n, a in nn.items() if n.startswith('LogicCommand:') and refs(a) & bay}
chk('the NPC Dropship Bay is not buildable: no command set holds a command that builds it', not [s for s, a in sets.items() if set(cmds(a)) & builders], sorted(builders))
for n in ('GameObject:NODWarmechFacility', 'GameObject:NODWarmechFacilityPVEGameMode', 'LogicCommandSet:NODWarmechFacilityCommandSet'):
    chk(f'{n} byte-identical to the previous core', eq(n) or (n not in nn and n not in on))
gdi_scrin = sorted(n for n in on if n.startswith(('LogicCommandSet:GDI', 'LogicCommandSet:Alien', 'LogicCommandSet:FR_AI_GDI',
                                                  'LogicCommandSet:FSC_Consumed_GDI', 'LogicCommandSet:FSC_Consumed_Alien')))
chk(f'GDI and Scrin command sets ({len(gdi_scrin)}) byte-identical to the previous core', bool(gdi_scrin) and all(eq(n) for n in gdi_scrin))
g = cmds(nn['LogicCommandSet:GDIConstructionYardCommandSet'])
chk('GDI yard slot 4 is its War Factory (Command_ConstructGDIWarfactory)', g[3] == 'Command_ConstructGDIWarfactory', g[:5])
ops = {n: a for n, a in nn.items() if n.startswith('SkirmishOpeningMove:')}
wfp = {n for n, a in ops.items() if b'NODDropZone' in a['bin']}
orders = sum(ops[n]['bin'].count(b'NODDropZone') for n in wfp)
rev = all(ops[n]['bin'].count(b'NODDropZone') == on[n]['bin'].count(b'NODWarmechFacility') and b'NODWarmechFacility' not in ops[n]['bin'] for n in wfp)
chk('the 14 Nod plans order the War Factory again (42 orders, each a C-15 Warmech order reverted); every other plan byte-identical',
    wfp == PLANS and orders == 42 and rev and all(eq(n) for n in ops if n not in PLANS), (sorted(wfp), orders))
ordering = [n for n in ops if any('FR_OpeningCrawlerDispatch' in names.get(tuple(r), '') for r in nn[n]['references']) or b'FR_OpeningCrawlerDispatch' in nn[n]['bin']]
chk('32 opening plans still order the crawler dispatch', len(ordering) == 32, len(ordering))
for suf, s in (('', 'FR_AI_NODConstructionYardCommandSet'), ('PVEGameMode', 'FR_AI_NODConstructionYardPVEGameModeCommandSet')):
    chk(f'AI can build what its plans order: {s} holds Command_NOD_BuildDropZone{suf}', 'Command_NOD_BuildDropZone' + suf in cmds(sets['LogicCommandSet:' + s]))


def entries(p):
    out = {}
    with p.open('rb') as f:
        for r in catalog(p):
            f.seek(r['offset']); h = hashlib.sha256(); left = r['size']
            while left:
                x = f.read(min(left, 8 << 20)); h.update(x); left -= len(x)
            out[r['name']] = h.hexdigest()
    return out


def norm(d):
    out = {}
    for k, h in d.items():
        kk = '.'.join(k.split('.')[:3]) if k.startswith('data/static_mod/cdata/') else k
        assert kk not in out, kk
        out[kk] = h
    return out


no, nb = norm(entries(old_big)), norm(entries(new_big))
chk('archive: same entry list as the previous BIG', set(no) == set(nb), (sorted(set(nb) - set(no))[:10], sorted(set(no) - set(nb))[:10]))
dif = sorted(k for k in nb if k in no and nb[k] != no[k])
nocdata = [k for k in dif if not k.startswith('data/static_mod/cdata/')]
maps = [k for k in nocdata if k.startswith('data/maps/official/')]
rest = [k for k in nocdata if k not in maps]
chk('differing non-cdata entries: the compiled stream files and campaign maps re-patched against the new compile, nothing else',
    all(k.startswith(('data/static_mod', 'data/static_l_mod', 'data/stringhashes')) for k in rest) and len({k.rsplit('/', 1)[0] for k in maps}) <= 14, (len(maps), rest))
res = {'new_big': str(new_big), 'old_big': str(old_big), 'differing_entries_count': len(dif), 'differing_noncdata': nocdata, 'passed': not fail, 'failed': fail, 'checks': checks}
(F / 'reports/c31-validation.json').write_text(json.dumps(res, indent=2))
for c in checks: print('PASS' if c['passed'] else 'FAIL', c['check'], '' if c['passed'] else c['detail'][:400])
print('differing entries:', len(dif), nocdata[:20])
print(len(checks), 'checks;', 'ALL PASSED' if not fail else 'FAILED: ' + str(fail))
