"""compile-112-068: B-08 (TW 0.1.5). Approved tech-coverage proposal, the owner's tech-audit decisions, Air Supremacy
removed, jump jets for the Zone Lancer and the Zone Enforcer.

Source edits: author_b08_068.py (log in reports/author-b08-068.txt). This tool turns the compile into the shipped stream:

  compile-112-068/mod_crawler.manifest          new compile of _Build/source (B-08 edits)
  compile-112-068-control/mod_crawler.manifest  control compile of the same source before the edits (equal to compile-112-067)

Stream (incremental merge into the shipped 067 stream, the 058 rule):
  CHANGED   source assets whose new compile differs from the control; the control copy must equal the shipped 067 copy.
  OVERRIDE  stock objects the source now overrides (in the new compile, not in the control, same key as a shipped asset):
            replace the shipped copy in place. verify_b08_068.py decompiles both and diffs them.
  NEW       new assets (two weapon variants, the Enforcer command set): appended to the stream.
  REMOVED   the Air Supremacy assets, dropped from the stream; nothing references them any more.
Scripts:   data/scripts/scripts.lua and scriptevents.xml: the shipped bytes with the Air Supremacy Lua removed (same edit as
           the source, author_b08_068.scripts_text, line endings kept).
Text:      data/mod.str, the asserted edits in TEXT below (docs/TECH_COVERAGE_IMPLEMENTED.md and docs/TECH_AUDIT.md say why).
Archive:   compile-112-067.big with data/mod.*, data/mod_l.* and the two script files replaced; every other entry byte-identical.
Writes reports/build-b08-068.json.
"""
import datetime, hashlib, json, re, shutil, struct, sys, tempfile
from pathlib import Path
from inventory import B, R, read_manifest
from stream_io import load, write, key
from build_lod_alias_112_055 import build_alias
from addon_io import catalog, sha
import author_b08_068 as author

sys.path.insert(0, str(B.parent / 'tools/tech_audit'))
import stock_strings  # noqa: E402

BUILD, PREV = 'compile-112-068', 'compile-112-067'
D, P = B / BUILD, B / PREV
ROOT = D / 'release-root'
F = ['bin', 'imp', 'relo', 'references', 'type_hash']
same = lambda a, b: all(a[f] == b[f] for f in F)

CHANGED = sorted(['GameObject:' + o for o in (
    'GDIZoneDefenderSquad', 'FSC_GDIZoneLancer', 'FSC_GDIZoneLancerSquad', 'FSC_GDIZoneEnforcer', 'FSC_GDIZoneEnforcerSquad', 'FSC_GDIPaladin',
    'FSC_GDISupportCrawler', 'FSC_GDISupportCrawler_StructureAircraft', 'FR_AI_FSC_GDISupportCrawler_StructureAircraft', 'GDIAirTower',
    'NODAvengerTank', 'NODSpiderDrone', 'NODTerrorDrone', 'NODObliterator', 'FSC_NODTemplarSquad', 'FSC_NODTemplar',
    'FSC_NODDefensiveCrawler', 'FSC_NODDefensiveCrawler_Deployed', 'FR_AI_FSC_NODDefensiveCrawler_Deployed')] +
    ['LogicCommandSet:GDIAirTowerCommandSet', 'LogicCommandSet:FSC_GDIZoneLancerSquadCommandSet',
     'UnitAbilityButtonTemplateStore:UnitAbilityButtonTemplateStore_FS'])
OVERRIDE = sorted('GameObject:' + o for o in author.OVERRIDES + author.STOCK_OVERRIDES)
NEW = sorted(['WeaponTemplate:GDIZoneTrooperRailgunAccelerated', 'WeaponTemplate:FSC_GDIPaladinLaserEmitter_Overkill',
              'LogicCommandSet:FSC_GDIZoneEnforcerSquadCommandSet'])
REMOVED = sorted(['UpgradeTemplate:Upgrade_GDIAirSupremacy', 'UpgradeTemplate:Upgrade_AirSupremacyLevelup',
                  'UpgradeTemplate:Upgrade_AirSupremacyDummyUpgrade', 'LogicCommand:Command_PurchaseUpgradeGDIAirSupremacy'])
SCRIPTS = ['data/scripts/scripts.lua', 'data/scripts/scriptevents.xml']
# The control compile of these three differs from the shipped copy only in binary layout: their decompiles are identical
# (checked by verify_b08_068.py), so the source is the shipped object and the edit is the only semantic change.
DRIFT_LAYOUT = ['GameObject:FR_AI_FSC_NODDefensiveCrawler_Deployed', 'GameObject:FSC_NODDefensiveCrawler_Deployed', 'GameObject:GDIZoneDefenderSquad']

# ------------------------------------------------------------------------------------------------------------------ text
BUL = '\\n' + '\xa0' * 5 + '\xbb '
NL = '\\n'  # mod.str stores a line break as the two characters backslash and n
EPP_L, CA_L = 'Electromagnetic Plating (Temple of Redemption)', 'Cybernetic Augmentation (Hand of Nod)'
TEXT = []  # (key, kind, payload); kinds: up (add an Upgrades line), drop (remove a list line), abil (add an Abilities line first), set (whole text)
for k, line in (('Desc:GDIZoneTrooper', 'Rail Accelerators (Advanced Battle Lab)'),
                ('Desc:GDIZoneDefender', 'Resonance Amplifiers (Space Command Uplink)'),
                ('Desc:FSC_Unit_GDIZoneLancerSquad', 'Laser Range-Finder (Tank Armory)'),
                ('Desc:GDIZoneCommando', 'Laser Range-Finder (Tank Armory)'),
                ('Desc:FSC_Unit_GDIPaladin', 'Overkill (Advanced Battle Lab)'),
                ('Desc:FSC_GDISupportCrawler', 'Thermobaric Missiles (Tech Center)'),
                ('Desc:FSC_GDISupportCrawler_StructureAircraft', 'Thermobaric Missiles (Tech Center)'),
                ('Desc:NODPhantom', EPP_L), ('Desc:NODPhantom', 'Disruption Modules (Temple of Redemption)'),
                ('Desc:AlienMechapede', 'Forcefield Generators (Technology Assembler)'), ('Desc:AlienMechapede', 'Ionizing Hulls (Storm Obelisk)')):
    TEXT.append((k, 'up', line))
for k in ('Desc:NODAvengerTank', 'Desc:NODBeamCannon', 'Desc:NODFlameTank', 'Desc:NODSpecterArtillery', 'Desc:NODSpiderDrone', 'Desc:NODVertigo',
          'Desc:NODHarvester', 'Desc:NODTerrorDrone', 'Desc:FSC_NODDefensiveCrawler', 'Desc:FSC_NODDefensiveCrawler_Deployed'):
    TEXT.append((k, 'up', EPP_L))
for k in ('Desc:NODCyborgInfantry', 'Desc:NODReaper', 'Desc:NODObliterator', 'Desc:FSC_Unit_NODTemplarSquad'):
    TEXT.append((k, 'up', CA_L))
TEXT += [('Desc:FSC_Unit_GDIZoneLancerSquad', 'abil', 'Jump Jets'), ('Desc:FSC_Unit_GDIZoneEnforcerSquad', 'abil', 'Jump Jets'),
         ('Desc:NODTerrorDrone', 'abil2', ('Stealthed while stationary (with Disruption Modules)', 'Detects Stealth')),
         ('Desc:NODPhantom', 'abil2', ('Stealthed while stationary (with Disruption Modules)', None)),
         ('Desc:NODHarvester', 'swap', ('Stealthed' + BUL, 'Stealthed (stays stealthed while docking with Disruption Modules)' + BUL))]
# The Buzzers have no description of their own in the mod; the stock text has no Upgrades list. A mod entry with both techs.
TEXT.append(('Desc:AlienBuzzers', 'set', 'Abilities:' + BUL + 'Clear garrisoned structures' + BUL + 'Combine with Alien vehicles' + NL + 'Upgrades:'
             + BUL + 'Ichor Plating (Stasis Chamber)' + BUL + 'Advanced Articulators (Stasis Chamber)'))
# research-button tooltips that name their units
TEXT += [('Desc:AlienAdvancedArticulators', 'swap', ('Ravagers, and the Mastermind', 'Ravagers, Buzzers, and the Mastermind')),
         ('Desc:UpgradeIonStormArmor', 'swap', ('Ichor Wraiths, ', 'Ichor Wraiths, Mechapedes, ')),
         ('Desc:NODDisruptionModules', 'swap', ('Upgrades all Disruption Towers, Deployed Phantoms, and Stealthed Harvesters',
                                                'Upgrades all Phantoms, Terror Drones, and Stealthed Harvesters')),
         # the research button's description key had no text in the mod or in stock: a tooltip with its units
         ('Desc:GDILaserRangeFinder', 'set', 'Upgrades the targeting systems of all Colossus Walkers, Falcon Commandos, Mammoth Tanks, MARVs, '
          'Paladin Tanks, Predator Tanks, Titan Walkers and Zone Lancers with Laser Range-Finders' + NL + 'Increases vision radius and attack range'
          + NL + NL + 'Left-click to begin researching')]
TEXT.append(('Desc:GDIZoneCommando', 'up', 'HE Ammo (Tank Armory)'))  # real on the unit (B-07 audit), missing from its text
# text-only mismatches the owner decided to remove, and Air Supremacy
for k, line in (('Desc:NODPowerPlant', 'Blue Tiberium Core (Chemical Plant)'), ('Desc:NODSaboteur', 'Blue Tiberium Core (Chemical Plant)'),
                ('Desc:GDIKodiak', 'HE Ammo (Tank Armory)'), ('Desc:GDIGolumCannon', 'Sonic Weaponry (Space Command Uplink)'),
                ('Desc:GDIOrca', 'Air Supremacy (Airfield)'), ('Desc:GDIHammerhead', 'Air Supremacy (Airfield)'), ('Desc:GDIFirehawk', 'Air Supremacy (Airfield)'),
                ('Desc:GDIAirfield', 'Air Supremacy'), ('Desc:NODPowerPlantPVEGameMode', 'Blue Tiberium Core (Chemical Plant)'),
                ('Desc:GDIRippleRocketBattery', 'Sonic Weaponry (Space Command Uplink)'), ('Desc:GDIBarracks', 'Tiberium Field Suits (Command Post)'),
                # the Firestorm Disruption Tower cannot be edited (see author_b08_068.STOCK_OVERRIDES): its text stops claiming the tech
                ('Desc:NODDisruptionTower', 'Disruption Modules (Temple of Redemption)')):
    TEXT.append((k, 'drop', line))
DELETE_KEYS = ['Desc:GDIAirSupremacy', 'UpgradeName:GDIAirSupremacy', 'UpgradeDesc:GDIAirSupremacy', 'UpgradeType:GDIAirSupremacy',
               'UpgradePrereq:GDIAirSupremacy', 'Name:GDIAirSupremacy']
# Tech tooltips (the research button's text and the upgrade description) name every unit the tech affects in the data
# (the list is checked against the audit by verify_b08_068.py).
AFFECTS = {
    'UpgradeDesc:FSC_FSC_NODElectromagneticPlating': 'Improves vehicle and aircraft armor and resistance to EMP.',
    'UpgradeDesc:FSC_CyberneticAugmentation': 'Improves cyborg armor and movement speed.',
    'UpgradeDesc:FSC_GDIArmoryRailgunTechAccelerator': 'Increases railgun rate of fire.',
    'UpgradeDesc:FSC_GDIEnhancedResonanceTech': 'Improves sonic weapon damage.',
    'UpgradeDesc:FSC_GDIOverkill': 'Increases the blast radius of affected weapons.',
}
TIP = {  # key: (text, units); the units are the audit's "really affected" list for the tech (verify_b08_068 checks it)
    'UpgradeDesc:FSC_FSC_NODElectromagneticPlating': ('Improves vehicle and aircraft armor and resistance to EMP.',
        'Avenger Tank, Basilisk, Beam Cannon, Centurion, Cobra, Eiffel, Flame Tank, Flame Tank MK.II, Harpy, Indra, Montauk, Nod Defensive Crawler, '
        'Phantom, Salamander, Scorpion Tank MK.II, Siren, Specter Artillery, Spider Drone, Stealth Tank MK.II, Stealthed Harvester, Terror Drone, '
        'Underminer, Vertigo Bomber, Viper, Widow'),
    'UpgradeDesc:FSC_CyberneticAugmentation': ('Improves infantry and cyborg armor and movement speed.',
        'Black Hand, Cobra Commando, Confessor Cabal, Cyborg Gunners, Cyborg Obliterator, Cyborg Reaper, Fanatics, Militant Rocket Squad, '
        'Militants, Saboteur, Shadow Team, Templar Squad, Tiberium Troopers'),
    'UpgradeDesc:FSC_GDIArmoryRailgunTechAccelerator': ('Increases railgun rate of fire.',
        'Colossus Walker, Guardian Cannon, Mammoth Tank, Mammoth Tank MK.II, Mammoth Walker MK.II, Paladin Tank, Predator Tank, Sheppard Tank, '
        'Titan Walker, Zone Troopers'),
    'UpgradeDesc:FSC_GDIEnhancedResonanceTech': ('Improves sonic weapon damage.',
        'Mastodon, Shockwave, Sonic Emitter, Zone Defenders, Zone Raiders, Zone Shatterer'),
    'UpgradeDesc:FSC_GDIOverkill': ('Increases the damage and blast radius of affected weapons.',
        'Arcus, Behemoth Walker, Bulldog, Hammerhead MK.II, Hunter Tank, Kodiak Battlecruiser, Mammoth Tank MK.II, Mastodon, Orca MK.IV, Paladin'),
}
NEW_KEYS = {}  # filled from stock or written here when the mod has no entry yet


def entries(s, k):
    return list(re.finditer(r'(?m)^' + re.escape(k) + r'\r?\n"((?:[^"]|"")*)"', s))


def edit_body(body, k, kind, pl):
    if kind == 'up':
        assert NL + 'Upgrades:' in body or body.startswith('Upgrades:'), k
        assert (BUL + pl) not in body, (k, pl, 'already there')
        head, ups = body.split('Upgrades:', 1)
        if ups == BUL + 'None':
            return head + 'Upgrades:' + BUL + pl
        assert NL not in ups.replace(BUL, ''), (k, 'Upgrades is not the last section')
        return head + 'Upgrades:' + ups + BUL + pl
    if kind == 'drop':
        assert body.count(BUL + pl) == 1, (k, pl, body.count(BUL + pl))
        nb = body.replace(BUL + pl, '')
        return nb
    if kind == 'abil':
        assert body.startswith('Abilities:' + BUL) and (BUL + pl) not in body, k
        return 'Abilities:' + BUL + pl + body[len('Abilities:'):]
    if kind == 'abil2':  # add after a given Abilities line (or as the last Abilities line)
        line, after = pl
        assert (BUL + line) not in body
        if after:
            assert body.count(BUL + after) == 1, (k, after)
            return body.replace(BUL + after, BUL + after + BUL + line)
        head, rest = body.split(NL + 'Upgrades:', 1)
        head = head if not head.endswith(BUL + 'None') else head[:-len(BUL + 'None')]
        return head + BUL + line + NL + 'Upgrades:' + rest
    if kind == 'swap':
        old, new = pl
        assert body.count(old) == 1, (k, old)
        return body.replace(old, new)
    if kind == 'set':
        return pl
    raise ValueError(kind)


def apply_text(s, stock):
    log = []
    for k, kind, pl in TEXT:
        ms = entries(s, k)
        if not ms:  # the mod has no entry yet: start from the stock text (or an empty one for 'set')
            base = '' if kind == 'set' else stock[k.lower()]
            s = s.rstrip('\r\n') + '\r\n\r\n' + k + '\r\n"' + base + '"\r\nEND\r\n'
            NEW_KEYS[k] = 'stock' if kind != 'set' else 'new'
            ms = entries(s, k)
        for m in reversed(ms):
            body = m.group(1)
            nb = edit_body(body, k, kind, pl)
            s = s[:m.start(1)] + nb + s[m.end(1):]
            log.append({'key': k, 'kind': kind, 'payload': pl, 'copies': len(ms), 'before': body, 'after': nb})
    for k in DELETE_KEYS:
        ms = list(re.finditer(r'(?m)^' + re.escape(k) + r'\r?\n"(?:[^"]|"")*"\r?\nEND\r?\n(?:\r?\n)?', s))
        assert len(ms) == 1, k
        s = s[:ms[0].start()] + s[ms[0].end():]
        log.append({'key': k, 'kind': 'delete'})
    for k, (text, units) in TIP.items():
        ms = entries(s, k)
        assert len(ms) == 1 and ms[0].group(1) == AFFECTS[k], (k, ms and ms[0].group(1))
        nb = text + NL + 'Affects: ' + units + '.'
        s = s[:ms[0].start(1)] + nb + s[ms[0].end(1):]
        log.append({'key': k, 'kind': 'tooltip', 'before': AFFECTS[k], 'after': nb})
    assert 'AirSupremacy' not in s and 'Air Supremacy' not in s, 'an Air Supremacy string is left'
    return s, log


def main():
    stock = stock_strings.load()
    bh, base = load(B / 'baseline/data/mod.manifest')
    _, dep = load(P / 'release-root/data/mod.manifest')
    dm = {key(a): a for a in dep}
    _, new = load(D / 'mod_crawler.manifest'); _, ctl = load(B / 'compile-112-068-control/mod_crawler.manifest')
    N = {a['name']: a for a in new if a['bin']}; C = {a['name']: a for a in ctl if a['bin']}
    assert set(C) <= set(N), set(C) - set(N)
    ch = sorted(n for n in C if not same(N[n], C[n]))
    assert ch == CHANGED, {'unexpected': sorted(set(ch) - set(CHANGED)), 'missing': sorted(set(CHANGED) - set(ch))}
    for n in ch:
        assert key(C[n]) == key(N[n]) and key(C[n]) in dm, n
        if n.split(':', 1)[1] in author.REBASE or n in DRIFT_LAYOUT:  # proven by decompile-and-diff instead (verify_b08_068)
            continue
        assert same(C[n], dm[key(C[n])]), ('drift: shipped 067 differs from the control compile', n)
    only = sorted(set(N) - set(C))
    assert only == sorted(OVERRIDE + NEW), {'unexpected': sorted(set(only) - set(OVERRIDE + NEW)), 'missing': sorted(set(OVERRIDE + NEW) - set(only))}
    for n in OVERRIDE: assert key(N[n]) in dm, n
    for n in NEW: assert key(N[n]) not in dm, n
    D_by_name = {a['name']: a for a in dep}
    rem = {key(D_by_name[n]) for n in REMOVED}
    result = {key(a): a for a in dep}
    for n in ch + OVERRIDE: result[key(N[n])] = N[n]
    ordered = [result[key(a)] for a in dep if key(a) not in rem] + [N[n] for n in NEW]
    rem_ids = {(int(D_by_name[n]['type_id'], 16), int(D_by_name[n]['instance_id'], 16)) for n in REMOVED}
    still = [(a['name'], r) for a in ordered for r in a['references'] if tuple(r) in rem_ids]
    assert not still, still
    known = {key(a) for a in ordered}
    for mp in (R / 'references/TW').glob('*.manifest'): known.update(key(a) for a in read_manifest(mp)[1])
    known.update(key(a) for a in base)
    known -= rem
    taken = ch + OVERRIDE + NEW
    missing = [(n, f'{t:08x}:{i:08x}') for n in taken for t, i in N[n]['references'] if f'{t:08x}:{i:08x}' not in known]
    assert not missing, missing
    U = lambda b, p: struct.unpack_from('<I', b, p)[0]
    def offs(blob):
        if not blob: return []
        v = list(struct.unpack('<' + 'I' * (len(blob) // 4), blob)); assert v.pop() == 0xffffffff; return v
    for n in taken:
        a = N[n]
        for p in offs(a['relo']): assert p + 4 <= len(a['bin']) and 0 < U(a['bin'], p) <= len(a['bin']), (n, 'relo')
        for p in offs(a['imp']): assert p + 4 <= len(a['bin']) and U(a['bin'], p) < len(a['references']), (n, 'imp')
    if ROOT.exists(): shutil.rmtree(ROOT)
    out = ROOT / 'data/mod.manifest'; out.parent.mkdir(parents=True)
    write(out, ordered, inherited_header=bh)
    _, chk = load(out); cm = {key(a): a for a in chk}
    tk = {key(N[n]) for n in taken}
    untouched = sum(1 for a in dep if key(a) not in tk and key(a) not in rem and all(a[f] == cm[key(a)][f] for f in F + ['instance_hash']))
    assert untouched == len(dep) - len(ch) - len(OVERRIDE) - len(REMOVED), untouched
    assert all(same(cm[key(N[n])], N[n]) for n in taken)
    assert len(chk) == len(dep) - len(REMOVED) + len(NEW)
    shutil.copy2(P / 'release-root/data/mod.version', ROOT / 'data/mod.version')
    s = (P / 'release-root/data/mod.str').read_bytes().decode('latin1')
    s2, tlog = apply_text(s, stock)
    (ROOT / 'data/mod.str').write_bytes(s2.encode('latin1'))
    h, n_alias = build_alias(out, ROOT / 'data/mod_l.manifest')
    # scripts: the shipped bytes with the Air Supremacy Lua removed
    root_big = B / 'ai-candidates' / (PREV + '.big')
    pinned = json.loads((B.parent / 'inputs/INPUTS.json').read_text())[PREV + '.big']['sha256']
    assert sha(root_big) == pinned, 'the 067 archive is not the pinned input'
    rows = catalog(root_big); names = [r['name'] for r in rows]
    kf = lambda nm: nm.replace(chr(92), '/')
    byname = {kf(r['name']): r for r in rows}
    tmp = Path(tempfile.mkdtemp(prefix='b08_scripts_'))
    with root_big.open('rb') as f:
        for n in SCRIPTS:
            r = byname[n]; f.seek(r['offset']); (tmp / Path(n).name).write_bytes(f.read(r['size']))
    author.scripts_text(tmp)
    (ROOT / 'data/scripts').mkdir(parents=True, exist_ok=True)
    for n in SCRIPTS: shutil.copy2(tmp / Path(n).name, ROOT / n)
    shutil.rmtree(tmp)
    for n in SCRIPTS:  # the source carries the same edit (only the line endings of the source's scripts.lua differ, as before)
        a, b = (ROOT / n).read_bytes().replace(b'\r\n', b'\n'), (B / 'source' / n).read_bytes().replace(b'\r\n', b'\n')
        assert a == b, n
    REPL = [f'data/mod.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version', 'str')] + [f'data/mod_l.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version')] + SCRIPTS
    new_data = {n: (ROOT / n).read_bytes() for n in REPL}
    dest = B / 'ai-candidates' / (BUILD + '.big'); pending = dest.with_suffix('.big.pending')
    if dest.exists(): dest.unlink()
    for n in REPL: assert [kf(x) for x in names].count(n) == 1, n
    enc = [n.replace('/', chr(92)).encode('ascii') + b'\0' for n in names]
    start = 16 + sum(8 + len(e) for e in enc)
    sizes = [len(new_data[kf(r['name'])]) if kf(r['name']) in new_data else r['size'] for r in rows]
    order = sorted(range(len(rows)), key=lambda i: rows[i]['offset'])
    offs_ = {}; cur = start
    for i in order: offs_[i] = cur; cur += sizes[i]
    total = cur; assert total < 2 ** 32
    with root_big.open('rb') as src, pending.open('wb') as o:
        o.write(b'BIG4' + struct.pack('<I', total) + struct.pack('>II', len(rows), start))
        for i, e in enumerate(enc): o.write(struct.pack('>II', offs_[i], sizes[i]) + e)
        assert o.tell() == start
        for i in order:
            r = rows[i]; k = kf(r['name'])
            if k in new_data: o.write(new_data[k]); continue
            src.seek(r['offset']); left = r['size']
            while left:
                b = src.read(min(left, 8 << 20)); assert b; o.write(b); left -= len(b)
        assert o.tell() == total
    new_rows = catalog(pending); assert [r['name'] for r in new_rows] == names
    changed = []
    with root_big.open('rb') as a, pending.open('rb') as b:
        for ro, rn in zip(rows, new_rows):
            k = kf(ro['name'])
            if k in new_data:
                b.seek(rn['offset']); assert b.read(rn['size']) == new_data[k]; changed.append(k); continue
            assert ro['size'] == rn['size'], ro['name']
            ha = hashlib.sha256(); hb = hashlib.sha256(); a.seek(ro['offset']); b.seek(rn['offset']); left = ro['size']
            while left:
                x = a.read(min(left, 8 << 20)); y = b.read(len(x)); ha.update(x); hb.update(y); left -= len(x)
            assert ha.digest() == hb.digest(), ro['name']
    pending.replace(dest)
    rep = dict(build=BUILD, task='B-08', method='incremental merge into the shipped 067 stream (new vs control compile, control equal to shipped; '
               'stock overrides replace their shipped copy; new assets appended; Air Supremacy assets removed), strings in data/mod.str, '
               'scripts edited, alias regenerated',
               changed_assets=ch, override_assets=OVERRIDE, new_assets=NEW, removed_assets=REMOVED, assets_total=len(ordered),
               untouched_assets_byte_identical=untouched, alias_assets=n_alias,
               text_edits=[{k: v for k, v in t.items() if k in ('key', 'kind', 'payload')} for t in tlog], new_string_keys=NEW_KEYS,
               archive=str(dest), bytes=total, sha256=sha(dest), entries=len(rows), entries_changed=changed,
               other_entries_byte_identical=len(rows) - len(changed), previous_build=PREV, previous_sha256=pinned,
               created_at=datetime.datetime.now().astimezone().isoformat(), passed=True)
    (B / 'reports/build-b08-068.json').write_text(json.dumps(rep, indent=2, ensure_ascii=False))
    (B / 'reports/build-b08-068-text.json').write_text(json.dumps(tlog, indent=1, ensure_ascii=False))
    print(json.dumps({k: rep[k] for k in ('build', 'changed_assets', 'override_assets', 'new_assets', 'removed_assets', 'untouched_assets_byte_identical', 'sha256', 'entries_changed')}, indent=1))


if __name__ == '__main__':
    main()
