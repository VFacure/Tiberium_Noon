"""C-36 validator: decompile-and-diff compile-noon-005 against compile-noon-004; only the intended assets change.

    python tools/validate_c36.py <previous.big> <new.big>

Checks (named results in reports/c36-validation.json):
  stream    every changed/added/removed gameplay-stream asset is on the C-36 list below; all others byte-identical.
  queues    the compiled crawler queues read back from the stream equal the reviewed C-36 lists
            (reports/command-queue-overrides-c36.json), including the FR_AI_ copies.
  proxies   the two GDI Support Crawler order proxies exist, are not TRANSPORT/HARVESTER, and replace themselves
            with GDIMRT / GDIHarvester; their build commands point at them.
  silos     the six FR_AI_ crawlers carry the one-shot silo seed; the GDI/Nod silo OCLs place GDITiberiumSilo /
            NODTiberiumSilo (never anything else) and are guarded by Upgrade_FR_AIOpeningSilosGiven.
  deploy    the six AI role controllers carry the AI-only deploy power and Brutal triggers.
  icons     Button_UpgradeRailGun and Button_PurchaseAvatarInvisibility resolve to the KW cells chosen in C-36.
  centurion the Centurion's tech row lists CPB and EM Plating once each.
  entries   the BIG entries that differ are the gameplay stream (+ low-detail alias), the CSF (version label and the
            reviewed C-36 tech texts, each exactly as in tech-strings-c36.json),
            mission files that hold a re-linked copy of an asset, the string-hash table (grows by the new names), and
            cdata files renamed by the re-link (every pair byte-identical).
"""
import sys, json, struct, tempfile, re
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; sys.path.insert(0, str(F / 'tools'))
from archive_utils import catalog
from stream_io import load
from build_kw_localization import parse_csf

old_big, new_big = Path(sys.argv[1]), Path(sys.argv[2])
def stream(big):
    cat = {r['name'].replace('\\', '/'): r for r in catalog(big)}; tmp = Path(tempfile.mkdtemp())
    with big.open('rb') as f:
        for ext in ('manifest', 'bin', 'imp', 'relo'):
            r = cat['data/static_mod.' + ext]; f.seek(r['offset']); (tmp / ('static_mod.' + ext)).write_bytes(f.read(r['size']))
    h, aa = load(tmp / 'static_mod.manifest')
    return cat, {a['name']: a for a in aa}
oc, old = stream(old_big); nc, new = stream(new_big)
names = {}
for a in new.values(): names[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
for p in sorted((B / 'reference/KW').glob('*.manifest')):
    from manifest import read_manifest
    for a in read_manifest(p)[1]: names.setdefault((int(a['type_id'], 16), int(a['instance_id'], 16)), a['name'])

C36_CHANGED = {f'LogicCommandSet:{s}' for s in [
    'FSC_GDISupportCrawler_StructureAircraftCommandSet', 'FR_AI_FSC_GDISupportCrawler_StructureAircraftCommandSet',
    'FSC_GDIDefensiveCrawler_DeployedCommandSet', 'FR_AI_FSC_GDIDefensiveCrawler_DeployedCommandSet',
    'FSC_NODDefensiveCrawler_DeployedCommandSet', 'FR_AI_FSC_NODDefensiveCrawler_DeployedCommandSet']}
C36_CHANGED |= {f'LogicCommandSet:FR_AIControllerCommands{f}{r}' for f in ('GDI', 'NOD') for r in ('Offensive', 'Defensive', 'Support')}
C36_CHANGED |= {f'GameObject:FR_AIController{f}{r}' for f in ('GDI', 'NOD') for r in ('Offensive', 'Defensive', 'Support')}
C36_CHANGED |= {f'GameObject:FR_AI_FSC_{f}{r}' for f in ('GDI', 'NOD') for r in ('OffensiveCrawler_Deployed', 'DefensiveCrawler_Deployed', 'SupportCrawler_StructureAircraft')}
C36_CHANGED |= {'GameObject:FSC_NODCenturion', 'PackedTextureImage:Button_UpgradeRailGun', 'PackedTextureImage:Button_PurchaseAvatarInvisibility'}
C36_ADDED = {'GameObject:FSC_SupportCrawlerOrder_GDIMRT', 'GameObject:FSC_SupportCrawlerOrder_GDIHarvester',
             'LogicCommand:Command_FSC_SupportCrawlerOrder_GDIMRT', 'LogicCommand:Command_FSC_SupportCrawlerOrder_GDIHarvester',
             'UpgradeTemplate:Upgrade_FR_AIOpeningSilosGiven', 'UpgradeTemplate:Upgrade_FSC_SupportCrawlerOrderDeliver',
             'GameObject:FR_AIOpeningSilosMarker'}
for f in ('GDI', 'NOD'):
    C36_ADDED.add(f'ObjectCreationList:FR_OCL_AIOpeningSilos{f}')
    for k in 'ABCD': C36_ADDED |= {f'ObjectCreationList:FR_OCL_AIOpeningSiloPair{f}{k}', f'GameObject:FR_AIOpeningSiloPattern{f}{k}'}
    for r in ('Offensive', 'Defensive', 'Support'): C36_ADDED |= {f'SpecialPowerTemplate:SpecialPower_FR_AIDeploy{f}{r}', f'LogicCommand:Command_FR_AIDeploy{f}{r}'}

res = {}
changed = sorted(n for n in old.keys() & new.keys() if any(old[n][k] != new[n][k] for k in ('bin', 'imp', 'relo')) or old[n]['references'] != new[n]['references'])
added = sorted(new.keys() - old.keys()); removed = sorted(old.keys() - new.keys())
unexpected = [n for n in changed if n not in C36_CHANGED] + [n for n in added if n not in C36_ADDED] + removed
res['stream'] = {'passed': not unexpected and set(added) == C36_ADDED, 'changed': changed, 'added': added, 'removed': removed,
                 'unexpected': unexpected, 'missing_added': sorted(C36_ADDED - set(added)),
                 'unchanged_from_list': sorted(C36_CHANGED - set(changed)), 'equal': len(old.keys() & new.keys()) - len(changed)}

def queue(name):
    a = new['LogicCommandSet:' + name]; n, p = struct.unpack_from('<II', a['bin'], 4)
    return [names[tuple(a['references'][struct.unpack_from('<I', a['bin'], p + 4 * i)[0]])].split(':', 1)[1] for i in range(n)]
ov = json.loads((F / 'reports/command-queue-overrides-c36.json').read_text())['overrides']
bad = [{'queue': r['queue'], 'want': r['after_commands'], 'got': queue(r['queue'])} for r in ov if queue(r['queue']) != r['after_commands']]
res['queues'] = {'passed': not bad, 'checked': len(ov), 'bad': bad}

src = (B / 'source/kw-generated/CrawlerAI.xml').read_text(encoding='utf-8')
def obj(i): m = re.search(r'<GameObject id="%s"(.*?)</GameObject>' % i, src, re.S); return m.group(0) if m else ''
px = {}
for real in ('GDIMRT', 'GDIHarvester'):
    o = obj('FSC_SupportCrawlerOrder_' + real); kind = re.search(r'KindOf="([^"]*)"', o).group(1).split()
    a = new.get('LogicCommand:Command_FSC_SupportCrawlerOrder_' + real)
    px[real] = {'kindof_ok': 'TRANSPORT' not in kind and 'HARVESTER' not in kind and 'VEHICLE' in kind,
                'replaces_with_real': f'<ReplacementTemplate>{real}</ReplacementTemplate>' in o,
                'command_targets_proxy': bool(a) and names.get(tuple(a['references'][0])) == 'GameObject:FSC_SupportCrawlerOrder_' + real}
res['proxies'] = {'passed': all(all(v.values()) for v in px.values()), 'detail': px}

si = {}
for f, silo in (('GDI', 'GDITiberiumSilo'), ('NOD', 'NODTiberiumSilo')):
    pairs = re.findall(r'<ObjectCreationList id="FR_OCL_AIOpeningSiloPair%s[ABCD]">(.*?)</ObjectCreationList>' % f, src, re.S)
    made = {x for p in pairs for x in re.findall(r'<CreateObject>([^<]*)</CreateObject>', p)}
    main = re.search(r'<ObjectCreationList id="FR_OCL_AIOpeningSilos%s">(.*?)</ObjectCreationList>' % f, src, re.S).group(1)
    seeds = sum(1 for r in ('OffensiveCrawler_Deployed', 'DefensiveCrawler_Deployed', 'SupportCrawler_StructureAircraft')
                if f'OCL="FR_OCL_AIOpeningSilos{f}" MinDelay="500" MaxDelay="500" Amount="1"' in obj(f'FR_AI_FSC_{f}{r}'))
    si[f] = {'pairs': len(pairs), 'two_per_pair': all(p.count(f'<CreateObject>{silo}</CreateObject>') == 2 for p in pairs),
             'only_silos': made == {silo}, 'guarded': '<ForbiddenUpgrade>Upgrade_FR_AIOpeningSilosGiven</ForbiddenUpgrade>' in main,
             'crawlers_seeding': seeds}
res['silos'] = {'passed': all(v['pairs'] == 4 and v['two_per_pair'] and v['only_silos'] and v['guarded'] and v['crawlers_seeding'] == 3 for v in si.values()), 'detail': si}

dp = {}
for f in ('GDI', 'NOD'):
    for r in ('Offensive', 'Defensive', 'Support'):
        o = obj(f'FR_AIController{f}{r}')
        dp[f + r] = {'power': f'SpecialPowerTemplate="SpecialPower_FR_AIDeploy{f}{r}"' in o, 'ai_hook': f'CommandButtonName="Command_FR_AIDeploy{f}{r}"' in o,
                     'brutal': '<TriggeredBy>Upgrade_BrutalAIMultiPlayer</TriggeredBy>' in o and '<TriggeredBy>Upgrade_BrutalAISinglePlayer</TriggeredBy>' in o}
res['deploy'] = {'passed': all(all(v.values()) for v in dp.values()), 'detail': dp}

def img(n):
    a = new['PackedTextureImage:' + n]; v = struct.unpack_from('<9I', a['bin'])
    return {'texture': names.get(tuple(a['references'][0])), 'x': v[4], 'y': v[5]}
ic = {'Button_UpgradeRailGun': img('Button_UpgradeRailGun'), 'Button_PurchaseAvatarInvisibility': img('Button_PurchaseAvatarInvisibility')}
res['icons'] = {'passed': ic['Button_UpgradeRailGun'] == {'texture': 'Texture:PackedImages_022', 'x': 133, 'y': 133}
                and ic['Button_PurchaseAvatarInvisibility'] == {'texture': 'Texture:PackedImages_016', 'x': 67, 'y': 133}, 'detail': ic}

cen = (B / 'source/kw-converted/render_GameObject_NODCenturion.xml').read_text(encoding='utf-8')
rows = re.findall(r'<DisplayUpgrade>([^<]*)</DisplayUpgrade>', cen)
res['centurion'] = {'passed': rows == ['Upgrade_NodTechCenterChargedParticleBeam', 'Upgrade_FSC_NODElectromagneticPlating'], 'display': rows}

def body(cat, big, n):
    r = cat[n]
    with big.open('rb') as f: f.seek(r['offset']); return f.read(r['size'])
ent_changed = sorted(n for n in oc.keys() & nc.keys() if oc[n]['size'] != nc[n]['size'] or body(oc, old_big, n) != body(nc, new_big, n))
ok_entry = lambda n: n.startswith('data/static_mod') or n.startswith('data/static_l_mod') or n == 'cnc3.csf' or n.startswith('data/maps/')
_, l0 = parse_csf(body(oc, old_big, 'cnc3.csf')); _, l1 = parse_csf(body(nc, new_big, 'cnc3.csf'))
csf_diff = sorted(k for k in {k for k, _ in l0} | {k for k, _ in l1} if dict(l0).get(k) != dict(l1).get(k))
# CSF: only the version label and the reviewed C-36 tech texts (tech-strings-c36.json), each exactly as approved.
tech = json.loads((F / 'tech-strings-c36.json').read_text(encoding='utf-8'))['set']
d1 = dict(l1); d0 = dict(l0)
tech_ok = all(d0.get(k, [(0, None)])[0][1] == r['before'] and d1.get(k, [(0, None)])[0][1] == r['after'] for k, r in tech.items())
csf_ok = sorted(csf_diff) == sorted(['Version:Format2', *tech]) and tech_ok
# Every build re-links: cdata files are named after the stream's manifest hash, so they are renamed with the same
# bytes (paired here by their first three name fields); every pair must be byte-identical.
ckey = lambda n: '.'.join(n.rsplit('/', 1)[-1].split('.')[:3])
gone = {ckey(n): n for n in oc.keys() - nc.keys() if n.endswith('.cdata')}
came = [n for n in nc.keys() - oc.keys() if n.endswith('.cdata')]
pairs_ok = sum(1 for n in came if ckey(n) in gone and body(nc, new_big, n) == body(oc, old_big, gone[ckey(n)]))
other_ar = sorted(n for n in nc.keys() ^ oc.keys() if not n.endswith('.cdata'))
# The string-hash table gains the names of the C-36 objects; it may only grow.
sh = 'data/stringhashes.bin'; sh_growth = nc[sh]['size'] - oc[sh]['size']
bad_changed = [n for n in ent_changed if not (ok_entry(n) or n.startswith('data/stringhashes.'))]
res['entries'] = {'passed': not bad_changed and not other_ar and pairs_ok == len(gone) == len(came) and sh_growth > 0 and csf_ok,
                  'changed': ent_changed, 'unexplained_changed': bad_changed, 'other_added_or_removed': other_ar,
                  'cdata_renamed': len(came), 'cdata_renamed_byte_identical': pairs_ok,
                  'stringhashes_growth_bytes': sh_growth, 'csf_labels_changed': len(csf_diff), 'csf_tech_labels_as_approved': tech_ok}
res['passed'] = all(v['passed'] for v in res.values() if isinstance(v, dict))
(F / 'reports/c36-validation.json').write_text(json.dumps(res, indent=1))
for k, v in res.items():
    if isinstance(v, dict): print(f'{k:10s}', 'PASS' if v['passed'] else 'FAIL')
print('ALL PASS' if res['passed'] else 'FAILED'); sys.exit(0 if res['passed'] else 1)
