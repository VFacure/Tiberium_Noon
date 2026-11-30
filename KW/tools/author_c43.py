"""C-43 (KW 0.1.10): the owner's tweak lists of 2026-11-21 and the queue-order review (docs/BALANCE_0.1.10.md,
docs/QUEUE_ORDER.md).

    python tools/author_c43.py            dry run: checks every anchor, prints what would change, writes nothing
    python tools/author_c43.py --write    applies every edit once (each old text is asserted first)

Frozen inputs (_Build/inputs/tw-golden) are never edited: an asset that lives there and has to change gets a converted
copy in _Build/source/kw-converted/c43_<file>.xml, registered in reports/source-conversion-map.json, the way the KW
conversion already redirects golden assets. Writes:
  _Build/source/kw-generated/TweaksC43.xml     the ground-Mantis build command, the Scrin requisition money object
  reports/c43-authoring.json                   every file with before/after sha256, every object edit
  reports/c43-approved-fields.json             every changed gameplay field, for validate_gameplay_source_parity.py
  reports/command-queue-overrides-c43.json     every changed command set, for the queue validators
  reports/queue-order-c43.json                 the master order per faction and tab, before/after of every queue
  tech-strings-c43.json                        whole-label text edits, applied by build_kw_localization.py
"""
from pathlib import Path
import sys, json, hashlib, re, shutil, collections, xml.etree.ElementTree as E
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; S = B / 'source'; C = S / 'kw-converted'
sys.path.insert(0, str(F / 'tools'))
from kw_source_resolve import resolve, INDEX, CONV
from manifest import read_manifest
from build_kw_localization import parse_csf
import c43_queues as Q
WRITE = '--write' in sys.argv
BS = chr(92)
GEN = S / 'kw-generated/TweaksC43.xml'
CRAWLER_AI = S / 'kw-generated/CrawlerAI.xml'
CONV_PATH = B / 'reports/source-conversion-map.json'
conv_map = json.loads(CONV_PATH.read_text())
edits = {}; log = []; new_conv = {}


def text(p):
    p = Path(p); return edits[p][1] if p in edits else p.read_text(encoding='utf-8')


def put(p, new):
    p = Path(p); edits[p] = (edits[p][0] if p in edits else p.read_text(encoding='utf-8'), new)


def writable(key):
    """The file the build compiles `key` from; a golden file is first copied to kw-converted (registered in the map)."""
    p = resolve(key); assert p is not None and p.exists(), key
    rel = str(p.relative_to(B))
    if rel.startswith('inputs' + BS + 'tw-golden'):
        q = C / ('c43_' + p.name)
        if q not in edits: edits[q] = (None, p.read_text(encoding='utf-8'))
        new_conv[rel] = str(q.relative_to(B)); return q
    return p


def span(s, tag, oid):
    m = re.search(r'<%s id="%s"[\s>/]' % (tag, re.escape(oid)), s); assert m, (tag, oid)
    head_end = s.index('>', m.start())
    if s[head_end - 1] == '/': return m.start(), head_end + 1
    end = s.index('</%s>' % tag, m.start()) + len('</%s>' % tag); return m.start(), end


def edit(key, fn, why, p=None):
    tag, oid = key.split(':', 1); p = p or writable(key)
    s = text(p); a, b = span(s, tag, oid); body = s[a:b]; new = fn(body)
    assert new != body, (key, 'no change'); put(p, s[:a] + new + s[b:]); log.append((key, why))


def sub1(body, old, new, count=1):
    assert body.count(old) == count, (old[:120], body.count(old)); return body.replace(old, new)


def attr_times(body, elem, attr, factor, fmt='{:g}'):
    """Multiply attr on every <elem ...> in body; returns (new body, [(old, new)])."""
    ch = []
    def f(m):
        tag = m.group(0); a = re.search(r'\s%s="([^"]+)"' % attr, tag); assert a, (elem, attr, tag[:100])
        old = a.group(1); val = float(old) * factor; new = fmt.format(round(val, 4))
        ch.append((old, new)); return tag[:a.start(1)] + new + tag[a.end(1):]
    nb = re.sub(r'<%s\b[^>]*>' % elem, f, body); assert ch, (elem, attr); return nb, ch


values = []  # (asset, field, before, after) for the balance doc


# =========================================================== 1 + 3: Zone Lancer / Zone Defender damage
def lancer(body):
    body = sub1(body, 'Damage="825"', 'Damage="660"'); values.append(('FSC_GDIZoneLancerLaserRefractor', 'DamageNugget Damage', '825', '660'))
    body = sub1(body, 'DamageType="CANNON"', 'DamageType="LASER"'); values.append(('FSC_GDIZoneLancerLaserRefractor', 'DamageNugget DamageType', 'CANNON', 'LASER'))
    return body
edit('WeaponTemplate:FSC_GDIZoneLancerLaserRefractor', lancer, 'C-43 items 1+3: LASER, damage x0.8')
DEF_DAMAGE = '210.375'  # = 330 DPS per squad (Lancer 2 x 660 / 4.0 s) x 2.55 s / 4 soldiers; see docs/BALANCE_0.1.10.md


def defender(body):
    body = sub1(body, 'Damage="135"', 'Damage="%s"' % DEF_DAMAGE); values.append(('GDIZoneDefenderSonicCannonWarhead', 'DamageNugget Damage', '135', DEF_DAMAGE))
    body = sub1(body, 'DamageType="CANNON"', 'DamageType="BLAST"'); values.append(('GDIZoneDefenderSonicCannonWarhead', 'DamageNugget DamageType', 'CANNON', 'BLAST'))
    for sc, inc, exc in [('35%', 'STRUCTURE', 'TIBERIUM_BASED'), ('50%', 'STRUCTURE TIBERIUM_BASED', ''),
                         ('150%', 'INFANTRY TIBERIUM_BASED', ''), ('150%', 'VEHICLE TIBERIUM_BASED', '')]:
        blk = re.search(r'\s*<DamageScalarDetails Scalar="%s">\s*<Filter Rule="NONE" Relationship="" Alignment="NONE" Include="%s" Exclude="%s" />\s*</DamageScalarDetails>' % (re.escape(sc), inc, exc), body)
        assert blk, (sc, inc); body = body[:blk.start()] + body[blk.end():]
        values.append(('GDIZoneDefenderSonicCannonWarhead', 'DamageScalarDetails %s (%s%s)' % (inc, '' if not exc else 'not ' + exc, ''), sc, 'removed (100%)'))
    assert 'Include="TIBERIUM"' in body
    return body
edit('WeaponTemplate:GDIZoneDefenderSonicCannonWarhead', defender, 'C-43 items 1+3: BLAST, damage equalised with the Lancer')

# =========================================================== 5: numbers
for w in ('GDIFalconRocketWeapon', 'GDIFalconThermobaricRocketWeapon'):
    def falcon(body, w=w):
        out = body; n = 0
        for el in ('PreAttackDelay', 'FiringDuration', 'ClipReloadTime'):
            if re.search(r'<%s\b' % el, out):
                for at in ('MinSeconds', 'MaxSeconds'):
                    def f(m, at=at, el=el):
                        old = m.group(1); new = '{:g}s'.format(round(float(old[:-1]) / 1.5, 4)); values.append((w, el + ' ' + at, old, new)); return '%s="%s"' % (at, new)
                    seg = re.search(r'<%s\b[^>]*>' % el, out); tag = seg.group(0)
                    nt = re.sub(r'%s="([0-9.]+s)"' % at, f, tag); out = out.replace(tag, nt, 1); n += 1
        m = re.search(r'DelayBetweenShots="([0-9.]+)s?"', out)
        if m and float(m.group(1)) > 0: raise AssertionError('DelayBetweenShots present: extend the Falcon edit')
        assert n; return out
    edit('WeaponTemplate:' + w, falcon, 'C-43 item 5: Falcon fire rate x1.5 (every firing delay / 1.5)')

for w in ('FSC_GDIArbalestGravityLaserA', 'FSC_GDIArbalestGravityLaserB', 'FSC_GDIArbalestHeatRayA', 'FSC_GDIArbalestHeatRayB'):
    def arb(body, w=w):
        def f(m):
            old = m.group(1); new = '{:g}'.format(round(float(old) * 1.2, 4)); values.append((w, 'DamageNugget Damage', old, new)); return m.group(0).replace('Damage="%s"' % old, 'Damage="%s"' % new)
        nb, k = re.subn(r'<DamageNugget\b[^>]*?\sDamage="([0-9.]+)"', f, body); assert k, w; return nb
    edit('WeaponTemplate:' + w, arb, 'C-43 item 5: GDI Resonator (Arbalest) damage x1.2')

for o in ('GDITiberiumSilo', 'NODTiberiumSilo'):
    def silo(body, o=o):
        body = sub1(body, 'Capacity="6000"', 'Capacity="12000"'); values.append((o, 'DistributedMoney Capacity', '6000', '12000'))
        body = sub1(body, 'MaxHealth="6000"', 'MaxHealth="24000"'); values.append((o, 'ActiveBody MaxHealth', '6000', '24000'))
        return body
    edit('GameObject:' + o, silo, 'C-43 item 5: silo storage x2, health x4')
for o in ('GDIArmadillo', 'GDIArmadilloDeployed'):
    edit('GameObject:' + o, lambda b, o=o: (values.append((o, 'ActiveBody MaxHealth', '3400', '5100')), sub1(b, 'MaxHealth="3400"', 'MaxHealth="5100"'))[1], 'C-43 item 5: Armadillo health x1.5')
edit('GameObject:FSC_NODWidow', lambda b: (values.append(('FSC_NODWidow', 'ActiveBody MaxHealth', '8000', '16000')), sub1(b, 'MaxHealth="8000"', 'MaxHealth="16000"'))[1], 'C-43 item 5: Widow health x2')

# =========================================================== 9: crawler construction range halved
CRAWLERS = ['FSC_%s%sCrawler_%s' % (f, r, 'StructureAircraft' if r == 'Support' else 'Deployed') for f in ('GDI', 'NOD') for r in ('Defensive', 'Offensive', 'Support')]
for o in CRAWLERS:
    edit('GameObject:' + o, lambda b, o=o: (values.append((o, 'ProjectedBuildabilityInfo Radius', '500', '250')), sub1(b, '<ProjectedBuildabilityInfo Radius="500"', '<ProjectedBuildabilityInfo Radius="250"'))[1], 'C-43 item 9: construction range / 2')
    edit('GameObject:FR_AI_' + o, lambda b, o=o: (values.append(('FR_AI_' + o, 'ProjectedBuildabilityInfo Radius', '500', '250')), sub1(b, '<ProjectedBuildabilityInfo Radius="500"', '<ProjectedBuildabilityInfo Radius="250"'))[1], 'C-43 item 9: construction range / 2 (AI copy)', p=CRAWLER_AI)

# =========================================================== 8: the AI opening silos placed by the power-plant dispatch itself
SILO = {'GDI': 'GDITiberiumSilo', 'NOD': 'NODTiberiumSilo'}
for f in ('GDI', 'NOD'):
    def dispatch(body, f=f):
        old = '      <ForbiddenUpgrade>Upgrade_FSC_FreeCrawlerChosen</ForbiddenUpgrade>\n    </CreateObject>\n  </ObjectCreationList>'
        nug = ''.join('''    <CreateObject Count="1" Options="IGNORE_COMMANDPOINT_LIMIT" Disposition="ON_GROUND_ALIGNED">
      <CreateObject>%s</CreateObject>
      <Offset x="-110" y="%s" z="0" />
      <ForbiddenUpgrade>Upgrade_FR_CampaignAIBlocked</ForbiddenUpgrade>
      <ForbiddenUpgrade>Upgrade_FSC_FreeCrawlerChosen</ForbiddenUpgrade>
      <ForbiddenUpgrade>Upgrade_FR_AIOpeningSilosGiven</ForbiddenUpgrade>
    </CreateObject>
''' % (SILO[f], y) for y in ('75', '-75'))
        marker = '''    <CreateObject Count="1" Options="IGNORE_COMMANDPOINT_LIMIT" Disposition="LIKE_EXISTING">
      <CreateObject>FR_AIOpeningSilosMarker</CreateObject>
      <ForbiddenUpgrade>Upgrade_FR_CampaignAIBlocked</ForbiddenUpgrade>
      <ForbiddenUpgrade>Upgrade_FSC_FreeCrawlerChosen</ForbiddenUpgrade>
    </CreateObject>
'''
        return sub1(body, old, '      <ForbiddenUpgrade>Upgrade_FSC_FreeCrawlerChosen</ForbiddenUpgrade>\n    </CreateObject>\n' + nug + marker + '  </ObjectCreationList>')
    edit('ObjectCreationList:FR_OCL_SelectInitialCrawler' + f, dispatch, 'C-43 item 8: two silos with the opening crawler (TW B-07 method), marker so the C-36 chain cannot add two more', p=CRAWLER_AI)

# =========================================================== A, B, E: prerequisites
for o, up in (('FSC_GDIMammothTank_EP1', 'Upgrade_FSC_GDIOrbitalCommandUplink_Vehicle'), ('FSC_NODEiffel', 'Upgrade_FSC_NODSubterraneanOperationsUplink_Vehicle')):
    def drop(b, up=up, o=o):
        values.append((o, 'GameDependency NeededUpgrade', up, 'removed (not buildable; delivered by its support power)'))
        return sub1(b, '    <GameDependency>\n      <NeededUpgrade>%s</NeededUpgrade>\n    </GameDependency>\n' % up, '')
    edit('GameObject:' + o, drop, 'C-43 A: no longer buildable; uplink prerequisite removed')
for o in ('FSC_GDIRhino', 'FSC_GDIThunderhead'):
    def lab(b, o=o):
        values.append((o, 'GameDependency', 'NeededUpgrade Upgrade_FSC_GDIOrbitalCommandUplink_Infantry', 'RequiredObject GDIAdvancedLab'))
        return sub1(b, '    <GameDependency>\n      <NeededUpgrade>Upgrade_FSC_GDIOrbitalCommandUplink_Infantry</NeededUpgrade>\n    </GameDependency>\n',
                    '    <GameDependency>\n      <RequiredObject>GDIAdvancedLab</RequiredObject>\n    </GameDependency>\n')
    edit('GameObject:' + o, lab, 'C-43 E: requires the Advanced Battle Lab instead of the uplink')
def mantis_dep(b):
    values.append(('FSC_NODMantis', 'GameDependency', '(none)', 'NeededUpgrade Upgrade_FSC_NODSubterraneanOperationsUplink_Infantry'))
    m = re.search(r'\n    <ArmorSet ', b); assert m
    return b[:m.start()] + '\n    <GameDependency>\n      <NeededUpgrade>Upgrade_FSC_NODSubterraneanOperationsUplink_Infantry</NeededUpgrade>\n    </GameDependency>' + b[m.start():]
edit('GameObject:FSC_NODMantis', mantis_dep, 'C-43 B: the ground Mantis needs the Defensive uplink')

# B: the aerial Mantis is deleted; its last references move to the ground Mantis
def rec(b):
    return sub1(b, 'Object="NODMantis" Cost="525" Tier="1" Maximum="50" PopCount="2" DisplayName="Name:NODMantis" Description="Desc:NODMantis" TypeDescription="Type:NODMantis" ButtonImage="Portrait_NODMantis"',
                'Object="FSC_NODMantis" Cost="525" Tier="1" Maximum="50" PopCount="2" DisplayName="Name:FSC_CallinUnit_FSC_NODMantis" Description="Desc:FSC_CallinUnit_FSC_NODMantis" TypeDescription="Type:FSC_NODMantis" ButtonImage="Portrait_NODWodTank"')
p = S / 'kw-generated/StrategicRecruitment.xml'; s = text(p); assert s.count('Object="NODMantis"') == 1
put(p, rec(s)); log.append(('StrategicRecruitment:NODMantis', 'C-43 B: Global Conquest strike-force element -> ground Mantis'))
p = resolve('AIStrategicStateDefinition:NODIsolation_FS'); s = text(p); assert s.count('UnitName="NODMantis"') == 1
put(p, s.replace('UnitName="NODMantis"', 'UnitName="FSC_NODMantis"')); log.append(('AIStrategicStateDefinition:NODIsolation_FS', 'C-43 B: unit preference -> ground Mantis'))

# D: Scrin starting-money spell +10000 (its own money object; GDI and Nod keep 5000)
edit('ObjectCreationList:OCL_FSC_EmergencyRequisitionsAlien', lambda b: sub1(b, '<CreateObject>FSC_SupplyClickMoney</CreateObject>', '<CreateObject>FSC_C43_SupplyClickMoneyAlien</CreateObject>'), 'C-43 D: Scrin requisition money object')
money = resolve('GameObject:FSC_SupplyClickMoney').read_text(encoding='utf-8')
a, b = span(money, 'GameObject', 'FSC_SupplyClickMoney'); money = money[a:b]
assert money.count('DepositAmount="5000"') == 1 and 'DepositInterval="1s"' in money and 'MinLifetime="1.5s"' in money
money = money.replace('id="FSC_SupplyClickMoney"', 'id="FSC_C43_SupplyClickMoneyAlien"').replace('DepositAmount="5000"', 'DepositAmount="10000"')
values.append(('FSC_C43_SupplyClickMoneyAlien (copy of FSC_SupplyClickMoney)', 'AutoDepositUpdate DepositAmount', '5000', '10000'))

# =========================================================== command sets
man = read_manifest(B / 'candidate/data/static_mod.manifest')[1]
SRC = {a['name'].split(':', 1)[1]: a['source'] for a in man if a['name'].startswith('LogicCommandSet:')}
sets0, cmds = Q.stream_tables(B / 'candidate/data/static_mod.manifest')
MANTIS_CMD = 'Command_C43_ConstructFSC_NODMantis'
cmds = dict(cmds); cmds[MANTIS_CMD] = 'FSC_NODMantis'
sets = {k: list(v) for k, v in sets0.items()}


def setfile(name):
    src = SRC[name]
    if src.startswith('kw-generated/'): return S / src
    return writable('LogicCommandSet:' + name)


def units(lst):
    return [c for c in lst if c in cmds and Q.BUILD.search(c) and Q.info(Q.real(cmds[c]))[1] in Q.UNIT_TABS]


def remove(names, cmd):
    for n in names:
        assert cmd in sets[n], (n, cmd); sets[n].remove(cmd)


def add_after(n, cmd, anchor):
    assert cmd not in sets[n], (n, cmd); sets[n].insert(sets[n].index(anchor) + 1, cmd)


AI = lambda n: 'FR_AI_' + n
GDI_OFF, NOD_OFF = 'FSC_GDIOffensiveCrawler_DeployedCommandSet', 'FSC_NODOffensiveCrawler_DeployedCommandSet'
GDI_DEF, NOD_DEF = 'FSC_GDIDefensiveCrawler_DeployedCommandSet', 'FSC_NODDefensiveCrawler_DeployedCommandSet'
GDI_SUP, NOD_SUP = 'FSC_GDISupportCrawler_StructureAircraftCommandSet', 'FSC_NODSupportCrawler_StructureAircraftCommandSet'
# A: Mammoth Tank MK.II and Eiffel leave every queue
for cmd, where in (('Command_FSC_Construct_GDIMammothTank_EP1', ['GDIWarFactoryCommandSet', 'GDIWarFactoryPVEGameModeCommandSet', 'GDIReclamatorHubCommandSet', 'GDIReclamatorHubPVEGameModeCommandSet', GDI_OFF, AI(GDI_OFF)]),
                   ('Command_FSC_Construct_NODEiffel', ['NODDropZoneCommandSet', 'NODDropZonePVEGameModeCommandSet', 'NODWarmechFacilityCommandSet', 'NODWarmechFacilityPVEGameModeCommandSet', NOD_OFF, AI(NOD_OFF)])):
    assert sorted(where) == sorted(k for k, v in sets.items() if cmd in v), (cmd, [k for k, v in sets.items() if cmd in v])
    remove(where, cmd)
# C: the epics leave the Offensive Crawlers (hub / Warmech Facility keep them)
for cmd in ('Command_ConstructGDIMarv', 'Command_ConstructGDIMammothMK2'): remove([GDI_OFF, AI(GDI_OFF)], cmd)
for cmd in ('Command_ConstructNODRedeemer', 'Command_ConstructNODDarkTwilight'): remove([NOD_OFF, AI(NOD_OFF)], cmd)
# E: Rhino and Thunderhead only at the Reclamator Hub
for cmd in ('Command_FSC_Regular_GDIRhino', 'Command_FSC_Regular_GDIThunderhead'):
    remove([k for k, v in sets.items() if cmd in v], cmd)
    for n in ('GDIReclamatorHubCommandSet', 'GDIReclamatorHubPVEGameModeCommandSet'): add_after(n, cmd, units(sets[n])[-1])
# B: the aerial Mantis goes; the ground Mantis joins the Nod Defensive Crawler (Dropship Bay follows below)
for k in [k for k, v in sets.items() if 'Command_ConstructNODMantis' in v]: sets[k].remove('Command_ConstructNODMantis')
for n in (NOD_DEF, AI(NOD_DEF)): add_after(n, MANTIS_CMD, units(sets[n])[-1])
# D: carrier and warship at the Mobile Warp Beacon
for n in ('AlienMobileWarpBeaconCommandSet', 'AlienMobileWarpBeaconPVEGameModeCommandSet'):
    u = units(sets[n])[-1]
    add_after(n, 'Command_ConstructAlienPlanetaryAssaultCarrier', u); add_after(n, 'Command_ConstructAlienDevastatorWarship', u)
# 6: Combat Support Airfields next to the silos of the Support Crawlers; 7: walls next to the silos of every crawler
for f, silo_cmd, wall, air in (('GDI', 'Command_ConstructGDITiberiumSilo', 'Command_ConstructGDIWallHub', 'Command_ConstructGDIAirSupport'),
                               ('NOD', 'Command_NOD_BuildTiberiumSilo', 'Command_NOD_BuildWallHub', 'Command_ConstructNODAirSupport')):
    for r in ('Defensive', 'Offensive', 'Support'):
        n = 'FSC_%s%sCrawler_%sCommandSet' % (f, r, 'StructureAircraft' if r == 'Support' else 'Deployed')
        for m in (n, AI(n)):
            add_after(m, wall, silo_cmd)
            if r == 'Support': add_after(m, air, silo_cmd)
# 2: the Dropship Bay builds exactly the Defensive Crawler's units, in its order
for bay, dc in (('GDIDropshipBayCommandSet', GDI_DEF), ('NODDropshipBayCommandSet', NOD_DEF)):
    keep = [c for c in sets[bay] if c not in units(sets[bay])]
    first = next(i for i, c in enumerate(sets[bay]) if c in units(sets[bay]))
    rest = [c for c in keep if sets[bay].index(c) < first]
    sets[bay] = rest + units(sets[dc]) + [c for c in keep if c not in rest]

# third order: every unit tab of every queue follows the master order
membership = {k: (sorted(units(sets0[k])), sorted(units(v))) for k, v in sets.items() if k in sets0}
master = Q.master_order(sets, cmds)
before_order = {k: list(v) for k, v in sets.items()}
for k, lst in sets.items():
    if k in Q.SKIP: continue
    ent = Q.build_entries(lst, cmds); by = collections.defaultdict(list)
    for i, c, o, side, tab in ent: by[tab].append((i, c, o, side))
    for tab, row in by.items():
        sides = []
        for _, _, _, sd in row:
            if sd not in sides: sides.append(sd)
        def key(r):
            o = Q.real(r[2]); m = master[(r[3], tab)]
            return (not Q.is_vanilla(o), sides.index(r[3]), m.index(o))
        for (i, _, _, _), (_, c, _, _) in zip(row, sorted(row, key=key)): lst[i] = c
bad = Q.check(sets, cmds, master)
assert not bad, bad[:10]

# apply the command set changes to their files
queues = []
for k in sorted(sets):
    if sets[k] == sets0.get(k): continue
    p = setfile(k); s = text(p); a, b = span(s, 'LogicCommandSet', k); body = s[a:b]
    old = re.findall(r'<Cmd>([^<]*)</Cmd>', body); assert old == sets0[k], (k, 'source and compiled differ')
    ind = re.search(r'\n(\s*)<Cmd>', body).group(1)
    head = body[:body.index('<Cmd>')].rstrip(' ')
    new = head + ''.join('%s<Cmd>%s</Cmd>\n' % (ind, c) for c in sets[k]) + body[body.rindex('</Cmd>') + len('</Cmd>\n'):]
    put(p, s[:a] + new + s[b:])
    queues.append({'queue': k, 'file': str(p.relative_to(F)), 'before_commands': sets0[k], 'after_commands': sets[k],
                   'removed_commands': sorted(set(sets0[k]) - set(sets[k])), 'added_commands': sorted(set(sets[k]) - set(sets0[k]))})

gen = ('<?xml version="1.0" encoding="utf-8"?>\n<AssetDeclaration xmlns="uri:ea.com:eala:asset">\n'
       '  <!-- C-43 (tools/author_c43.py): the ground Mantis build command; the Scrin requisition money object. -->\n'
       '  <LogicCommand id="%s" Type="UNIT_BUILD" Options="">\n    <Object>FSC_NODMantis</Object>\n  </LogicCommand>\n  %s\n'
       '</AssetDeclaration>\n') % (MANTIS_CMD, money)

# =========================================================== strings
csf = {k.lower(): (k, v[0][1]) for k, v in parse_csf((B / 'candidate/cnc3.csf').read_bytes())[1]}
strings = {}


def label_of(o, attr):
    p = resolve('GameObject:' + o) or next(q for q in [S / 'assets' / ('GameObject_%s.xml' % o)] if q.exists())
    s = text(p) if p in edits else p.read_text(encoding='utf-8'); a, b = span(s, 'GameObject', o); body = s[a:b]
    if attr == 'DisplayName':
        m = re.search(r'<DisplayName>([^<]*)</DisplayName>', body)
    else:
        m = re.search(r'\s%s="([^"]*)"' % attr, body[:body.index('>')])
    return m.group(1) if m else None


def name_of(o):
    l = label_of(Q.real(o), 'DisplayName'); return csf[l.lower()][1].strip() if l and l.lower() in csf else Q.real(o)


def setstr(label, new):
    k, old = csf[label.lower()]
    if old != new: strings[k] = {'before': old, 'after': new}


def produces(owner, cset):
    lab = label_of(owner, 'Description'); k, old = csf[lab.lower()]
    m = re.search(r'Produces:\n((?:[^\n]*\n)+?)Researches:', old); assert m, owner
    lines = m.group(1).splitlines(); bullet = re.match(r'(\W*)', lines[0]).group(1)
    names = sorted({name_of(cmds[c]) for c in units(sets[cset])})
    shown = names[:8] + (['and %d more' % (len(names) - 8)] if len(names) > 8 else [])
    setstr(lab, old[:m.start(1)] + ''.join(bullet + n + '\n' for n in shown) + old[m.end(1):])


for owner, cset in (('GDIWarFactory', 'GDIWarFactoryCommandSet'), ('GDIReclamatorHub', 'GDIReclamatorHubCommandSet'),
                    ('NODDropZone', 'NODDropZoneCommandSet'), ('NODWarmechFacility', 'NODWarmechFacilityCommandSet'),
                    *[(o, '%sCommandSet' % o) for o in CRAWLERS]):
    if membership[cset][0] != membership[cset][1]: produces(owner, cset)
setstr('Desc:FSC_EmergencyRequisitionsAlien', csf['desc:fsc_emergencyrequisitionsalien'][1].replace('$5,000', '$10,000'))
for o, power in (('FSC_GDIMammothTank_EP1', 'Raining Mammoths support power (Advanced Battle Lab)'), ('FSC_NODEiffel', 'Eiffel Tower support power (Temple of Nod)')):
    lab = label_of(o, 'Description'); k, old = csf[lab.lower()]
    setstr(lab, old.rstrip('\n') + '\nAvailable only through the %s.' % power)

# =========================================================== approved gameplay fields (parity validator)
def flat(e, p=''):
    out = {p + '@' + k: v for k, v in e.attrib.items()}; out[p + '#'] = (e.text or '').strip(); seen = collections.Counter()
    for c in e:
        tag = c.tag.split('}')[-1]; j = seen[tag]; seen[tag] += 1; out.update(flat(c, p + '/' + tag + '[' + str(j) + ']'))
    return out


conv_all = dict(conv_map); conv_all.update(new_conv)
by_path = collections.defaultdict(list)
for key, r in INDEX.items():
    rel = r['file'].replace('/', BS)
    if rel in conv_all: by_path[(B / conv_all[rel]).resolve()].append((key, rel))
approved = []
for p, (o, n) in edits.items():
    for key, rel in by_path.get(p.resolve(), []):
        if (B / 'ai-baseline' / p.name).exists(): continue  # the parity validator reads that snapshot, not this file
        ident = key.split(':', 1)[1]
        g = lambda s: next((e for e in E.fromstring(s.encode('utf-8')) if e.get('id') == ident), None)
        new_e = g(n); gold_e = next((e for e in E.parse(B / rel).getroot() if e.get('id') == ident), None)
        if new_e is None or gold_e is None: continue
        old_e = g(o) if o is not None else gold_e
        fo, fn, gold = flat(old_e), flat(new_e), flat(gold_e)
        if fo == fn or key.startswith('LogicCommandSet:'): continue
        for path in sorted(fo.keys() | fn.keys()):
            if fo.get(path) != fn.get(path) and gold.get(path) != fn.get(path):
                approved.append({'asset': key, 'path': path, 'before': gold.get(path), 'after': fn.get(path)})

# =========================================================== write
sha = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest() if s is not None else None
for p, (o, n) in edits.items(): E.fromstring(n.encode('utf-8'))
E.fromstring(gen.encode('utf-8'))
print(('Writing' if WRITE else 'Dry run:'), len(edits), 'files;', len(new_conv), 'new conversions;', len(queues), 'queues;', len(approved), 'approved fields;', len(strings), 'labels;', len(log), 'object edits')
for q in queues: print('  %-58s +%s -%s%s' % (q['queue'], q['added_commands'], q['removed_commands'], '' if q['added_commands'] or q['removed_commands'] else ' (order)'))
for k, v in strings.items(): print('  label', k)
if WRITE:
    for p, (o, n) in edits.items(): p.write_bytes(re.sub(r'\r?\n', '\r\n', n).encode('utf-8'))
    GEN.write_bytes(re.sub(r'\r?\n', '\r\n', gen).encode('utf-8'))
    if new_conv:
        conv_map.update(new_conv); CONV_PATH.write_text(json.dumps(conv_map, indent=2))
    rows = [{'file': str(p.relative_to(F)), 'before_sha256': sha(o), 'after_sha256': sha(n)} for p, (o, n) in edits.items()]
    rows.append({'file': str(GEN.relative_to(F)), 'before_sha256': None, 'after_sha256': sha(gen)})
    (F / 'reports/c43-authoring.json').write_text(json.dumps({'tool': 'tools/author_c43.py', 'files': rows, 'conversions_added': new_conv,
        'object_edits': [{'asset': a, 'why': w} for a, w in log], 'values': [{'asset': a, 'field': f, 'before': b, 'after': c} for a, f, b, c in values]}, indent=1))
    (F / 'reports/c43-approved-fields.json').write_text(json.dumps({'purpose': 'C-43: reviewed gameplay field changes (docs/BALANCE_0.1.10.md)', 'fields': approved}, indent=1))
    (F / 'reports/command-queue-overrides-c43.json').write_text(json.dumps({'purpose': 'Reviewed C-43 queue changes (docs/BALANCE_0.1.10.md, docs/QUEUE_ORDER.md); chained after C-38 by the queue validators.', 'overrides': queues}, indent=1))
    (F / 'reports/queue-order-c43.json').write_text(json.dumps({'master': {'%s/%s' % k: v for k, v in sorted(master.items())},
        'vanilla': {'%s/%s' % k: [o for o in v if Q.is_vanilla(o)] for k, v in sorted(master.items())},
        'queues': {k: {'before': [cmds[c] for c in units(sets0[k])], 'after': [cmds[c] for c in units(sets[k])]} for k in sorted(sets) if k in sets0 and units(sets0[k]) + units(sets[k])}}, indent=1))
    (F / 'tech-strings-c43.json').write_text(json.dumps({'purpose': 'C-43: whole-label text edits (tools/author_c43.py). build_kw_localization.py asserts each label\'s before text and sets the after text.', 'set': strings}, indent=1, ensure_ascii=False), encoding='utf-8')
