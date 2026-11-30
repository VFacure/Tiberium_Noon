"""Static checks for compile-112-064 (C-31: the real Nod War Factory restored in the Nod yard).

EA's internal id for the Nod War Factory is NODDropZone (stock cnc3.csf NAME:NODDropZone = "War Factory"); its build
command is Command_NOD_BuildDropZone(+PVEGameMode). Checks: exactly the 7 Nod sets and 14 Nod AI plans differ from
063; War Factory at slot 4 (after Hand of Nod) of every Nod yard/crane/consumed/FR_AI_ set, every other slot as in 063;
the C-30 dispatch hide still holds; every War Factory/Drop Zone/Dropship Bay object, command, spawner, OCL and set is
byte-identical to 063; the NPC Dropship Bay is not buildable; GDI and Scrin yards unchanged; AI can build what it orders.
"""
import json, struct, subprocess, sys
from inventory import B, catalog, sha, read_manifest, R
from stream_io import load, key

D = B / 'compile-112-064'
pkg = json.loads((B / 'reports/package-warfactory-064.json').read_text())
cand = B / 'ai-candidates/compile-112-064.big'; prev = B / 'ai-candidates/compile-112-063.big'
SETS = {'NODConstructionYardCommandSet': '', 'NODConstructionYardPVEGameModeCommandSet': 'PVEGameMode',
        'FR_AI_NODConstructionYardCommandSet': '', 'FR_AI_NODConstructionYardPVEGameModeCommandSet': 'PVEGameMode',
        'NODCraneCommandSet': '', 'NODCranePVEGameModeCommandSet': 'PVEGameMode', 'FSC_Consumed_NODConstructionYardCommandSet': ''}
PLANS = sorted([f'{p}{m}_FS' for p in ('NODAvatarRush', 'NODBrutalCrane', 'NODBrutalOverlord', 'NODStandardCrane2', 'NODStandardCrane', 'NODVenomRush')
                for m in ('', 'PVEGameMode')] + ['NOD_EASY_FS', 'NOD_EASY_PVEGameMode_FS'])
DISPATCH = {'Command_FR_OpeningCrawlerGDI', 'Command_FR_OpeningCrawlerNOD'}
HUMAN_YARDS = ['GDIConstructionYardCommandSet', 'GDIConstructionYardPVEGameModeCommandSet', 'NODConstructionYardCommandSet', 'NODConstructionYardPVEGameModeCommandSet']
checks, fail = [], []


def chk(n, ok, d=''):
    checks.append({'check': n, 'passed': bool(ok), 'detail': str(d)[:1500]})
    if not ok: fail.append(n)


def extract(big, names, dest):
    dest.mkdir(parents=True, exist_ok=True); out = {}
    with big.open('rb') as f:
        for r in catalog(big):
            n = r['name'].replace(chr(92), '/')
            if n in names:
                f.seek(r['offset']); out[n] = f.read(r['size']); (dest / n.split('/')[-1]).write_bytes(out[n])
    return out


chk('candidate archive hash equals the package record', sha(cand) == pkg['sha256'])
new_files = extract(cand, ['data/mod.manifest', 'data/mod.bin', 'data/mod.imp', 'data/mod.relo', 'data/mod.str'], D / 'verify-extract/data')
old_files = extract(prev, ['data/mod.str'], D / 'verify-extract/prev')
_, new = load(D / 'verify-extract/data/mod.manifest')
_, old = load(B / 'compile-112-063/release-root/data/mod.manifest')
nm = {a['name']: a for a in new}; om = {a['name']: a for a in old}
F = ['bin', 'imp', 'relo', 'references', 'type_hash', 'instance_hash']
eq = lambda n: n in nm and n in om and all(nm[n][f] == om[n][f] for f in F)
diff = sorted(n for n in nm if n in om and not eq(n))
chk('exactly the 7 Nod yard/crane/consumed/FR_AI_ sets and the 14 Nod AI plans differ from 063',
    diff == sorted(['LogicCommandSet:' + s for s in SETS] + ['SkirmishOpeningMove:' + p for p in PLANS]), diff)
chk('no asset added or removed versus 063', set(nm) == set(om), sorted(set(nm) ^ set(om))[:20])

names = {key(a): a['name'] for a in new}
_, base = load(B / 'baseline/data/mod.manifest'); names.update({key(a): a['name'] for a in base})
for mp in (R / 'references/TW').glob('*.manifest'): names.update({key(a): a['name'] for a in read_manifest(mp)[1]})
refs = lambda a: {names.get('%08x:%08x' % tuple(r), '?') for r in a['references']}


def commands(a):
    count, table = struct.unpack_from('<II', a['bin'], 4)
    idx = [struct.unpack_from('<I', a['bin'], table + 4 * i)[0] for i in range(count)]
    return [names.get('%08x:%08x' % tuple(a['references'][i]), '?').split(':', 1)[-1] for i in idx]


for s, suf in SETS.items():
    wf = 'Command_NOD_BuildDropZone' + suf
    a, b = commands(nm['LogicCommandSet:' + s]), commands(om['LogicCommandSet:' + s])
    chk(f'{s}: Nod War Factory ({wf}) in slot 4 right after Hand of Nod; every other entry as in 063',
        a[:3] == ['Command_NOD_BuildPowerPlant' + suf, 'Command_NOD_BuildRefinery' + suf, 'Command_NOD_BuildBarracks' + suf]
        and a[3] == wf and a.count(wf) == 1 and wf not in b and a[:3] + a[4:] == b and a[4] == 'Command_NOD_BuildOperationsCenter', a[:6])
    chk(f'{s}: Warmech Facility still present once', a.count('Command_NOD_BuildWarmechFacility' + suf) == 1)
all_names = set(names.values())
for suf in ('', 'PVEGameMode'):
    c = 'LogicCommand:Command_NOD_BuildDropZone' + suf
    chk(f'{c} resolves (stock or this stream) and, where defined here, builds GameObject:NODDropZone{suf}',
        c in all_names and (c not in nm or 'GameObject:NODDropZone' + suf in refs(nm[c])))
# C-30 still holds
sets = {n: a for n, a in nm.items() if n.startswith('LogicCommandSet:')}
holders = sorted(n for n, a in sets.items() if DISPATCH & set(commands(a)))
chk('C-30: only the four FR_AI_ yard sets hold the crawler dispatch (no human-visible set)',
    holders == sorted('LogicCommandSet:FR_AI_' + s for s in HUMAN_YARDS), holders)
for s in ('FR_AI_NODConstructionYardCommandSet', 'FR_AI_NODConstructionYardPVEGameModeCommandSet'):
    chk(f'C-30: {s} keeps the dispatch last', commands(sets['LogicCommandSet:' + s])[-1] == 'Command_FR_OpeningCrawlerNOD')
for o in ('NODConstructionYard', 'NODConstructionYardPVEGameMode', 'GDIConstructionYard', 'GDIConstructionYardPVEGameMode'):
    chk(f'C-30: GameObject:{o} (CommandSetUpgrade to FR_AI_) byte-identical to 063', eq('GameObject:' + o))
# Drop Zone / Dropship Bay / factories untouched
dz = sorted(n for n in om if any(k in n.lower() for k in ('dropzone', 'dropshipbay', 'techbuildingdropship')) and not n.startswith('SkirmishOpeningMove:'))
chk(f'every Drop Zone / Dropship Bay asset in the stream ({len(dz)}) byte-identical to 063', bool(dz) and all(eq(n) for n in dz), dz)
bay = {n for n in all_names if 'dropshipbay' in n.lower() and n.startswith('GameObject:')}
builders = sorted(n for n, a in nm.items() if n.startswith('LogicCommand:') and refs(a) & bay)
in_sets = sorted(s for s, a in sets.items() if set(commands(a)) & {b.split(':', 1)[1] for b in builders})
chk('the NPC Dropship Bay is not buildable: no command set holds a command that builds it', not in_sets, (builders, in_sets))
for n in ('GameObject:NODWarmechFacility', 'GameObject:NODWarmechFacilityPVEGameMode', 'LogicCommandSet:NODWarmechFacilityCommandSet'):
    chk(f'{n} byte-identical to 063', eq(n) or (n not in nm and n not in om))
gdi_scrin = sorted(n for n in om if n.startswith(('LogicCommandSet:GDI', 'LogicCommandSet:Alien', 'LogicCommandSet:FR_AI_GDI',
                                                  'LogicCommandSet:FSC_Consumed_GDI', 'LogicCommandSet:FSC_Consumed_Alien')))
chk(f'GDI and Scrin command sets ({len(gdi_scrin)}) byte-identical to 063', bool(gdi_scrin) and all(eq(n) for n in gdi_scrin))
g = commands(nm['LogicCommandSet:GDIConstructionYardCommandSet'])
chk('GDI yard slot 4 is its War Factory (Command_ConstructGDIWarfactory)', g[3] == 'Command_ConstructGDIWarfactory', g[:5])
# AI plans
plans = {n: a for n, a in nm.items() if n.startswith('SkirmishOpeningMove:')}
wf_plans = {n for n, a in plans.items() if b'NODDropZone' in a['bin']}  # plan orders are stored as names in the body
wf_orders = sum(plans[n]['bin'].count(b'NODDropZone') for n in wf_plans)
reverted = all(plans[n]['bin'].count(b'NODDropZone') == om[n]['bin'].count(b'NODWarmechFacility') and b'NODWarmechFacility' not in plans[n]['bin']
               and b'NODDropZone' not in om[n]['bin'] for n in wf_plans)
chk('the 14 changed Nod plans order the War Factory again (42 orders, each one a C-15 Warmech order reverted); no other plan changed',
    wf_plans == {'SkirmishOpeningMove:' + p for p in PLANS} and wf_orders == 42 and reverted
    and all(eq(n) for n in plans if n not in wf_plans), (sorted(wf_plans), wf_orders))
ordering = {n for n, a in plans.items() if any('FR_OpeningCrawlerDispatch' in r for r in refs(a)) or b'FR_OpeningCrawlerDispatch' in a['bin']}
chk('32 opening plans still order the crawler dispatch (16 GDI, 16 Nod)', len(ordering) == 32, len(ordering))
for p in ('NODSuperweaponAndMegaUnitRush_FS', 'NODSuperweaponAndMegaUnitRushPVEGameMode_FS'):
    n = 'SkirmishOpeningMove:' + p
    chk(f'{p} unchanged (it never ordered the War Factory)', n not in nm or eq(n))
for suf, s in (('', 'FR_AI_NODConstructionYardCommandSet'), ('PVEGameMode', 'FR_AI_NODConstructionYardPVEGameModeCommandSet')):
    chk(f'AI can build what its plans order: {s} holds Command_NOD_BuildDropZone{suf}', 'Command_NOD_BuildDropZone' + suf in commands(sets['LogicCommandSet:' + s]))
chk('mod.str byte-identical to 063', new_files['data/mod.str'] == old_files['data/mod.str'])
ra_, rb_ = [r['name'] for r in catalog(cand)], [r['name'] for r in catalog(prev)]
chk('archive entry list identical to 063; other entries byte-identical (checked at packaging)', ra_ == rb_ and pkg['other_entries_byte_identical'] == len(ra_) - 11)
r = subprocess.run([sys.executable, 'verify_gameplay.py'], capture_output=True, text=True, cwd=B / 'tools')
chk('verify_gameplay.py passes', r.returncode == 0, (r.stdout + r.stderr)[-600:])
res = {'build': 'compile-112-064', 'archive_sha256': pkg['sha256'], 'passed': not fail, 'failed': fail, 'checks': checks}
(B / 'reports/revision-112-r16-warfactory-validation.json').write_text(json.dumps(res, indent=2))
for c in checks: print('PASS' if c['passed'] else 'FAIL', c['check'], '' if c['passed'] else c['detail'][:400])
print(len(checks), 'checks;', 'ALL PASSED' if not fail else 'FAILED: ' + str(fail))
