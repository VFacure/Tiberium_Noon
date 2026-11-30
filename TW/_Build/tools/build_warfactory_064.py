"""compile-112-064: C-31. Restore the real Nod War Factory in the Nod yard.

EA's internal id for the Nod War Factory is NODDropZone (stock TW cnc3.csf: NAME:NODDropZone = "War Factory"),
built by Command_NOD_BuildDropZone(+PVEGameMode). C-15 (compile-112-056) mistook it for the Firestorm NPC Drop Zone
and removed it; this build puts the command back after Hand of Nod (slot 4) and reverts C-15's 42 AI orders.
The Firestorm NPC Drop Zone / Dropship Bay and every NODDropZone object, command and spawner stay byte-identical.

Incremental merge into the deployed 063 stream (058 rule: new compile vs control compile of git HEAD, no drift):
  compile-112-064/mod_crawler.manifest           new  (mod.xml)           vs compile-112-063/mod_crawler.manifest (HEAD)
  compile-112-064-open/OpeningCrawler042_*        new  (opening plans)     vs compile-112-064-opencontrol (HEAD file)
Taken: 7 Nod yard/crane/consumed/FR_AI_ command sets from the main compile; 14 Nod SkirmishOpeningMove plans from
the opening compile. The opening compile's own copies of the yard sets are NOT taken (assets/ is their source).
"""
import json, shutil, struct
from inventory import B, R, read_manifest
from stream_io import load, write, key
from build_lod_alias_112_055 import build_alias

BUILD = 'compile-112-064'
D = B / BUILD; P = B / 'compile-112-063'
ROOT = D / 'release-root'
SETS = ['NODConstructionYardCommandSet', 'NODConstructionYardPVEGameModeCommandSet', 'FR_AI_NODConstructionYardCommandSet',
        'FR_AI_NODConstructionYardPVEGameModeCommandSet', 'NODCraneCommandSet', 'NODCranePVEGameModeCommandSet',
        'FSC_Consumed_NODConstructionYardCommandSet']
WANT_MAIN = sorted('LogicCommandSet:' + s for s in SETS)
PLANS = ['NODAvatarRush', 'NODBrutalCrane', 'NODBrutalOverlord', 'NODStandardCrane2', 'NODStandardCrane', 'NODVenomRush']
WANT_OPEN = sorted([f'SkirmishOpeningMove:{p}_FS' for p in PLANS] + [f'SkirmishOpeningMove:{p}PVEGameMode_FS' for p in PLANS] +
                   ['SkirmishOpeningMove:NOD_EASY_FS', 'SkirmishOpeningMove:NOD_EASY_PVEGameMode_FS'])
F = ['bin', 'imp', 'relo', 'references', 'type_hash']
same = lambda a, b: all(a[f] == b[f] for f in F)
bh, base = load(B / 'baseline/data/mod.manifest')
_, dep = load(P / 'release-root/data/mod.manifest')
dm = {key(a): a for a in dep}
def delta(newp, oldp, want, ignore=()):
    _, new = load(newp); _, old = load(oldp)
    N = {a['name']: a for a in new if a['bin']}; O = {a['name']: a for a in old if a['bin']}
    ch = sorted(n for n in N if n in O and not same(N[n], O[n]) and n not in ignore)
    assert ch == want, ch
    assert set(N) == set(O), (set(N) ^ set(O))
    for n in ch:
        assert key(O[n]) == key(N[n]) and key(O[n]) in dm, n
        assert same(O[n], dm[key(O[n])]), ('drift: deployed 063 differs from the HEAD control compile', n)
    return {n: N[n] for n in ch}
take = delta(D / 'mod_crawler.manifest', P / 'mod_crawler.manifest', WANT_MAIN)
take.update(delta(B / 'compile-112-064-open/OpeningCrawler042_crawler.manifest',
                  B / 'compile-112-064-opencontrol/OpeningCrawler042_c31control_crawler.manifest', WANT_OPEN,
                  ignore=('LogicCommandSet:NODConstructionYardCommandSet', 'LogicCommandSet:NODConstructionYardPVEGameModeCommandSet')))
result = {key(a): a for a in dep}
for n, a in take.items(): result[key(a)] = a
known = set(result)
for mp in (R / 'references/TW').glob('*.manifest'): known.update(key(a) for a in read_manifest(mp)[1])
basek = {key(a) for a in base}
missing = [(n, f'{t:08x}:{i:08x}') for n, a in take.items() for t, i in a['references']
           if f'{t:08x}:{i:08x}' not in known and f'{t:08x}:{i:08x}' not in basek]
assert not missing, missing
ordered = [result[key(a)] for a in dep]  # nothing added: deployed order kept
U = lambda b, p: struct.unpack_from('<I', b, p)[0]
def offs(blob):
    if not blob: return []
    v = list(struct.unpack('<' + 'I' * (len(blob) // 4), blob)); assert v.pop() == 0xffffffff; return v
for a in ordered:
    if not a['bin']: continue
    for p in offs(a['relo']): assert p + 4 <= len(a['bin']) and 0 < U(a['bin'], p) <= len(a['bin']), (a['name'], 'relo')
    for p in offs(a['imp']): assert p + 4 <= len(a['bin']) and U(a['bin'], p) < len(a['references']), (a['name'], 'imp')
out = ROOT / 'data/mod.manifest'; out.parent.mkdir(parents=True, exist_ok=True)
write(out, ordered, inherited_header=bh)
_, chk = load(out); cm = {key(a): a for a in chk}
tk = {key(a) for a in take.values()}
untouched = sum(1 for a in dep if key(a) not in tk and all(a[f] == cm[key(a)][f] for f in F + ['instance_hash']))
assert untouched == len(dep) - len(take), untouched
for f in ('mod.version', 'mod.str'): shutil.copy2(P / 'release-root/data' / f, ROOT / 'data' / f)
h, n_alias = build_alias(out, ROOT / 'data/mod_l.manifest')
rep = {'build': BUILD, 'method': 'incremental merge into the deployed 063 stream (058 rule: new vs control compile, no drift)',
       'taken_main': WANT_MAIN, 'taken_opening_plans': WANT_OPEN, 'assets_total': len(ordered),
       'unchanged_063_assets_byte_identical': untouched, 'alias_assets': n_alias, 'passed': True}
(B / 'reports/build-warfactory-064.json').write_text(json.dumps(rep, indent=2))
print(json.dumps(rep, indent=1))
