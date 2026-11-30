"""Localisation sweep (M-31 prep): applies the owner's rules 1-7 to every tech description of TW and KW.
Read-only: writes only _shared/docs/localisation_sweep_{TW,KW}.json and _shared/docs/LOCALISATION_SWEEP.md.
Run:  python -I _shared/tools/localisation_sweep.py
Data: sweep_data.py (audit REAL-effect sets, junk removed; roster kindof for classes)."""
import json, re, sys, collections
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sweep_data as D
R = D.R; OUT = R / '_shared/docs'

# --- editorial decisions (each is a rule application the data cannot make alone) -------------------------------
BASE_FIX = {  # tech -> text with every unit naming removed (rules 1, 5)
    'Upgrade_GDIOverkill': 'Increases the damage and blast radius of affected weapons.',
    'Upgrade_CyberneticAugmentation': 'Improves infantry and cyborg armor and movement speed.',
    'Upgrade_FSC_NODElectromagneticPlating': 'Improves vehicle and aircraft armor and resistance to EMP.',
    'Upgrade_GDIArmoryRailgunTechAccelerator': 'Increases railgun rate of fire.',
    'Upgrade_GDIEnhancedResonanceTech': 'Improves sonic weapon damage.',
}
ODD = {  # rule 4: odd upgrade, name EVERY affected unit whatever the count (owner named Propaganda Broadcasts)
    'Upgrade_PropagandaBuff': 'owner example',
}
SCRIN_LIST = lambda x: x
TOOLTIP_FIX = {  # button Desc: tooltips that list units by hand: (text found, replacement). Class text where more than 4 are affected (rule 3); names plus type where 4 or fewer (rule 2).
    'Upgrade_AlienAdvancedArticulators': [('Disintegrators, Assimilators, Shock Troopers, Ravagers, Buzzers, and the Mastermind', 'Scrin infantry'), ('Disintegrators, Assimilators, Buzzers, Shock Troopers, Ravagers, and the Mastermind', 'Scrin infantry')],
    'Upgrade_AlienMinorForcefieldGenerator': [('Hive Stalkers, Ichor Contaminators, Razorbacks, Ichor Harvesters, Stingrays, Stormriders, and Ichor Wraiths', 'Scrin infantry, vehicles and aircraft')],
    'Upgrade_AlienReactorForcefieldGenerator': [('Devourer Tanks, Ichor Corrupters, Mechapedes, Mobile Warp Beacons, Annihilator Tripods, Devastator Warships, Planetary Assault Carriers, the Eradicator Hexapod, the Planetary Annihilator, and the Conqueror Battleship', 'Scrin vehicles and aircraft')],
    'Upgrade_AlienShockTrooperShockPods': [('Shock Troopers and Stormriders with Ion Weapons', 'Shock Troopers and Stormriders (Scrin infantry and aircraft) with Ion Weapons')],
    'Upgrade_BlackHandBlackTemplarsUpgrade': [('all Militant Rifle and Rocket Squads', 'all Militant Rifle Squads, Militant Rocket Squads and Confessor Cabals (Nod infantry)')],
    'Upgrade_BlueIchorInfusion': [('Disintegrators, Ravagers, Shard Cannons, Shard Missile Batteries, Ichor Contaminators, Devourer Tanks, Ichor Corrupters, Annihilator Tripods, Ichor Wraiths, the Eradicator Hexapod, the Planetary Annihilator, and the Conqueror Battleship', 'Scrin infantry, vehicles and aircraft')],
    'Upgrade_CeramicArmor': [('all Aircraft trained from the airfield', 'all aircraft trained from the airfield (Firehawk, Hammerhead Gunship, Orca Battle Fortress, Orca Fighter)')],
    'Upgrade_ContaminationField': [('the weapon of all Tiberium Troopers', 'the weapons of Cobra Commandos, Liquefier Tanks and Tiberium Troopers (Nod infantry and vehicles)')],
    'Upgrade_GDIFieldSuits': [('all Riflemen and Missile Squads, Combat Engineers, Grenadier Squads, Sniper Teams, and Combat Medic Teams', 'all GDI infantry')],
    'Upgrade_GDILaserRangeFinderUpgrade': [('Predator Tanks, Paladin Tanks, Mammoth Tanks, Colossus Walkers, Zone Lancers, the Zone Commando and the MARV', 'GDI infantry and vehicles'), ('all Colossus Walkers, Falcon Commandos, Mammoth Tanks, MARVs, Paladin Tanks, Predator Tanks, Titan Walkers and Zone Lancers', 'all GDI infantry and vehicles')],
    'Upgrade_IchorPlating': [('all Buzzers, Disintegrators, Assimilators, Shock Troopers, Ravagers, and the Mastermind', 'all Scrin infantry')],
    'Upgrade_IonStormArmor': [('all Hive Stalkers, Stormriders, Ichor Wraiths, Mechapedes, Devastator Warships, Planetary Assault Carriers, and the Conqueror Battleship', 'all Scrin infantry, vehicles and aircraft')],
    'Upgrade_NODDisruptionModules': [('Disruption Towers, Phantoms, Stealthed Harvesters, and Terror Drones', 'Disruption Towers, Phantoms, Stealthed Harvesters, and Terror Drones (Nod vehicles and structures)'), ('all Phantoms, Terror Drones, and Stealthed Harvesters', 'all Phantoms, Terror Drones, and Stealthed Harvesters (Nod vehicles)')],
    'Upgrade_NODDozerBlades': [('all Scorpion Tanks and Reckoners with Dozer Blades', 'all Scorpion Tanks and Reckoners (Nod vehicles) with Dozer Blades')],
    'Upgrade_NODQuadTurrets': [('all Defense Turret Hubs', 'the Shredder Turret Hub, Laser Turret and SAM Turret (Nod structures)')],
    'Upgrade_NODBansheeExplosiveMixture': [('all Banshee Bombers', 'all Banshee Bombers (Nod aircraft)')],
    'Upgrade_OverlordsCalling': [('Shock Trooper and Ravager Squads', 'Shock Trooper and Ravager Squads (Scrin infantry)')],
    'Upgrade_TravelerEngines': [('all Devastator Warships, Planetary Assault Carriers, and the Conqueror Battleship', 'all Devastator Warships, Planetary Assault Carriers, and the Conqueror Battleship (Scrin aircraft)')],
}
TOOLTIP_FLAG = {  # tooltips that name units the data cannot confirm: left unchanged, listed for the owner
    'Upgrade_AlienShockTrooperBlinkPack': 'names 4 units; the data finds no affected set to check them or give the type',
    'Upgrade_ChannelingNetwork': 'names 2 units; no data set to check them or give the type',
    'Upgrade_CorrosiveIchor': 'names the Ichor Spore Pod, which is not in the roster set (data: Ichor Contaminator, Ichor Corrupter)',
    'Upgrade_EMPGrenades': 'names Grenadier Squads; no data set, type not stated',
    'Upgrade_FirehawkStratofighterBooster': 'names the Firehawk; no data set, type not stated',
    'Upgrade_IonEMPStorm': 'names Stormriders, Lightning Spikes and Storm Columns; the data set holds only Phantasm and Stormrider',
    'Upgrade_IonRetribution': 'names 4 units incl. Explorers; the data set holds Ichor Harvester, Stingray, Stormrider',
    'Upgrade_NODEmpBurst': 'names Raider Buggies, Cyborg Pummelers and the Cyborg Commando; no data set',
    'Upgrade_NODStealthGenerator': 'names the Venom; no data set, type not stated',
    'Upgrade_PlanetaryDevastation': 'odd upgrade with per-unit effects (Devastator Warship shells, Razorback and Carrier drones); the data set has 6 units, the text names 3: owner to say if all six are named',
    'Upgrade_PropagandaBuff': 'rule 4: names Reckoners, Purifier Warmechs, the Dark Twilight and the Leviathan, which equals the data set; compliant as is',
    'Upgrade_AvatarCommandeer': 'names the Purifier Warmech; no data set, type not stated',
}
KEEP_DESC = {  # the text already names the affected class itself, which IS the full set (rule 1 holds)
    t: 'text names the crawler class itself ("defensive/offensive/support crawlers"), which is the whole affected set; unchanged'
    for t in ['Upgrade_FSC_GDIWeaponizedDefensiveCrawlers', 'Upgrade_FSC_GDIWeaponizedOffensiveCrawlers', 'Upgrade_FSC_GDIWeaponizedSupportCrawlers',
              'Upgrade_FSC_NODWeaponizedDefensiveCrawlers', 'Upgrade_FSC_NODWeaponizedOffensiveCrawlers', 'Upgrade_FSC_NODWeaponizedSupportCrawlers']}
SKIP_DESC = {  # tooltip and data disagree about the affected set: neither label is changed, the owner decides
    'Upgrade_IonEMPStorm', 'Upgrade_IonRetribution', 'Upgrade_CorrosiveIchor', 'Upgrade_PlanetaryDevastation'}
EXTRA = {('KW', 'Upgrade_NODDisruptionModules'): ('Disruption Tower', 'structure', 'Nod')}  # KW-only unit named by the KW tooltip and by TW docs (KW 0.1.4 differs)
CLASS_WORDS = re.compile(r'vehicle|aircraft|infantry|structure|walker|crawler|cyborg|railgun|sonic|laser|flame|missile|minigun|particle|burning|building|tank|squad|member', re.I)
ORDER = ['infantry', 'vehicle', 'aircraft', 'structure']
PLURAL = {'infantry': 'infantry', 'vehicle': 'vehicles', 'aircraft': 'aircraft', 'structure': 'structures'}

def phrase(classes, factions=()):
    c = [PLURAL[k] for k in ORDER if k in classes]
    out = c[0] if len(c) == 1 else ', '.join(c[:-1]) + ' and ' + c[-1]
    return (factions[0] + ' ' + out) if len(factions) == 1 else out

def union(affs):
    """merge the affected sets of techs that share one label (GDI/Nod weaponized crawlers)"""
    names, classes, facs = set(), collections.defaultdict(list), set()
    for a in affs:
        names |= set(a['names']); facs |= set(a['factions'])
        for k, v in a['classes'].items():
            for x in v:
                if x not in classes[k]: classes[k].append(x)
    return dict(n=len(names), names=sorted(names), classes={k: sorted(v) for k, v in classes.items()}, factions=sorted(facs))

def decide(tech, old, aff):
    """-> (rule, new_text, note). Text handled with real newlines."""
    n = aff['n']; classes = aff['classes']; names = aff['names']; fac = aff['factions']
    if tech in KEEP_DESC: return 'R2', old, KEEP_DESC[tech]
    if tech in SKIP_DESC: return 'owner', old, 'tooltip and data disagree on the affected set; not changed, see the owner list'
    if n == 0:
        return 'n/a', old, 'no affected-unit set in the data (unlock, ability or host-unit tech); text left as is'
    base = BASE_FIX.get(tech, old)
    base = re.sub(r'\nAffects:.*$', '', base, flags=re.S)           # drop old partial unit lists
    if tech in ODD:
        return 'R4', base + '\nAffects: ' + ', '.join(names) + '.', ODD[tech]
    if n <= 4:
        low = base.lower()
        if all(re.sub(r' mk\.?\w*$', '', x.lower()) in low for x in names):
            return 'R2', base, 'text already names every affected unit'
        return 'R2', base + '\nAffects ' + phrase(classes, fac) + ': ' + ', '.join(names) + '.', ''
    if CLASS_WORDS.search(base):
        return 'R3', base, 'text already describes a class; no unit names'
    return 'R3', base + '\nAffects ' + phrase(classes, fac) + '.', ''

def build(ed):
    tw = ed == 'TW'
    src = D.load_tw() if tw else D.load_kw()
    aff = D.affected(ed)
    for (e, tech), (nm, cl, fa) in EXTRA.items():
        if e == ed:
            a = aff[tech]; a['names'] = sorted(a['names'] + [nm]); a['n'] += 1; a['classes'].setdefault(cl, []).append(nm)
            a['factions'] = sorted(set(a['factions']) | {fa})
    audit = json.load(open(R / 'TW/reports/b08/tech-audit.json', encoding='utf8'))['tech']
    strmap = D._str_map() if tw else D._csf_names()[0]
    enc = (lambda x: x.replace('\n', '\\n')) if tw else (lambda x: x)
    def text(key, fallback=''):
        raw = strmap.get(key.lower()) if key else None
        if raw is None: raw = fallback or ''
        return raw.replace('\\n', '\n') if tw else raw
    by_key = collections.defaultdict(list)
    for t, v in src.items():
        if v['key'] and v['key'] != 'None': by_key[v['key']].append(t)
    rows, labels = [], {}
    def add(row, key, tech):
        rows.append(row)
        if row['changed']:
            if key in labels and labels[key]['new'] != enc(row['new']):
                row['note'] += ' CONFLICT with ' + labels[key]['tech']; return
            labels[key] = dict(tech=tech, rule=row['rule'], kind=row['kind'], old=enc(row['old']), new=enc(row['new']))
    for t, v in src.items():
        a = aff[t]; cls = {k: len(x) for k, x in a['classes'].items()}
        kd = v['key'] if v['key'] and v['key'] != 'None' else None
        btn = [b['desc'] for b in audit.get(t, {'buttons': {}})['buttons'].values() if b.get('desc')]
        kt = btn[0] if btn and btn[0] != kd else None
        if kd:
            ua = union([aff[x] for x in by_key[kd]])
            old = text(kd, v['text']); rule, new, note = decide(t, old, ua)
            if len(by_key[kd]) > 1: note = (note + ' shared label: ' + ', '.join(x[8:] for x in by_key[kd])).strip()
            add(dict(tech=t, name=v['name'], kind='desc', key=kd, n=ua['n'], classes={k: len(x) for k, x in ua['classes'].items()}, names=ua['names'],
                     rule=rule, old=old, new=new, note=note, changed=new != old), kd, t)
        if kt and strmap.get(kt.lower()) is not None:
            old = text(kt); new = old; note = ''; rule = 'n/a'
            fixes = TOOLTIP_FIX.get(t, [])
            hit = [(f, r) for f, r in fixes if f in old]
            if hit:
                new = new.replace(hit[0][0], hit[0][1]); rule = 'R3' if a['n'] > 4 else 'R2'
            elif fixes:
                note = 'FIX NOT APPLIED: the tooltip text of this edition differs from the text the fix was written against'
            if t in TOOLTIP_FLAG: note = (note + ' ' + TOOLTIP_FLAG[t]).strip()
            add(dict(tech=t, name=v['name'], kind='tooltip', key=kt, n=a['n'], classes=cls, names=a['names'],
                     rule=rule, old=old, new=new, note=note, changed=new != old), kt, t)
        elif not kd:
            rows.append(dict(tech=t, name=v['name'], kind='-', key=None, n=a['n'], classes={}, names=[], rule='n/a', old='', new='', note='no description label', changed=False))
    return rows, labels

def flags(ed, rows):
    out = []
    for r in rows:
        if r['key'] is None: continue
        if r['rule'] == 'n/a' and re.search(r'Grenadier|Firehawk|Pitbull|Orca|Venom|Purifier|Zone Trooper|Banshee|Turret|squad', r['old'], re.I):
            out.append((r['tech'], 'names its host unit but the data finds no affected unit; left unchanged'))
    return out

def md_cell(s): return s.replace('|', '\\|').replace('\n', '<br>')

def main():
    res = {ed: build(ed) for ed in ('TW', 'KW')}
    for ed, (rows, labels) in res.items():
        doc = {'edition': ed,
               'format': 'TW: STR value as authored in data/mod.str (literal backslash-n, cp1252 0xA0 bullets)' if ed == 'TW' else 'KW: whole CSF label with real newlines, applied like tech-strings-c37.json (before/after)',
               'labels': labels}
        if ed == 'KW':
            doc['set'] = {k: {'before': v['old'], 'after': v['new']} for k, v in labels.items()}
        (OUT / f'localisation_sweep_{ed}.json').write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding='utf-8')
    L = ['# Localisation sweep: tech and upgrade descriptions (TW and KW)', '',
         'Generated by `_shared/tools/localisation_sweep.py` from the audit data; read-only prep (M-31, Melchior). The apply step is mechanical: '
         'TW `data/mod.str` authoring from `localisation_sweep_TW.json`, KW `tech-strings-*.json` (the `set` block of `localisation_sweep_KW.json` has the same shape) applied by `build_kw_localization.py`.', '',
         '**Baseline:** every `old` text equals the live string source today (TW `compile-112-068` `mod.str`, KW `_Build/candidate/cnc3.csf`, which already carries `tech-strings-c37.json`). The KW apply step must therefore assert against the c37 `after` text. Two labels exist per stock tech: the `UpgradeDesc:` text (kind `desc`) and the research-button `Desc:` tooltip (kind `tooltip`); FSC techs use one label for both.', '',
         '## Rules applied (owner, 2026-11-19)', '',
         '1. Name ALL the units a tech affects or none. 2. At most 4 affected: name them all AND state the general type. 3. More than 4: describe by class, no unit list. '
         '4. Odd upgrades (no similar family): name every unit. 5. Effect wording is generic ("Increases railgun rate of fire"). 6. The unit-side Upgrades list only names techs. 7. Keep style, colour tags and numbers.', '',
         'Affected sets: the audit\'s REAL-effect objects (TW `reports/b08/tech-audit.json`, KW `reports/tech-audit-c37.json`), junk removed (mutant, Tiberium, PVE, husk, helper and CDM objects), collapsed by display name. '
         'KW keeps only the roster ids (`tech-coverage-c37-KW.json`) plus the ids TW\'s audit also finds, because KW\'s raw audit lists hundreds of helper objects. Class comes from the roster `kindof`; a few objects outside the roster are classed by hand (see Hand decisions).', '']
    # owner list
    L += ['## Needs the owner (not decided from data)', '']
    owner = [
        ('Rule 4 judgment', 'Propaganda Speakers is treated as an odd upgrade (the owner\'s own example) and names every affected unit. Battle Drones (TW: Combat Engineer, Guardian MRT, Orca Battle Fortress, War Factory, Medical Bay, Reclamator Hub) also spans unrelated units: the sweep treats it as class text; say if it should name all six instead.'),
        ('Rule 4 judgment', 'Overlord\'s Calling (2 infantry squads) and Black Templars (3 infantry squads) are written as rule 2 (names plus type), since they affect a similar family. Overlord\'s Blessing has no affected unit in the data (structure and Ichor Seed effect), left unchanged.'),
        ('Class of structures', 'Laser Fencing (14 Nod buildings) and Sonic Repulsion Field (15 GDI buildings) are classed `structures` from the object ids; the Quad Turrets, Resonance Amplifiers (Terraforming Station), Railguns (Guardian Cannon) and similar structure members are classed the same way. Confirm "structures" is the word the owner wants for defences and production buildings.'),
        ('Host-unit techs with no data set', 'Techs that name their single host unit in the text (EMP Grenades, Stratofighter Booster, Pitbull Mortar, Sensor Pod, Signature Generator, Commandeer Technology, Scanner Packs, Power Packs, Venom stealth) have no affected-unit set in either audit. They already name exactly the unit they act on, so they are left unchanged; confirm.'),
        ('KW techs with empty sets', 'In KW the audit finds no affected unit for Battle Drones, EMP Grenades, Blink Packs, EMP Retrofitting, Stealth Generators, Ionizing Atmosphere, Overlord\'s Blessing, Advanced Wormhole Production and the Uplink techs. Their text is left unchanged; if KW should match TW (Battle Drones affects six objects in TW) that is an engine-side question, not a text one.'),
        ('Multifunction Upgrade Center', 'The four Multifunction Upgrade Center techs have no description label in either edition, so there is nothing to rewrite.'),
        ('Hand decisions on classes and names', 'Colossus Walker, Paladin Tank, Guardian APC, Pitbull and Surveyor are classed `vehicle`; Kodiak Battlecruiser and Leviathan Airship `aircraft`; Confessor Cabal `infantry`; Guardian Cannon `structure`. Names with no string-table entry were set by hand: Falcon Commando (EA) for `GDICommando_EA`, Raider Buggy for `NODScorpionBuggy`, Scorpion Tank MK.IV for `NODRaiderTank`, Disintegrators for `AlienRazorDroneSquad`, Conqueror Battleship, Purifier Warmech, Shredder Turret Hub, Medical Bay, Air Tower, Ion Cannon Control.'),
        ('Four techs left unchanged because the tooltip and the data disagree', 'Ion EMP Storm (tooltip names Stormriders, Lightning Spikes, Storm Columns; data: Phantasm, Stormrider), Retribution Storm (tooltip names 4 incl. Explorers; data 3), Corrosive Ichor Mix (tooltip names the Ichor Spore Pod; data: Ichor Contaminator, Ichor Corrupter) and Planetary Devastation (odd per-unit effects; text names 3, data 6). Neither label of these four is changed until the owner says which side is right.'),
        ('Tooltips naming units the data cannot confirm', 'Blink Packs, Channeling Network, EMP Grenades, Stratofighter Booster, EMP Retrofitting, Stealth Generators and Commandeer Technology name their host units in the tooltip but have no affected set in either audit; their text is unchanged and lacks the general type. Say if the type should be added by hand (for example "(Scrin infantry)").'),
        ('Structures named in the Blue Ichor tooltip', 'The Blue Ichor Agglutination tooltip names Shard Cannons and Shard Missile Batteries (structures); the data set holds only units, so the rewritten text says "Scrin infantry, vehicles and aircraft". Add structures if those two really get the upgrade.'),
        ('KW Disruption Tower', 'The KW Disruption Modules tooltip names the Disruption Tower, a KW-only unit (TW docs record the difference). The audit set lacks it, so the sweep adds it by hand (class structure) in KW only; confirm.'),
        ('TW and KW counts differ', 'The editions\' rosters differ slightly (for example Propaganda Speakers, Dozer Blade, HE Ammo), so the same tech can sit on different rules in each edition. The per-edition tables below carry each edition\'s own numbers.'),
    ]
    for t, x in owner: L.append(f'* **{t}:** {x}')
    L.append('')
    for ed, (rows, labels) in res.items():
        ch = [r for r in rows if r.get('changed')]
        cnt = collections.Counter(r['rule'] for r in rows)
        L += [f'## {ed} edition', '', f'{len(rows)} labels checked, {len(ch)} change, {len(labels)} labels to author. Rule counts: ' + ', '.join(f'{k} {v}' for k, v in sorted(cnt.items())) + '.', '',
              '### Unit side', '',
              'No unit `Upgrades:` line changes under rules 1-7: those lines already name only the techs the unit gets (`Name (Building)`), so rule 6 holds. '
              + ('The audit shows 15 TW rows whose list differs from the real-effect set (HE Ammo on production buildings, Battle Drones on the Orca Battle Fortress, and techs listed on units where the effect lands on a spawned member); these are data questions for the tech-coverage work, not localisation, and no label key changes here.' if ed == 'TW' else 'KW follows the TW unit lines; the same holds.'), '',
              '### Every tech', '',
              '| Tech | Label key (kind) | N | Classes | Rule | Current text | New text | Note |', '|---|---|---|---|---|---|---|---|']
        for r in rows:
            cl = ', '.join(f'{k} {v}' for k, v in r['classes'].items()) or '-'
            new = '(unchanged)' if not r.get('changed') else md_cell(r['new'])
            L.append(f"| {r['name']} (`{r['tech']}`) | `{r['key']}` ({r['kind']}) | {r['n']} | {cl} | {r['rule']} | {md_cell(r['old'])} | {new} | {md_cell(r['note'])} |")
        L.append('')
    (OUT / 'LOCALISATION_SWEEP.md').write_text('\n'.join(L), encoding='utf-8')
    for ed, (rows, labels) in res.items():
        print(ed, len(rows), 'rows', len(labels), 'labels', collections.Counter(r['rule'] for r in rows))
        for r in rows:
            if r.get('changed'): print('  ', r['tech'][8:], r['rule'], '|', r['new'].replace('\n', ' / ')[:150])
        for r in rows:
            if 'CONFLICT' in r['note']: print('CONFLICT', r['tech'], r['note'])

if __name__ == '__main__':
    main()
