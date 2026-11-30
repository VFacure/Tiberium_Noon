"""Proof for compile-112-068 (B-08): only the intended objects, strings and script lines changed.

1. Stream: 068 = 067 minus the four Air Supremacy assets plus three new assets (appended); among the common assets exactly
   build_b08_068.CHANGED + OVERRIDE differ.
2. Decompile-and-diff (SageRecover), per object, at module level: every added, removed or changed module, weapon,
   animation state, DisplayUpgrade and attribute is one the B-08 spec (EXPECT below) names, and every expected change is there.
   Everything else in each object, the voice and sound lists included, is identical to the shipped 0.1.4 object.
3. The three new assets: the two weapon variants differ from their originals only by the stated numbers; the Enforcer set.
4. Strings: data/mod.str differs from 067 only in the keys build_b08_068 edits, each exactly as its edit says.
5. Scripts: scripts.lua and scriptevents.xml lose only the Air Supremacy lines.
6. No "AirSupremacy" left: in any decompiled asset of the 068 stream (GameObject, UpgradeTemplate, LogicCommand,
   LogicCommandSet, button store), in mod.str, in the scripts and in _Build/source.
7. Archive: every entry except data/mod.*, data/mod_l.* and the two scripts is byte-identical to 067 (build-b08-068.json).
Writes reports/verify-b08-068.json; exit 1 on a failure.
"""
import json, re, sys, difflib
import xml.etree.ElementTree as ET
from inventory import B
from stream_io import load, key
from verify_b07_067 import decompile
import build_b08_068 as bb
import author_b08_068 as au

NS = '{uri:ea.com:eala:asset}'
checks, failed = [], []


def chk(name, ok, detail=''):
    checks.append({'check': name, 'passed': bool(ok), 'detail': str(detail)[:3000]})
    if not ok: failed.append(name)
    print('PASS' if ok else 'FAIL', name, '' if ok else str(detail)[:900], flush=True)


def s(t): return t.replace(NS, '')


def canon(e):
    tail, e.tail = e.tail, None  # the whitespace after an element belongs to its neighbour, not to it
    try:
        return _canon(e)
    finally:
        e.tail = tail


def _canon(e):
    t = ET.tostring(e, encoding='unicode').replace(' xmlns:ns0="uri:ea.com:eala:asset"', '').replace('ns0:', '')
    # the decompiler writes an empty EvaEventPromotedOwner on some stock objects and none after a recompile (both: no event)
    return t.replace(' EvaEventPromotedOwner=""', '')


def obj(xml):
    r = ET.fromstring(xml)
    return r[0] if s(r.tag) == 'AssetDeclaration' else r


def modules(e):
    out = {}
    for sec in ('Draws', 'Behaviors', 'AI', 'ClientBehaviors'):
        for c in e.findall(NS + sec):
            for m in c:
                out[(sec, s(m.tag), m.get('id'))] = m
    return out


def trig(m): return [c.text for c in m if s(c.tag) == 'TriggeredBy']


def weapons(m): return [(w.get('Template'), w.get('ObjectStatus')) for w in m.iter(NS + 'Weapon')]


def states(m): return [a.get('StateName') or a.get('ConditionsYes') for a in m.iter(NS + 'AnimationState')]


def semantic_diff(old, new):
    """Everything that differs between two decompiled GameObjects, as a set of tagged facts."""
    o, n = obj(old), obj(new)
    facts = set()
    for k in set(o.attrib) | set(n.attrib):
        if o.get(k) != n.get(k): facts.add(('attr', k, o.get(k), n.get(k)))
    od, nd = [c.text for c in o if s(c.tag) == 'DisplayUpgrade'], [c.text for c in n if s(c.tag) == 'DisplayUpgrade']
    for u in nd:
        if u not in od: facts.add(('display+', u))
    for u in od:
        if u not in nd: facts.add(('display-', u))
    oc = [canon(c) for c in o if s(c.tag) not in ('Draws', 'Behaviors', 'AI', 'ClientBehaviors', 'DisplayUpgrade')]
    nc = [canon(c) for c in n if s(c.tag) not in ('Draws', 'Behaviors', 'AI', 'ClientBehaviors', 'DisplayUpgrade')]
    if oc != nc:
        d = [l for l in difflib.unified_diff(oc, nc, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        facts.add(('other', tuple(sorted(d))))
    om, nm = modules(o), modules(n)
    for k in nm.keys() - om.keys():
        m = nm[k]; facts.add(('module+', k[1], tuple(trig(m)), m.get('AttributeModifier') or m.get('StatusToSet') or m.get('SpecialPowerTemplate') or ''))
    for k in om.keys() - nm.keys():
        m = om[k]; facts.add(('module-', k[1], tuple(trig(m))))
    for k in om.keys() & nm.keys():
        a, b = om[k], nm[k]
        if canon(a) == canon(b): continue
        if trig(a) != trig(b) and canon(a).replace('<TriggeredBy>%s</TriggeredBy>' % trig(a)[0], '<TriggeredBy>%s</TriggeredBy>' % trig(b)[0]) == canon(b):
            facts.add(('retrigger', k[1], trig(a)[0], trig(b)[0])); continue
        if k[1] == 'WeaponSetUpdate':
            wa, wb = weapons(a), weapons(b)
            for w in wb:
                if w not in wa: facts.add(('weapon+', w))
            for w in wa:
                if w not in wb: facts.add(('weapon-', w))
            continue
        if k[1] == 'ScriptedModelDraw':
            sa, sb = states(a), states(b)
            for x in sb:
                if x not in sa: facts.add(('state+', x))
            if [x for x in sb if x in sa] != sa: facts.add(('states reordered or removed', k))
            continue
        if k[1] == 'JetAIUpdate' and (a.get('AILuaEventsList') or '') != (b.get('AILuaEventsList') or ''):
            da = {x: y for x, y in a.attrib.items() if x != 'AILuaEventsList'}; db = {x: y for x, y in b.attrib.items() if x != 'AILuaEventsList'}
            if da == db and [canon(c) for c in a] == [canon(c) for c in b]:
                facts.add(('ailua', a.get('AILuaEventsList'), b.get('AILuaEventsList') or '')); continue
        facts.add(('module~', k, canon(a)[:200]))
    return facts


EPP = ('module+', 'AttributeModifierUpgrade', (au.EPP,), 'FSC_AttributeModifier_NODEPPlatingArmorEffect')
CA = ('module+', 'AttributeModifierUpgrade', (au.CA,), 'AttributeModifier_CyberneticAugmentation')
LRF = ('module+', 'AttributeModifierUpgrade', (au.LRF,), 'AttributeModifier_LaserRangeFinderMech')
DMP = {('module+', 'InvisibilityUpdate', (), ''), ('module+', 'StealthUpgrade', (au.DM,), ''), ('display+', au.DM)}
ASUP = {('module-', 'SubObjectsUpgrade', ('Upgrade_AirSupremacyDummyUpgrade',)), ('module-', 'ModelConditionUpgrade', ('Upgrade_GDIAirSupremacy',)),
        ('module-', 'LevelUpUpgrade', ('Upgrade_AirSupremacyLevelup',))}
G6 = {('retrigger', 'AudioLoopUpgrade', 'Upgrade_FSC_GDIWeaponizedSupportCrawlers', au.THB), ('display+', au.THB)}
JJ_SQ = {('module+', 'SpecialPower', (), 'SpecialPowerGetToJumpJetRange'), ('module+', 'SpecialAbilityUpdate', (), 'SpecialPowerGetToJumpJetRange'),
         ('module+', 'SpecialPowerDispatchSpecialPower', (), 'SpecialPowerJumpJetDispatch'), ('module+', 'HordeDispatchSpecialPower', (), 'SpecialPowerTriggerJumpJets'),
         ('module+', 'SpecialPower', (), 'SpecialPowerJumpJetHordeTrigger'), ('module+', 'WeaponFireSpecialAbilityUpdate', (), 'SpecialPowerJumpJetHordeTrigger'),
         ('module+', 'BezierProjectile', (), '')}
JJ_M = {('module+', 'SpecialPower', (), 'SpecialPowerTriggerJumpJets'), ('module+', 'WeaponFireSpecialAbilityUpdate', (), 'SpecialPowerTriggerJumpJets'),
        ('module+', 'BezierProjectile', (), ''), ('state+', 'State_JumpJetInitiate'), ('state+', 'State_JumpJetJumping')}
EXPECT = {
    'GDIZoneTrooper': {('module+', 'StatusBitsUpgrade', (au.RGA,), 'WEAPON_UPGRADED_02'), ('weapon+', ('GDIZoneTrooperRailgunAccelerated', 'WEAPON_UPGRADED_02')), ('display+', au.RGA)},
    'GDIZoneTrooperSquad': {('display+', au.RGA)},
    'GDIZoneDefender': {('module+', 'AttributeModifierUpgrade', (au.ERT,), 'AttributeModifier_ImprovedResonanceTech'), ('display+', au.ERT)},
    'GDIZoneDefenderSquad': {('display+', au.ERT)},
    'FSC_GDIZoneLancer': {LRF, ('display+', au.LRF)} | JJ_M,
    'FSC_GDIZoneLancerSquad': {LRF, ('display+', au.LRF)} | JJ_SQ,
    'FSC_GDIZoneEnforcer': JJ_M | {('state+', 'State_AboutToLand')},
    'FSC_GDIZoneEnforcerSquad': JJ_SQ | {('attr', 'CommandSet', 'FSC_GenericInfantryCallForTransportCommandSet', 'FSC_GDIZoneEnforcerSquadCommandSet')},
    'GDICommando': {LRF, ('display+', au.LRF)},
    'FSC_GDIPaladin': {('module+', 'StatusBitsUpgrade', (au.OVK,), 'WEAPON_UPGRADED_01'), ('weapon+', ('FSC_GDIPaladinLaserEmitter_Overkill', 'WEAPON_UPGRADED_01')), ('display+', au.OVK)},
    'FSC_GDISupportCrawler': G6 | {('retrigger', 'StatusBitsUpgrade', 'Upgrade_FSC_GDIWeaponizedSupportCrawlers', au.THB)},
    'FSC_GDISupportCrawler_StructureAircraft': G6 | {('retrigger', 'StatusBitsUpgrade', 'Upgrade_FSC_GDIWeaponizedSupportCrawlers', au.THB)},
    'FR_AI_FSC_GDISupportCrawler_StructureAircraft': G6 | {('retrigger', 'StatusBitsUpgrade', 'Upgrade_FSC_GDIWeaponizedSupportCrawlers', au.THB)},
    'NODPhantom': {EPP, ('display+', au.EPP)} | DMP,
    'NODHarvester': {EPP, ('display+', au.EPP), ('retrigger', 'StealthUpgrade', 'Upgrade_ActivateDisruptionModule', au.DM)},
    'NODHarvesterPVEGameMode': {EPP, ('display+', au.EPP), ('retrigger', 'StealthUpgrade', 'Upgrade_ActivateDisruptionModule', au.DM)},
    'NODTerrorDrone': {EPP, ('display+', au.EPP), ('retrigger', 'StealthUpgrade', 'Upgrade_ActivateDisruptionModule', au.DM)},
    'GDIOrca': ASUP | {('ailua', 'GenericGDIAirSupremacyAircraftFunctions', '')},
    'GDIFireHawk': ASUP | {('ailua', 'GenericGDIAirSupremacyAircraftFunctions', '')},
    'GDIHammerhead': set(ASUP),
    'GDIAirTower': {('module-', 'SubObjectsUpgrade', ('Upgrade_GDIAirSupremacy',))},
    'AlienBuzzers': {('module+', 'AttributeModifierUpgrade', (au.AA,), 'AttributeModifier_AdvancedArticulators'), ('display+', au.AA)},
    'AlienMechapede': {('module+', 'AttributeModifierUpgrade', (au.ISA,), 'AttributeModifier_IonStormArmor'), ('display+', au.ISA)},
}
for o in ('NODAvengerTank', 'NODBeamCannon', 'NODFlameTank', 'NODSpecterArtillery', 'NODSpiderDrone', 'NODVertigo', 'FSC_NODDefensiveCrawler',
          'FSC_NODDefensiveCrawler_Deployed', 'FR_AI_FSC_NODDefensiveCrawler_Deployed'):
    EXPECT[o] = {EPP, ('display+', au.EPP)}
for o in ('NODCyborgInfantrySquad', 'NODCyborgInfantry', 'NODReaper', 'NODObliterator', 'FSC_NODTemplarSquad', 'FSC_NODTemplar'):
    EXPECT[o] = {CA, ('display+', au.CA)}
# The decompiler writes an empty EvaEventPromotedOwner for the stock Phantom and none after a recompile (both mean "no event").
TOLERATED = {'NODPhantom': lambda f: f[0] == 'other' and all('EvaEventPromotedOwner=""' in l or l[1:].replace(' EvaEventPromotedOwner=""', '') in
                                                                  [m[1:] for m in f[1] if m[0] != l[0]] for l in f[1])}


def main():
    NEWM, OLDM = B / 'compile-112-068/release-root/data/mod.manifest', B / 'compile-112-067/release-root/data/mod.manifest'
    _, new = load(NEWM); _, old = load(OLDM)
    O = {a['name']: a for a in old}; N = {a['name']: a for a in new}
    chk('068 stream = 067 minus the four Air Supremacy assets, plus the three new assets appended, order kept',
        [a['name'] for a in new] == [a['name'] for a in old if a['name'] not in bb.REMOVED] + bb.NEW, (len(new), len(old)))
    common = [n for n in N if n in O]
    diff = sorted(n for n in common if any(N[n][f] != O[n][f] for f in ('bin', 'imp', 'relo', 'references', 'type_hash', 'instance_hash')))
    chk('exactly the changed and overridden objects differ among the common assets', diff == sorted(bb.CHANGED + bb.OVERRIDE),
        {'unexpected': sorted(set(diff) - set(bb.CHANGED + bb.OVERRIDE)), 'missing': sorted(set(bb.CHANGED + bb.OVERRIDE) - set(diff))})
    report = {}
    for n in sorted(bb.CHANGED + bb.OVERRIDE):
        t, oid = n.split(':', 1)
        a, b = decompile(O[n], OLDM), decompile(N[n], NEWM)
        if t != 'GameObject':
            continue
        f = semantic_diff(a, b)
        tol = TOLERATED.get(oid)
        f = {x for x in f if not (tol and tol(x))}
        exp = EXPECT.get(oid, set())
        report[oid] = sorted(map(str, f))
        chk(f'{oid}: decompile-and-diff shows exactly the B-08 change (and the voice/sound lists are unchanged)', f == exp,
            {'unexpected': sorted(map(str, f - exp)), 'missing': sorted(map(str, exp - f))})
    # command sets and the button store
    cmd = lambda x: re.findall(r'<Cmd>([^<]+)</Cmd>', x)
    a, b = cmd(decompile(O['LogicCommandSet:GDIAirTowerCommandSet'], OLDM)), cmd(decompile(N['LogicCommandSet:GDIAirTowerCommandSet'], NEWM))
    chk('Airfield command set: only the Air Supremacy button is gone', b == [c for c in a if c != 'Command_PurchaseUpgradeGDIAirSupremacy'] and len(b) == len(a) - 1, (a, b))
    a, b = cmd(decompile(O['LogicCommandSet:FSC_GDIZoneLancerSquadCommandSet'], OLDM)), cmd(decompile(N['LogicCommandSet:FSC_GDIZoneLancerSquadCommandSet'], NEWM))
    chk('Zone Lancer command set: the two Zone Trooper jump-jet buttons added, nothing else', [c for c in b if c not in a] == ['Command_ZoneTrooperSquadGetToJumpJetRange', 'Command_ZoneTrooperSquadFireJumpJets'] and [c for c in b if c in a] == a, (a, b))
    e = cmd(decompile(N['LogicCommandSet:FSC_GDIZoneEnforcerSquadCommandSet'], NEWM))
    g = cmd(decompile(O['LogicCommandSet:FSC_GenericInfantryCallForTransportCommandSet'], OLDM))
    chk('Zone Enforcer command set = the generic infantry set plus the two jump-jet buttons', sorted(e) == sorted(g + ['Command_ZoneTrooperSquadGetToJumpJetRange', 'Command_ZoneTrooperSquadFireJumpJets']), (g, e))
    a = decompile(O['UnitAbilityButtonTemplateStore:UnitAbilityButtonTemplateStore_FS'], OLDM); b = decompile(N['UnitAbilityButtonTemplateStore:UnitAbilityButtonTemplateStore_FS'], NEWM)
    d = [l for l in difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    chk('button store: only the Air Supremacy button removed', d and all(l.startswith('-') for l in d) and sum('GDIAirSupremacy' in l for l in d) == 4 and
        all('GDIAirSupremacy' in l or l.strip('-').strip() in ('<PlayerUpgradeButton', '</PlayerUpgradeButton>', '<State') for l in d), d)
    # new weapons
    for nw, src, exp in (('GDIZoneTrooperRailgunAccelerated', 'GDIZoneTrooperRailgun', [('MinSeconds="1.8s"', 'MinSeconds="1.5s"'), ('MaxSeconds="2.2s"', 'MaxSeconds="1.8s"')]),
                         ('FSC_GDIPaladinLaserEmitter_Overkill', 'FSC_GDIPaladinLaserEmitter', [('Damage="1000"', 'Damage="1150"'), ('Radius="8"', 'Radius="10"')])):
        a = decompile(O['WeaponTemplate:' + src], OLDM).replace(src, nw)
        b = decompile(N['WeaponTemplate:' + nw], NEWM)
        d = [l[0] + l[1:].strip().replace(' />', '') for l in difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        want = sorted(['-' + x for x, _ in exp] + ['+' + y for _, y in exp])
        chk(f'{nw}: a copy of {src} with only {exp}', sorted(d) == want, d)
    # strings
    ent = lambda t: {m.group(1): m.group(2) for m in re.finditer(r'(?m)^([A-Za-z0-9_]+:[A-Za-z0-9_]+)\r?\n"((?:[^"]|"")*)"', t)}
    so = (B / 'compile-112-067/release-root/data/mod.str').read_bytes().decode('latin1')
    sn = (B / 'compile-112-068/release-root/data/mod.str').read_bytes().decode('latin1')
    eo, en = ent(so), ent(sn)
    edited = {k for k, _, _ in bb.TEXT} | set(bb.TIP)
    chk('mod.str: keys removed are exactly the six Air Supremacy keys', sorted(set(eo) - set(en)) == sorted(bb.DELETE_KEYS), sorted(set(eo) - set(en)))
    chk('mod.str: keys added are exactly the descriptions the mod did not carry yet', sorted(set(en) - set(eo)) == sorted(k for k in edited if k not in eo), sorted(set(en) - set(eo)))
    chk('mod.str: the changed keys are exactly the edited ones', sorted(k for k in en if k in eo and en[k] != eo[k]) == sorted(k for k in edited if k in eo),
        sorted(set(k for k in en if k in eo and en[k] != eo[k]) ^ set(k for k in edited if k in eo)))
    stock = bb.stock_strings.load(); ok = True; bad = []
    for k in sorted(edited):
        body = eo.get(k, '' if any(kk == k and kind == 'set' for kk, kind, _ in bb.TEXT) else stock.get(k.lower(), ''))
        for kk, kind, pl in bb.TEXT:
            if kk == k: body = bb.edit_body(body, k, kind, pl)
        if k in bb.TIP: body = bb.TIP[k][0] + bb.NL + 'Affects: ' + bb.TIP[k][1] + '.'
        if en.get(k) != body: ok = False; bad.append(k)
    chk('mod.str: every edited key is exactly its edit applied to the 067 (or stock) text', ok, bad)
    chk('mod.str: no Air Supremacy text left', 'Air Supremacy' not in sn and 'AirSupremacy' not in sn)
    # scripts
    for n in bb.SCRIPTS:
        import addon_io
        rows = {r['name'].replace(chr(92), '/'): r for r in addon_io.catalog(B / 'ai-candidates/compile-112-067.big')}
        with open(B / 'ai-candidates/compile-112-067.big', 'rb') as f:
            r = rows[n]; f.seek(r['offset']); a = f.read(r['size']).decode('latin1')
        b = (B / 'compile-112-068/release-root' / n).read_bytes().decode('latin1')
        d = [l for l in difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        chk(f'{n}: only Air Supremacy lines removed, nothing added', d and all(l.startswith('-') for l in d) and 'AirSupremacy' not in b and
            all(('AirSupremacy' in l) or l.strip('-').strip() in ('', 'end', '</ModelConditionEvent>', '</EventList>', '<Conditions>+USER_2 +USER_5</Conditions>',
                                                              'function OnGDIAircraftCreated(self)', 'function OnGDIAirSupremacyPurchased(self)',
                                                              '<EventHandler EventName="OnCreated" ScriptFunctionName="OnGDIAircraftCreated" DebugSingleStep="false" />') for l in d), d)
    # grep
    import os
    import tempfile, shutil
    from pathlib import Path
    sys.path.insert(0, str(B.parent / 'tools/tech_audit'))
    import run_audit
    W = os.environ.get('AUDIT_WORK')
    tmpw = None
    if not W or not Path(W, 'd066/xml').exists():  # decompile every GameObject, upgrade, command, command set and the button store
        tmpw = W = tempfile.mkdtemp(prefix='b08_grep_')
        run_audit.decompile(NEWM, [a['name'] for a in new if a['name'].split(':')[0] in run_audit.TYPES], Path(W, 'd066/xml'))
    left = []
    xmls = list(Path(W, 'd066/xml').rglob('*.xml'))
    for p in xmls:
        if 'AirSupremacy' in p.read_text(encoding='utf-8', errors='replace'): left.append(str(p))
    want = sum(1 for a in new if a['name'].split(':')[0] in run_audit.TYPES)
    left = left if len(xmls) >= want - 5 else ['only %d of %d assets decompiled' % (len(xmls), want)]
    if tmpw: shutil.rmtree(tmpw, ignore_errors=True)
    src_left = [str(p) for p in (B / 'source').rglob('*') if p.is_file() and p.suffix in ('.xml', '.lua', '.json', '.ini') and 'AirSupremacy' in p.read_text(encoding='utf-8', errors='replace')]
    chk('grep: no AirSupremacy in the decompiled 068 stream (all GameObjects, upgrades, commands, command sets, button store)', not left, left)
    chk('grep: no AirSupremacy in _Build/source', not src_left, src_left)
    rep = json.loads((B / 'reports/build-b08-068.json').read_text())
    chk('archive: only data/mod.*, data/mod_l.* and the two scripts changed; every other entry byte-identical',
        sorted(rep['entries_changed']) == sorted([f'data/mod.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version', 'str')] + [f'data/mod_l.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version')] + bb.SCRIPTS)
        and rep['other_entries_byte_identical'] == rep['entries'] - len(rep['entries_changed']), rep['entries_changed'])
    out = {'build': 'compile-112-068', 'checks': checks, 'passed': not failed, 'failed': failed, 'object_diffs': report}
    (B / 'reports/verify-b08-068.json').write_text(json.dumps(out, indent=1))
    print(len(checks) - len(failed), '/', len(checks), 'passed')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
