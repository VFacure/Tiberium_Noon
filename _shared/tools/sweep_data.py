"""Per-tech affected-unit data for both editions (read-only; feeds LOCALISATION_SWEEP).
TW: reports/b08/tech-audit.json rows[].real (units with a REAL effect) + tech-coverage-TW-0.1.5.json kindof.
KW: reports/tech-audit-c37.json techs[].real_effect_objects/names + tech-coverage-c37-KW.json kindof."""
import json, re, collections
from pathlib import Path
R = Path(__file__).resolve().parents[2]
VAR = re.compile(r'_(Veteran|Elite|Heroic|Deployed|Deployed_Veteran|Deployed_Elite|Deployed_Heroic)$')
def base(o):
    while VAR.search(o): o = VAR.sub('', o)
    return o
def klass(kind):
    k = set(kind)
    if 'INFANTRY' in k: return 'infantry'
    if 'AIRCRAFT' in k: return 'aircraft'
    if k & {'VEHICLE','HUGE_VEHICLE','MCV','HARVESTER'}: return 'vehicle'
    return 'other'
def load_tw():
    a = json.load(open(R/'TW/reports/b08/tech-audit.json', encoding='utf8'))
    cov = json.load(open(R/'TW/reports/b08/tech-coverage-TW-0.1.5.json', encoding='utf8'))['units']
    inv = collections.defaultdict(dict)
    for r in a['rows']:
        for t in r['real']:
            inv[t][r['unit']] = r['name'] or r['unit']
    out = {}
    for t, v in a['tech'].items():
        units = inv.get(t, {})
        rows = []
        for o, n in sorted(units.items()):
            c = klass(cov[o]['kindof']) if o in cov else 'structure'
            rows.append((o, n, c))
        out[t] = dict(name=v['name'], key=v['desc_key'], text=v['desc'], units=rows)
    return out
def load_kw():
    a = json.load(open(R/'KW/reports/tech-audit-c37.json', encoding='utf8'))
    cov = json.load(open(R/'KW/reports/tech-coverage-c37-KW.json', encoding='utf8'))['units']
    out = {}
    for x in a['techs']:
        bases = sorted({base(o) for o in x['real_effect_objects']})
        rows = [(o, None, klass(cov[o]['kindof']) if o in cov else 'structure') for o in bases]
        out[x['tech']] = dict(name=x['name'], key=x['description_label'], text=x['description'], units=rows, names=x['real_effect_names'])
    return out
if __name__ == '__main__':
    for ed, d in (('TW', load_tw()), ('KW', load_kw())):
        print(ed)
        for t, v in d.items():
            c = collections.Counter(r[2] for r in v['units'])
            print(f"{t[8:]:38}n={len(v['units']):3} names={len(v.get('names',[])) or '-'} {dict(c)}")

# ---- player-facing roster view (coverage `counted`), used by the sweep ----
def _csf_names():
    import sys
    sys.path.insert(0, str(R/'KW/tools'))
    import build_kw_localization as b
    h, labels = b.parse_csf((R/'KW/_Build/candidate/cnc3.csf').read_bytes())
    return {k.lower(): v[0][1] for k, v in labels}, labels
def _str_map():
    raw = (R/'TW/_Build/compile-112-068/release-root/data/mod.str').read_bytes().decode('cp1252')
    return {k.lower(): v for k, v in re.findall(r'(?ims)^\s*([A-Za-z0-9_:.-]+)\s*\n\s*"(.*?)"\s*\n\s*END\b', raw)}
def _name(names, o):
    """Display name: Name:<id>, then without Squad/_EP1 suffixes, then FSC_ prefix variants; else the id (flagged by the caller)."""
    cands = [o, re.sub(r'Squad$', '', o), re.sub(r'_EP1$', '', o), re.sub(r'Squad$', '', re.sub(r'_EP1$', '', o))]
    for c in list(cands):
        cands += ['FSC_' + c, c.replace('FSC_', '', 1)]
    for c in cands:
        v = names.get(('name:' + c).lower())
        if v: return v.replace('\n', ' ').strip()
    return o
def roster(edition):
    """tech -> list of (object, display name, class) from tech-coverage units[].counted"""
    if edition == 'TW':
        cov = json.load(open(R/'TW/reports/b08/tech-coverage-TW-0.1.5.json', encoding='utf8'))['units']
        names = {**_csf_names()[0], **_str_map()}
    else:
        cov = json.load(open(R/'KW/reports/tech-coverage-c37-KW.json', encoding='utf8'))['units']
        names = _csf_names()[0]
    inv = collections.defaultdict(list)
    for o, u in cov.items():
        nm = _name(names, o)
        for t in u['counted']:
            inv[t if t.startswith('Upgrade_') else 'Upgrade_' + t].append((o, nm, klass(u['kindof']), u['faction']))
    return inv

# ---- true affected set: audit REAL effect objects, junk removed, collapsed by display name ----
JUNK = re.compile(r'^(Mutant|Tiberium|Generic|FR_|Forgotten|Steeltalons|Zocom)|PVEGameMode$|Husk|Slaved|DummySpawner|Parked|_Deployed|Campaign|Debris|Dummy', re.I)
STRUCT = re.compile(r'(Crane|DropZone|HandOfNOD|Hangar|OperationsCenter|PowerPlant|PowerStore|Refinery|SecretShrine|SpySatellite|TechAssemblyPlant|Temple|Liquidation|WarmechFacility|AdvancedLab|AirTower|Armory|Barracks|CommandPost|IonCannonControl|MedicalBay|ReclamatorHub|SpaceCommandUplink|TiberiumProcessing|ASATDefense|WarFactory|WatchTower|Bunker|TurretHub|LaserCannon|Obelisk|Battery|TerraformingStation|FlameColumn|GolumCannon|Gateway|Portal|Tower|Beacon$|Chasm|Silo|Wall|Fence|Hive|Spire|Generator|Reactor|Plant|Lab|Facility|Center|Foundry|Nexus|Node|Pylon|Turret|Cannon$)', re.I)
UNITNAME = {  # ids whose Name: label does not resolve through the string tables
 'AlienConquerorBattleship': 'Conqueror Battleship', 'AlienRazorDroneSquad': 'Disintegrators',
 'GDICommando_EA': 'Falcon Commando (EA)', 'GDIDisruptor': 'Disruptor', 'GDIMammoth': 'Mammoth Tank',
 'GDIPredator': 'Predator Tank', 'NODAvatar': 'Purifier Warmech', 'NODRaiderTank': 'Scorpion Tank MK.IV',
 'GDIRifleSoldierSquad': 'Rifleman Squad', 'GDISniperSquad': 'Sniper Team',
 'GDIGrenadeSoldierSquad': 'Grenadier Squad', 'GDIMissileSoldierSquad': 'Missile Squad',
 'NODMilitantSquad': 'Militant Rifle Squad', 'NODScorpionBuggy': 'Raider Buggy',
 'NODShredderTurretHub': 'Shredder Turret Hub', 'GDIMedicalBay': 'Medical Bay', 'GDIAirTower': 'Air Tower',
 'GDIIonCannonControl': 'Ion Cannon Control',
}
CLASSOF = {  # objects outside the coverage roster, classed by hand (flagged in the doc)
 'GDIColossus': 'vehicle', 'GDIPaladinTank': 'vehicle', 'GDIAPC': 'vehicle', 'GDIPitbull': 'vehicle', 'GDISurveyor': 'vehicle',
 'GDIKodiak': 'aircraft', 'NODLeviathan': 'aircraft', 'NODConfessorSquad': 'infantry', 'GDIGolumCannon': 'structure',
}
def FAC(o, cov):
    if o in cov: return {'GDI': 'GDI', 'NOD': 'Nod', 'Scrin': 'Scrin'}.get(cov[o]['faction'], cov[o]['faction'])
    x = re.sub(r'^FSC_', '', o)
    return 'GDI' if x.startswith('GDI') else 'Nod' if x.startswith(('NOD', 'BlackHand')) else 'Scrin' if x.startswith('Alien') else '?'
def affected(edition):
    """tech -> dict(n, classes{cls: [names]}, names[], unresolved[]) from the audit's real-effect objects."""
    if edition == 'TW':
        src = load_tw(); cov = json.load(open(R/'TW/reports/b08/tech-coverage-TW-0.1.5.json', encoding='utf8'))['units']
        names = {**_csf_names()[0], **_str_map()}
    else:
        src = load_kw(); cov = json.load(open(R/'KW/reports/tech-coverage-c37-KW.json', encoding='utf8'))['units']
        names = _csf_names()[0]
    out = {}
    allow = None
    if edition == 'KW':   # KW's raw audit set is flooded with helper/husk/CDM objects: keep roster ids + the ids TW's audit also finds
        twsrc = load_tw(); rost = roster('KW'); allow = {}
        for t in src:
            ids = {base(o) for o, _n, _c in twsrc.get(t, {'units': []})['units'] if not JUNK.search(o)}
            ids |= {x[0] for x in rost.get(t, [])}
            allow[t] = ids
    for t, v in src.items():
        seen = {}; unresolved = []; facs = {}
        for o, _n, _c in v['units']:
            if JUNK.search(o): continue
            o = base(o)
            if allow is not None and o not in allow[t]: continue
            nm = UNITNAME.get(o) or _name(names, o)
            if nm == o and o not in UNITNAME: unresolved.append(o)
            if o in cov: c = klass(cov[o]['kindof'])
            elif o in CLASSOF: c = CLASSOF[o]
            elif STRUCT.search(o): c = 'structure'
            else: c = 'unclassified'
            seen.setdefault(nm, c)
            facs.setdefault(nm, FAC(o, cov))
        cls = collections.defaultdict(list)
        for nm, c in sorted(seen.items()): cls[c].append(nm)
        src_used = 'audit'
        if not seen:   # Scrin/host techs: the audit finds no real object, fall back to the roster the unit lines list
            for o, nm, c, f in roster(edition).get('' + t, []):
                if o in UNITNAME or not JUNK.search(o):
                    seen.setdefault(UNITNAME.get(o) or nm, c); facs.setdefault(UNITNAME.get(o) or nm, {'GDI': 'GDI', 'NOD': 'Nod', 'Scrin': 'Scrin'}.get(f, f)); src_used = 'roster'
            cls = collections.defaultdict(list)
            for nm, c in sorted(seen.items()): cls[c].append(nm)
        out[t] = dict(n=len(seen), classes=dict(cls), names=sorted(seen), unresolved=unresolved, source=src_used, factions=sorted(set(facs.values())))
    return out
