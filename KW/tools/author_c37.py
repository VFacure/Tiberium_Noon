"""C-37 (KW 0.1.4): the approved tech coverage proposal, text-only tech claims removed, Air Supremacy removed,
Jump Jets for the Zone Lancers and Zone Enforcers.

    python tools/author_c37.py            (dry run: checks every anchor, writes nothing)
    python tools/author_c37.py --write    (applies the edits once; asserts the old text first)

Every edit replaces an exact, asserted piece of text, so running it twice fails loudly instead of editing twice.
What each block does and why is in docs/TECH_COVERAGE_IMPLEMENTED.md and docs/TECH_AUDIT.md.
Writes:
  _Build/source/kw-generated/TechCoverageC37.xml   new weapon variants and the Zone Enforcer command set
  reports/c37-authoring.json                       files, old/new sha256
  reports/c37-approved-fields.json                 every changed gameplay field, for validate_gameplay_source_parity.py
  reports/command-queue-overrides-c37.json         the two changed command queues, for the queue validators
  tech-strings-c37.json                            whole-label text edits, applied by build_kw_localization.py
"""
from pathlib import Path
import sys, json, hashlib, re, collections, xml.etree.ElementTree as E
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; S = B / 'source'; C = S / 'kw-converted'
sys.path.insert(0, str(F / 'tools'))
from kw_source_resolve import resolve, INDEX, CONV
WRITE = '--write' in sys.argv
# --mirror-assets: replay the same object edits on the source/assets duplicates of the edited objects. Those copies are
# not compiled (the golden index maps these objects to kw-converted), but the shared coverage analyzer
# (_shared/tools/tech_coverage) reads them over kw-converted, as C-36 did for the Centurion. Nothing else is written.
MIRROR = '--mirror-assets' in sys.argv
NS = 'uri:ea.com:eala:asset'; N = '{' + NS + '}'
edits = {}  # path -> (old text, new text)
log = []    # human-readable list of every edit


def text(p):
    p = Path(p)
    return edits[p][1] if p in edits else p.read_text(encoding='utf-8')


def put(p, new):
    p = Path(p); edits[p] = (edits[p][0] if p in edits else p.read_text(encoding='utf-8'), new)


def replace(p, old, new, count=1):
    if p is None or (MIRROR and S / 'assets' not in Path(p).parents): return
    s = text(p); n = s.count(old)
    assert n == count, (str(p), 'expected', count, 'found', n, old[:160])
    put(p, s.replace(old, new))


def span(s, oid):
    m = re.search(r'<GameObject id="%s"' % re.escape(oid), s); assert m, oid
    end = s.index('</GameObject>', m.start()) + len('</GameObject>')
    return m.start(), end


def obj_file(oid):
    p = resolve('GameObject:' + oid); assert p and p.exists(), oid
    if MIRROR:
        a = S / 'assets' / p.name.replace('render_', '')
        return a if a.exists() and ('<GameObject id="%s"' % oid) in a.read_text(encoding='utf-8') else None
    return p


def edit_obj(p, oid, fn):
    if p is None or (MIRROR and S / 'assets' not in Path(p).parents): return
    s = text(p); a, b = span(s, oid); body = s[a:b]; new = fn(body)
    assert new != body, (oid, 'no change')
    put(p, s[:a] + new + s[b:])


def add_modules(oid, snippet, why, p=None):
    p = p or obj_file(oid)
    def fn(body):
        i = body.rindex('</Behaviors>'); j = body.rfind('\n', 0, i)
        if body[j + 1:i].strip() == '': return body[:j + 1] + snippet + body[j + 1:]
        return body[:i] + '\n' + snippet + '    ' + body[i:]  # a copy with </Behaviors> on the last module's line
    edit_obj(p, oid, fn); log.append((oid, 'add modules', why))


def add_display(oid, tech, p=None):
    p = p or obj_file(oid)
    if p is None or (MIRROR and S / 'assets' not in Path(p).parents): return
    def fn(body):
        if '<DisplayUpgrade>%s</DisplayUpgrade>' % tech in body: return body + ''
        ds = list(re.finditer(r'\n    <DisplayUpgrade>[^<]*</DisplayUpgrade>', body))
        line = '\n    <DisplayUpgrade>%s</DisplayUpgrade>' % tech
        if ds:
            i = ds[-1].end(); return body[:i] + line + body[i:]
        i = body.rindex('\n  </GameObject>'); return body[:i] + line + body[i:]
    s = text(p); a, b = span(s, oid)
    if '<DisplayUpgrade>%s</DisplayUpgrade>' % tech in s[a:b]: return
    edit_obj(p, oid, fn); log.append((oid, 'display', tech))


def remove_display(oid, tech, p=None):
    p = p or obj_file(oid)
    edit_obj(p, oid, lambda body: body.replace('\n    <DisplayUpgrade>%s</DisplayUpgrade>' % tech, '', 1))
    log.append((oid, 'remove display', tech))


def module_re(mid):
    return re.compile(r'\n      <(\w+) id="%s"[^>]*?(?:/>|>.*?</\1>)' % re.escape(mid), re.S)


def remove_module(oid, mid, must_contain, why, p=None):
    p = p or obj_file(oid)
    def fn(body):
        m = module_re(mid).search(body); assert m and must_contain in m.group(0), (oid, mid, must_contain)
        return body[:m.start()] + body[m.end():]
    edit_obj(p, oid, fn); log.append((oid, 'remove module ' + mid, why))


def retrigger(oid, mid, old, new, why, p=None):
    p = p or obj_file(oid)
    def fn(body):
        m = module_re(mid).search(body); assert m, (oid, mid)
        blk = m.group(0); t = '<TriggeredBy>%s</TriggeredBy>' % old
        assert blk.count(t) == 1, (oid, mid, old)
        return body[:m.start()] + blk.replace(t, '<TriggeredBy>%s</TriggeredBy>' % new) + body[m.end():]
    edit_obj(p, oid, fn); log.append((oid, 'retrigger %s: %s -> %s' % (mid, old, new), why))


def module_text(src_oid, mid, new_id):
    s = resolve('GameObject:' + src_oid).read_text(encoding='utf-8'); a, b = span(s, src_oid)
    m = module_re(mid).search(s[a:b]); assert m, (src_oid, mid)
    return m.group(0).replace(' id="%s"' % mid, ' id="%s"' % new_id, 1).lstrip('\n') + '\n'


def amu(mid, modifier, trig):
    return ('      <AttributeModifierUpgrade id="%s" RequiresAllTriggers="False" RequiresAllConflictingTriggers="False" Permanent="False" '
            'WaypointMode="False" WaypointModeTerminal="True" AttributeModifier="%s">\n        <TriggeredBy>%s</TriggeredBy>\n'
            '      </AttributeModifierUpgrade>\n' % (mid, modifier, trig))


def sbu(mid, status, trig):
    return ('      <StatusBitsUpgrade id="%s" RequiresAllTriggers="False" RequiresAllConflictingTriggers="False" Permanent="False" '
            'WaypointMode="False" WaypointModeTerminal="True" StatusToSet="%s" StatusToClear="">\n        <TriggeredBy>%s</TriggeredBy>\n'
            '      </StatusBitsUpgrade>\n' % (mid, status, trig))


def stealth(mid, trig):
    return ('      <StealthUpgrade id="%s" RequiresAllTriggers="False" RequiresAllConflictingTriggers="False" Permanent="False" '
            'WaypointMode="False" WaypointModeTerminal="True">\n        <TriggeredBy>%s</TriggeredBy>\n      </StealthUpgrade>\n' % (mid, trig))


def element_text(p, tag, ident):
    s = Path(p).read_text(encoding='utf-8')
    m = re.search(r'(  <%s id="%s".*?</%s>)' % (tag, re.escape(ident), tag), s, re.S); assert m, (p, ident)
    return m.group(1)


EMP = 'Upgrade_FSC_NODElectromagneticPlating'; EMP_MOD = 'FSC_AttributeModifier_NODEPPlatingArmorEffect'
CYB = 'Upgrade_CyberneticAugmentation'; CYB_MOD = 'AttributeModifier_CyberneticAugmentation'
LRF = 'Upgrade_GDILaserRangeFinderUpgrade'; LRF_MOD = 'AttributeModifier_LaserRangeFinderMech'
generated = []  # assets for kw-generated/TechCoverageC37.xml

# ---------------------------------------------------------------- (1) the approved proposal
# G1 Zone Trooper: Rail Accelerators, an accelerated railgun copy switched by WEAPON_UPGRADED_02 (the Predator pattern)
zt = element_text(resolve('WeaponTemplate:GDIZoneTrooperRailgun'), 'WeaponTemplate', 'GDIZoneTrooperRailgun')
zt2 = zt.replace('id="GDIZoneTrooperRailgun" Name="GDIZoneTrooperRailgun"', 'id="FSC_C37_GDIZoneTrooperRailgunAccelerated" Name="FSC_C37_GDIZoneTrooperRailgunAccelerated"', 1)
assert '<FiringDuration MinSeconds="1.8s" MaxSeconds="2.2s" />' in zt2
zt2 = zt2.replace('<FiringDuration MinSeconds="1.8s" MaxSeconds="2.2s" />', '<FiringDuration MinSeconds="1.5s" MaxSeconds="1.8s" />')
generated.append(zt2)
p = obj_file('GDIZoneTrooper')
old = '          <Weapon Ordering="PRIMARY_WEAPON" Template="GDIZoneTrooperRailgun" Upgrade="" ObjectStatus="" IsPlayerUpgradePermanent="False" />\n'
replace(p, old, old + '          <Weapon Ordering="PRIMARY_WEAPON" Template="FSC_C37_GDIZoneTrooperRailgunAccelerated" Upgrade="" ObjectStatus="WEAPON_UPGRADED_02" IsPlayerUpgradePermanent="False" />\n')
add_modules('GDIZoneTrooper', sbu('ModuleTag_C37_RailAccelerator', 'WEAPON_UPGRADED_02', 'Upgrade_GDIArmoryRailgunTechAccelerator'), 'G1')
for o in ('GDIZoneTrooperSquad', 'GDIZoneTrooperSquad_Veteran', 'GDIZoneTrooper'):
    add_display(o, 'Upgrade_GDIArmoryRailgunTechAccelerator')
# G2 Zone Defender: Resonance Amplifiers (+25% damage, the modifier the Zone Raider member gets)
add_modules('GDIZoneDefender', amu('ModuleTag_C37_Resonance', 'AttributeModifier_ImprovedResonanceTech', 'Upgrade_GDIEnhancedResonanceTech'), 'G2')
for o in ('GDIZoneDefenderSquad', 'GDIZoneDefender'):
    add_display(o, 'Upgrade_GDIEnhancedResonanceTech')
# G3 Zone Lancer: Laser Range-Finder on the squad (its range finder) and the member, as Composite Packs is
for o in ('FSC_GDIZoneLancerSquad', 'FSC_GDIZoneLancer'):
    add_modules(o, amu('ModuleTag_C37_LaserRangeFinder', LRF_MOD, LRF), 'G3'); add_display(o, LRF)
# G4 Commando (the ion-strike commando, GDICommando): Laser Range-Finder
add_modules('GDICommando', amu('ModuleTag_C37_LaserRangeFinder', LRF_MOD, LRF), 'G4'); add_display('GDICommando', LRF)
# G5 Paladin: Overkill switches to a 1150-damage, radius-10 copy of its laser (the Orca EP1 ratio)
pl = element_text(resolve('WeaponTemplate:FSC_GDIPaladinLaserEmitter'), 'WeaponTemplate', 'FSC_GDIPaladinLaserEmitter')
pl2 = pl.replace('id="FSC_GDIPaladinLaserEmitter"', 'id="FSC_C37_GDIPaladinLaserEmitterOverkill"', 1)
assert pl2.count('Damage="1000" DamageTaperOff="-1" Radius="8"') == 1
generated.append(pl2.replace('Damage="1000" DamageTaperOff="-1" Radius="8"', 'Damage="1150" DamageTaperOff="-1" Radius="10"'))
p = obj_file('FSC_GDIPaladin')
old = '          <Weapon Ordering="PRIMARY_WEAPON" Template="FSC_GDIPaladinLaserEmitter" Upgrade="" ObjectStatus="" IsPlayerUpgradePermanent="False" />\n'
replace(p, old, old + '          <Weapon Ordering="PRIMARY_WEAPON" Template="FSC_C37_GDIPaladinLaserEmitterOverkill" Upgrade="" ObjectStatus="WEAPON_UPGRADED_01" IsPlayerUpgradePermanent="False" />\n')
add_modules('FSC_GDIPaladin', sbu('ModuleTag_C37_Overkill', 'WEAPON_UPGRADED_01', 'Upgrade_GDIOverkill'), 'G5'); add_display('FSC_GDIPaladin', 'Upgrade_GDIOverkill')
# G6 Support Crawler, Option A: the upgraded HEATFS rockets (RIDER1 mobile, RIDERLESS deployed) come with Thermobaric
# Missiles instead of Weaponized Support Crawlers (Weaponized still sets WEAPON_UPGRADED_01, so both are needed)
retrigger('FSC_GDISupportCrawler', '6D208FE8', 'Upgrade_FSC_GDIWeaponizedSupportCrawlers', 'Upgrade_ThermobaricMissiles', 'G6')
retrigger('FSC_GDISupportCrawler_StructureAircraft', '6D208FE8', 'Upgrade_FSC_GDIWeaponizedSupportCrawlers', 'Upgrade_ThermobaricMissiles', 'G6')
AI = S / 'kw-generated/CrawlerAI.xml'
retrigger('FR_AI_FSC_GDISupportCrawler_StructureAircraft', '6D208FE8', 'Upgrade_FSC_GDIWeaponizedSupportCrawlers', 'Upgrade_ThermobaricMissiles', 'G6 (AI copy)', p=AI)
for o in ('FSC_GDISupportCrawler', 'FSC_GDISupportCrawler_StructureAircraft'):
    add_display(o, 'Upgrade_ThermobaricMissiles')
# N1-N4 Electromagnetic Plating (20% less damage, EMP immune: the modifier every addon Nod vehicle already has)
for o in ('NODAvengerTank', 'NODBeamCannon', 'NODFlameTank', 'NODSpecterArtillery', 'NODSpiderDrone', 'NODVertigo',
          'NODHarvester', 'NODTerrorDrone', 'FSC_NODDefensiveCrawler', 'FSC_NODDefensiveCrawler_Deployed', 'NODPhantom'):
    add_modules(o, amu('ModuleTag_C37_EMPlating', EMP_MOD, EMP), 'N1-N4'); add_display(o, EMP)
add_modules('FR_AI_FSC_NODDefensiveCrawler_Deployed', amu('ModuleTag_C37_EMPlating', EMP_MOD, EMP), 'N3 (AI copy)', p=AI)
# N4 Phantom: Disruption Modules, the Terror Drone's stationary stealth, as a second stealth module beside its
# Cloaking Field one (the Nod Defensive Crawler already carries two such pairs). Triggered by the research itself:
# the Terror Drone's indirection (USER_1 -> Lua -> Upgrade_ActivateDisruptionModule) needs an event list the Phantom lacks.
inv = module_text('NODTerrorDrone', 'C167F0FF', 'ModuleTag_C37_DisruptionStealth')
add_modules('NODPhantom', '      ' + inv + stealth('ModuleTag_C37_DisruptionStealthUpgrade', 'Upgrade_NODDisruptionModules'), 'N4')
add_display('NODPhantom', 'Upgrade_NODDisruptionModules')
# N5 Cybernetic Augmentation (+15% speed, 15% less damage) on the squad and member objects, as on the Militant Squad
for o in ('NODCyborgInfantrySquad', 'NODCyborgInfantry', 'NODReaper', 'NODObliterator', 'FSC_NODTemplarSquad', 'FSC_NODTemplar'):
    add_modules(o, amu('ModuleTag_C37_CyberneticAugmentation', CYB_MOD, CYB), 'N5'); add_display(o, CYB)
# S1 Buzzers: Advanced Articulators (+50% speed)
add_modules('AlienBuzzers', amu('ModuleTag_C37_AdvancedArticulators', 'AttributeModifier_AdvancedArticulators', 'Upgrade_AlienAdvancedArticulators'), 'S1')
add_display('AlienBuzzers', 'Upgrade_AlienAdvancedArticulators')
# S2 Mechapede: Ionizing Hulls (15% less damage). KW's Mechapede is one object (no segment objects in this data).
add_modules('AlienMechapede', amu('ModuleTag_C37_IonStormArmor', 'AttributeModifier_IonStormArmor', 'Upgrade_IonStormArmor'), 'S2')
add_display('AlienMechapede', 'Upgrade_IonStormArmor')
# S3 Scrin MCV: no change (the proposal's recommendation)

# ---------------------------------------------------------------- owner decision 1: Ionizing Atmosphere really works
# The seven structures list it but carry only a dummy-drone spawner (tech-tier markers, kept). They get the Stasis
# Chamber's own storm spawner, triggered by the research, as a second SpawnBehavior.
storm = module_text('AlienStatisChamber', 'EB2D043D', 'ModuleTag_C37_IonAtmosphereStorm')
assert '<TriggeredBy>Upgrade_AlienIonAtmosphere</TriggeredBy>' in storm and '<SpawnTemplate>IonStorm</SpawnTemplate>' in storm
for o in ('AlienControlCenter', 'AlienMiniMCVOutpost', 'AlienPowerProjector', 'AlienReactor', 'AlienSporePod', 'AlienTiberiumTower', 'Alien_ControlNode'):
    add_modules(o, '      ' + storm, 'owner decision 1')

# ---------------------------------------------------------------- (3) remove Air Supremacy
for o in ('GDIOrca', 'GDIHammerhead', 'GDIFireHawk'):
    remove_module(o, '9DA688BE', '<TriggeredBy>Upgrade_GDIAirSupremacy</TriggeredBy>', 'USER_2 flag of the removed tech')
    remove_module(o, 'D0BB7535', '<TriggeredBy>Upgrade_AirSupremacyLevelup</TriggeredBy>', 'the level-up the tech was meant to give')
remove_module('GDIAirTower', '38A0CF2E', '<TriggeredBy>Upgrade_GDIAirSupremacy</TriggeredBy>', 'hardpoint meshes shown by the removed tech')
ATS = resolve('LogicCommandSet:GDIAirTowerCommandSet')
if not MIRROR: replace(ATS, '    <Cmd>Command_PurchaseUpgradeGDIAirSupremacy</Cmd>\n', '')
BT = S / 'kw-generated/ButtonTemplates.xml'
if MIRROR: BT_TEXT = ''
m = None if MIRROR else re.search(r'  <ButtonSingleStateData id="FR_State_Command_PurchaseUpgradeGDIAirSupremacy">.*?</UnitAbilityButtonTemplate>\n', text(BT), re.S)
assert MIRROR or (m and m.group(0).count('<UnitAbilityButtonTemplate') == 1)
if not MIRROR: replace(BT, m.group(0), '')
# compile_core.py leaves out UpgradeTemplate:Upgrade_GDIAirSupremacy and its purchase command (C37_REMOVED there).

# ---------------------------------------------------------------- (4) Jump Jets: Zone Lancer and Zone Enforcer
# The Zone Defender already has them in KW (same squad and member modules and command set as the Zone Trooper).
JJ_MEMBER = [('6BCF5013', 'ModuleTag_C37_JumpJetPower'), ('31CCCE23', 'ModuleTag_C37_JumpJetFire'), ('3F02602F', 'ModuleTag_C37_JumpJetFlight')]
JJ_SQUAD = [('6BCF5013', 'ModuleTag_C37_JumpJetGetInRange'), ('31CCCE23', 'ModuleTag_C37_JumpJetGetInRangeUpdate'),
            ('C2EE2FDA', 'ModuleTag_C37_JumpJetDispatch'), ('7216D329', 'ModuleTag_C37_JumpJetHordeDispatch'),
            ('E4FE2772', 'ModuleTag_C37_JumpJetHordeTrigger'), ('747D3711', 'ModuleTag_C37_JumpJetHordeFire'),
            ('3F02602F', 'ModuleTag_C37_JumpJetFlight')]
for member, squad in (('FSC_GDIZoneLancer', 'FSC_GDIZoneLancerSquad'), ('FSC_GDIZoneEnforcer', 'FSC_GDIZoneEnforcerSquad')):
    add_modules(member, ''.join('      ' + module_text('GDIZoneTrooper', a, b) for a, b in JJ_MEMBER), 'Jump Jets (member)')
    add_modules(squad, ''.join('      ' + module_text('GDIZoneTrooperSquad', a, b) for a, b in JJ_SQUAD), 'Jump Jets (squad)')
LCS = resolve('LogicCommandSet:FSC_GDIZoneLancerSquadCommandSet')
if not MIRROR: replace(LCS, '    <Cmd>Command_AttackMove</Cmd>\n  </LogicCommandSet>', '    <Cmd>Command_AttackMove</Cmd>\n    <Cmd>Command_ZoneTrooperSquadFireJumpJets</Cmd>\n  </LogicCommandSet>')
# the Enforcer shares FSC_GenericInfantryCallForTransportCommandSet with other squads: it gets its own copy
gen_cs = element_text(resolve('LogicCommandSet:FSC_GenericInfantryCallForTransportCommandSet'), 'LogicCommandSet', 'FSC_GenericInfantryCallForTransportCommandSet')
assert gen_cs.endswith('<Cmd>Command_AttackMove</Cmd>\n  </LogicCommandSet>'), gen_cs
generated.append(gen_cs.replace('id="FSC_GenericInfantryCallForTransportCommandSet"', 'id="FSC_C37_GDIZoneEnforcerSquadCommandSet"')
                 .replace('<Cmd>Command_AttackMove</Cmd>\n  </LogicCommandSet>', '<Cmd>Command_AttackMove</Cmd>\n    <Cmd>Command_ZoneTrooperSquadFireJumpJets</Cmd>\n  </LogicCommandSet>'))
p = obj_file('FSC_GDIZoneEnforcerSquad')
replace(p, 'CommandSet="FSC_GenericInfantryCallForTransportCommandSet"', 'CommandSet="FSC_C37_GDIZoneEnforcerSquadCommandSet"')

# ---------------------------------------------------------------- (2) text-only claims: display rows (text is below)
# (Kodiak HE Ammo and Saboteur Blue Tiberium Core have no tech-row icon; only their text changes.)

# ---------------------------------------------------------------- generated asset file
GEN = S / 'kw-generated/TechCoverageC37.xml'
gen_text = ('<?xml version="1.0" encoding="utf-8"?>\n<AssetDeclaration xmlns="uri:ea.com:eala:asset">\n'
            '  <!-- C-37 (tools/author_c37.py): weapon variants for G1/G5 and the Zone Enforcer squad command set -->\n'
            + '\n'.join(generated) + '\n</AssetDeclaration>\n')
E.fromstring(gen_text.encode('utf-8'))

if MIRROR:
    for p_, (o_, n_) in edits.items(): E.fromstring(n_.encode('utf-8'))
    print(('Writing' if WRITE else 'Dry run:'), 'assets mirror,', len(edits), 'files:', ', '.join(sorted(p_.name for p_ in edits)))
    if WRITE:
        for p_, (o_, n_) in edits.items(): p_.write_bytes(re.sub(r'\r?\n', '\r\n', n_).encode('utf-8'))
        (F / 'reports/c37-assets-mirror.json').write_text(json.dumps({'tool': 'tools/author_c37.py --mirror-assets', 'purpose': 'source/assets duplicates (not compiled) kept equal in effect to the compiled kw-converted objects, for the shared coverage analyzer',
            'files': [{'file': str(p_.relative_to(F)), 'before_sha256': hashlib.sha256(o_.encode()).hexdigest(), 'after_sha256': hashlib.sha256(n_.encode()).hexdigest()} for p_, (o_, n_) in edits.items()]}, indent=1))
    sys.exit(0)

# ---------------------------------------------------------------- localization (whole labels, asserted before text)
sys.path.insert(0, str(F / 'tools'))
from build_kw_localization import parse_csf
_, labels = parse_csf((B / 'candidate/cnc3.csf').read_bytes()); csf = {k.lower(): (k, v) for k, v in labels}
BUL = '\n' + '\xa0' * 5 + '» '
strings = {}


def cur(label):
    if label in strings: return strings[label]['after']
    k, v = csf[label.lower()]; assert len(v) == 1, label
    strings[label] = {'before': v[0][1], 'after': v[0][1]}; return v[0][1]


def setl(label, new):
    cur(label); strings[label]['after'] = new


def up_add(label, line):
    s = cur(label); assert BUL + line not in s, (label, line)
    i = s.index('Upgrades:'); tail = s[i:]
    if tail == 'Upgrades:' + BUL + 'None': setl(label, s[:i] + 'Upgrades:' + BUL + line)
    else:
        nxt = re.search(r'\n(?!\xa0)', tail[len('Upgrades:') + 1:])  # Upgrades is the last topic on unit labels
        assert nxt is None, (label, tail)
        setl(label, s + BUL + line)


def ab_add_first(label, line):
    s = cur(label); assert BUL + line not in s, (label, line); assert s.startswith('Abilities:' + BUL), label
    if s.startswith('Abilities:' + BUL + 'None\n'): setl(label, s.replace('Abilities:' + BUL + 'None', 'Abilities:' + BUL + line, 1))
    else: setl(label, s.replace('Abilities:', 'Abilities:' + BUL + line, 1))


def drop_line(label, line):
    s = cur(label); assert s.count(BUL + line) == 1, (label, line); setl(label, s.replace(BUL + line, '', 1))


def sub(label, old, new):
    s = cur(label); assert s.count(old) == 1, (label, old); setl(label, s.replace(old, new))


up_add('Desc:GDIZoneTrooper', 'Rail Accelerators (Advanced Battle Lab)')
up_add('Desc:GDIZoneDefender', 'Resonance Amplifiers (Space Command Uplink)')
for lab in ('Desc:FSC_Unit_GDIZoneLancerSquad', 'Desc:FSC_GDIZoneLancer'):
    ab_add_first(lab, 'Jump Jets'); up_add(lab, 'Laser Range-Finder (Tank Armory)')
ab_add_first('Desc:FSC_Unit_GDIZoneEnforcerSquad', 'Jump Jets')
up_add('Desc:GDIZoneCommando', 'Laser Range-Finder (Tank Armory)')
sub('Desc:FSC_Unit_GDIPaladin', 'Upgrades:' + BUL + 'Adaptive Armor (Advanced Battle Lab)', 'Upgrades:' + BUL + 'Adaptive Armor (Advanced Battle Lab)' + BUL + 'Overkill (Advanced Battle Lab)')
for lab in ('Desc:FSC_GDISupportCrawler', 'Desc:FSC_GDISupportCrawler_StructureAircraft'):
    up_add(lab, 'Thermobaric Missiles (Tech Center)')
for lab in ('Desc:NODAvengerTank', 'Desc:NODBeamCannon', 'Desc:NODFlameTank', 'Desc:NODSpecterArtillery', 'Desc:NODSpiderDrone',
            'Desc:NODVertigo', 'Desc:NODHarvester', 'Desc:NODTerrorDrone', 'Desc:FSC_NODDefensiveCrawler', 'Desc:FSC_NODDefensiveCrawler_Deployed'):
    up_add(lab, 'Electromagnetic Plating (Temple of Redemption)')
up_add('Desc:NODPhantom', 'Disruption Modules (Temple of Redemption)'); up_add('Desc:NODPhantom', 'Electromagnetic Plating (Temple of Redemption)')
for lab in ('Desc:NODCyborgInfantry', 'Desc:NODReaper', 'Desc:NODObliterator', 'Desc:FSC_Unit_NODTemplarSquad'):
    up_add(lab, 'Cybernetic Augmentation (Hand of Nod)')
up_add('Desc:AlienBuzzers', 'Advanced Articulators (Stasis Chamber)')
up_add('Desc:AlienMechapede', 'Forcefield Generators (Technology Assembler)'); up_add('Desc:AlienMechapede', 'Ionizing Hulls (Storm Obelisk)')
# tech descriptions that enumerate their units name the new ones too
sub('Desc:GDILaserRangeFinder', 'Upgrades all Predator Tanks, Paladin Tanks, Mammoth Tanks, Colossus Walkers, and the MARV with laser designators',
    'Upgrades all Predator Tanks, Paladin Tanks, Mammoth Tanks, Colossus Walkers, Zone Lancers, the Zone Commando and the MARV with laser designators')
sub('Desc:AlienAdvancedArticulators', 'Upgrades all Disintegrators, Assimilators, Shock Troopers, Ravagers, and the Mastermind',
    'Upgrades all Disintegrators, Assimilators, Buzzers, Shock Troopers, Ravagers, and the Mastermind')
sub('Desc:UpgradeIonStormArmor', 'Upgrades all Hive Stalkers, Stormriders, Ichor Wraiths, Devastator Warships, Planetary Assault Carriers, and the Conqueror Battleship',
    'Upgrades all Hive Stalkers, Stormriders, Ichor Wraiths, Mechapedes, Devastator Warships, Planetary Assault Carriers, and the Conqueror Battleship')
sub('Desc:NODDisruptionModules', 'Upgrades all Disruption Towers, Deployed Phantoms, and Stealthed Harvesters',
    'Upgrades all Disruption Towers, Phantoms, Stealthed Harvesters, and Terror Drones')
sub('UpgradeDesc:FSC_CyberneticAugmentation', 'Improves cyborg armor and movement speed.', 'Improves Nod infantry armor and movement speed, cyborgs included.')
sub('UpgradeDesc:FSC_GDIArmoryRailgunTechAccelerator', 'Increases railgun rate of fire.', 'Increases railgun rate of fire, Zone Trooper railguns included.')
sub('UpgradeDesc:FSC_GDIEnhancedResonanceTech', 'Improves sonic weapon damage.', 'Improves sonic weapon damage, Zone Defender sonic cannons included.')
sub('UpgradeDesc:FSC_GDIOverkill', 'Increases the blast radius of affected weapons.', 'Increases the damage and blast radius of affected weapons, the Paladin laser included.')
sub('UpgradeDesc:FSC_FSC_NODElectromagneticPlating', 'Improves vehicle and aircraft armor and resistance to EMP.', 'Improves the armor and EMP resistance of every Nod vehicle and aircraft except the base roster, and of the Harvester, Terror Drone, Phantom and Defensive Crawler.')
sub('Desc:ThermobaricMissiles', 'Upgrades all missile weapons with Hellfire Thermobaric Warheads', 'Upgrades all missile weapons with Hellfire Thermobaric Warheads, the Support Crawler rocket pods included')
sub('UpgradeDesc:FSC_WeaponizedSupportCrawlers', 'Arms support crawlers and improves their armor and mobility.', 'Arms support crawlers and improves their armor and mobility. Their rocket pods need Thermobaric Missiles for full damage.')
# (3) Air Supremacy text
for lab in ('Desc:GDIOrca', 'Desc:GDIHammerhead', 'Desc:GDIFirehawk'):
    drop_line(lab, 'Air Supremacy (Airfield)')
drop_line('Desc:GDIAirfield', 'Air Supremacy')
# (2) text-only claims (checked against KW data: no module, weapon, projectile or spawned object reacts)
drop_line('Desc:GDIKodiak', 'HE Ammo (Tank Armory)')            # its Thunder Cannon switch is Overkill
drop_line('Desc:NODSaboteur', 'Blue Tiberium Core (Chemical Plant)')  # model flag only
strings = {k: v for k, v in strings.items() if v['before'] != v['after']}

# ---------------------------------------------------------------- approved gameplay fields (parity validator)
def flat(e, p=''):
    out = {p + '@' + k: v for k, v in e.attrib.items()}; out[p + '#'] = (e.text or '').strip(); seen = collections.Counter()
    for c in e:
        tag = c.tag.split('}')[-1]; j = seen[tag]; seen[tag] += 1; out.update(flat(c, p + '/' + tag + '[' + str(j) + ']'))
    return out


TYPES = {'GameObject', 'WeaponTemplate', 'ArmorTemplate', 'UpgradeTemplate', 'AttributeModifier', 'SpecialPowerTemplate',
         'ObjectCreationList', 'LogicCommand', 'LogicCommandSet', 'ExperienceLevelTemplate'}
by_path = collections.defaultdict(list)
for key, r in INDEX.items():
    if key.split(':', 1)[0] in TYPES:
        rel = r['file'].replace('/', chr(92))
        if rel in CONV: by_path[(B / CONV[rel]).resolve()].append((key, rel, True))
        elif key.startswith('LogicCommandSet:'): by_path[(B / rel).resolve()].append((key, rel, False))  # queue validator only
approved = []; queues = []
for p, (o, n) in edits.items():
    for key, rel, converted in by_path.get(p.resolve(), []):
        ident = key.split(':', 1)[1]
        before_path = B / 'ai-baseline' / Path(rel).name
        before_path = before_path if before_path.exists() else B / rel
        snap = (B / 'ai-baseline' / p.name).exists()  # the parity validator reads that snapshot, not this file
        g = lambda s: next((e for e in E.fromstring(s.encode('utf-8')) if e.get('id') == ident), None)
        old_e, new_e = g(o), g(n)
        if old_e is None or new_e is None: continue
        fo, fn = flat(old_e), flat(new_e)
        if fo == fn: continue
        gold = flat(next(e for e in E.parse(before_path).getroot() if e.get('id') == ident))
        if key.startswith('LogicCommandSet:'):
            queues.append({'queue': ident, 'file': str(p.relative_to(F)), 'before_commands': [c.text for c in old_e], 'after_commands': [c.text for c in new_e],
                           'removed_commands': sorted({c.text for c in old_e} - {c.text for c in new_e}),
                           'added_commands': sorted({c.text for c in new_e} - {c.text for c in old_e})})
            continue
        if snap or not converted: continue
        for path in sorted(fo.keys() | fn.keys()):
            if fo.get(path) != fn.get(path) and gold.get(path) != fn.get(path):
                approved.append({'asset': key, 'path': path, 'before': gold.get(path), 'after': fn.get(path)})

# ---------------------------------------------------------------- write
sha = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest()
for p, (o, n) in edits.items():
    E.fromstring(n.encode('utf-8'))  # every edited file must still parse
import collections as _c; print(_c.Counter(a['asset'] for a in approved).most_common(60))
print(('Writing' if WRITE else 'Dry run:'), len(edits), 'files;', len(approved), 'approved fields;', len(queues), 'queues;', len(strings), 'labels;', len(log), 'object edits')
for q in queues: print(' ', q['queue'], '+', q['added_commands'], '-', q['removed_commands'])
if WRITE:
    for p, (o, n) in edits.items(): p.write_bytes(re.sub(r'\r?\n', '\r\n', n).encode('utf-8'))  # sources are CRLF
    GEN.write_bytes(re.sub(r'\r?\n', '\r\n', gen_text).encode('utf-8'))
    rows = [{'file': str(p.relative_to(F)), 'before_sha256': sha(o), 'after_sha256': sha(n)} for p, (o, n) in edits.items()]
    rows.append({'file': str(GEN.relative_to(F)), 'before_sha256': None, 'after_sha256': sha(gen_text)})
    (F / 'reports/c37-authoring.json').write_text(json.dumps({'tool': 'tools/author_c37.py', 'files': rows,
        'object_edits': [{'object': a, 'edit': b, 'why': c} for a, b, c in log]}, indent=1))
    (F / 'reports/c37-approved-fields.json').write_text(json.dumps({'purpose': 'C-37: reviewed gameplay field changes (approved tech coverage proposal, Air Supremacy removal, Jump Jets; docs/TECH_COVERAGE_IMPLEMENTED.md)', 'fields': approved}, indent=1))
    (F / 'reports/command-queue-overrides-c37.json').write_text(json.dumps({
        'purpose': 'Reviewed C-37 queue changes: Air Supremacy research removed from the Airfield; Jump Jets on the Zone Lancer squad. '
                   'Chained after command-queue-overrides-c36.json by the queue validators.', 'overrides': queues}, indent=1))
    (F / 'tech-strings-c37.json').write_text(json.dumps({'purpose': 'C-37: whole-label text edits (tools/author_c37.py). build_kw_localization.py asserts each label\'s before text and sets the after text.', 'set': strings}, indent=1, ensure_ascii=False), encoding='utf-8')
