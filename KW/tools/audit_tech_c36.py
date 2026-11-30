"""C-36 tech audit: icon, text, real effect and displayed units of every researchable tech.

    python tools/audit_tech_c36.py [--csf <cnc3.csf>] [--out reports/tech-audit-c36.json]

Reads exactly what the core compile reads (every `Include type="all"` of `_Build/source/Static.xml`, plus the
kw-generated files compile_core.py adds) and the merged CSF of the candidate build. For each player tech
(`UpgradeTemplate Type="PLAYER"` with a cost or a research time) it records:

* icon     - `IconImage` (what the selection panel's tech row draws) and the atlas it lives in;
* text     - DisplayName and Description as the game shows them;
* effect   - the playable objects whose behaviours are really triggered by it (`TriggeredBy`, `UpgradeRequired`,
             `RequiredUpgrade`, weapon/armor set conditions naming it);
* display  - the objects whose `DisplayUpgrade` list shows it;
* claimed  - the unit names its description lists after "Upgrades all".

Nothing is changed. Verdicts are computed, never edited by hand; docs/TECH_AUDIT.md is written from the JSON.
"""
from pathlib import Path
import re, sys, json, collections, xml.etree.ElementTree as E
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; S = B / 'source'
sys.path.insert(0, str(F / 'tools'))
from build_kw_localization import parse_csf

N = '{uri:ea.com:eala:asset}'
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
csf_path = Path(arg('--csf', B / 'candidate/cnc3.csf'))
out_path = F / arg('--out', 'reports/tech-audit-c36.json')

includes = re.findall(r'<Include type="all" source="([^"]+)"', (S / 'Static.xml').read_text(encoding='utf-8'))
files = [S / p for p in includes] + [S / 'kw-generated' / f for f in ('CrawlerAI.xml', 'OpeningPlans.xml')]
objects, upgrades, images, weapons, powers = {}, {}, {}, {}, {}
for p in files:
    if not p.exists(): continue
    try: root = E.parse(p).getroot()
    except E.ParseError: continue
    for e in root:
        tag = e.tag.replace(N, ''); i = e.get('id')
        if tag == 'GameObject': objects[i] = (e, p)
        elif tag == 'UpgradeTemplate': upgrades[i] = (e, p)
        elif tag == 'PackedTextureImage': images[i] = e.get('Texture')
        elif tag == 'WeaponTemplate': weapons[i] = e
        elif tag == 'SpecialPowerTemplate': powers[i] = e
for p in (B / 'recovered-native/PackedTextureImage').glob('*.xml'):
    e = E.parse(p).getroot()[0]; images.setdefault(e.get('id'), e.get('Texture'))

_, labels = parse_csf(csf_path.read_bytes())
text = {k.lower(): v[0][1] for k, v in labels if v}
t = lambda k: text.get((k or '').lower())

def playable(oid, e):
    if any(x in oid for x in ('PVEGameMode', 'Husk', 'FR_AI_', 'Debris', '_Col', 'Transforming', 'Projectile', 'Dummy', 'Delivery')): return False
    if any(oid.startswith(x) for x in ('SteelTalons', 'ZOCOM', 'BlackHand', 'MarkedOfKane', 'Reaper17', 'Traveler59')): return False
    return e.get('EditorSorting') in ('UNIT', 'STRUCTURE', 'INFANTRY', 'VEHICLE', 'AIRCRAFT') or 'SELECTABLE' in (e.get('KindOf') or '')

def name_of(oid):
    e = objects[oid][0]; d = e.find(N + 'DisplayName')
    return t(d.text if d is not None else 'Name:' + oid) or t('Name:' + oid) or oid

def refs(e):
    out = set()
    for x in e.iter():
        tag = x.tag.replace(N, '')
        if tag in ('DisplayUpgrade', 'NeededUpgrade', 'ForbiddenUpgrade', 'ConflictsWith', 'UpgradeForbidden'): continue
        for v in [x.text or ''] + list(x.attrib.values()):
            for w in re.split(r'[\s;,]+', v.strip()):
                if w: out.add(w)
    return out
# Weapon templates: upgrades they react to, following nested weapons and projectile objects (fixed point).
wup = {w: {u for u in refs(e) if u in upgrades} for w, e in weapons.items()}
wnext = {w: {x for x in refs(e) if x in weapons or x in objects} for w, e in weapons.items()}
for _ in range(6):
    for w in weapons:
        for x in wnext[w]:
            if x in weapons: wup[w] |= wup[x]
            elif x in objects: wup[w] |= {u for u in refs(objects[x][0]) if u in upgrades}

# Real effect: any reference to the upgrade inside Behaviors/Draws other than the display list and plain gates.
effect = collections.defaultdict(set); display = collections.defaultdict(list)
for oid, (e, p) in objects.items():
    if not playable(oid, e): continue
    for d in e.findall(N + 'DisplayUpgrade'): display[d.text].append(oid)
    for sect in ('Behaviors', 'Draws', 'ArmorSet', 'WeaponSetUpdate', 'Body', 'AI', 'LocomotorSet'):
        for x in e.iter():
            pass
    for x in e.iter():
        tag = x.tag.replace(N, '')
        if tag in ('DisplayUpgrade', 'NeededUpgrade', 'ForbiddenUpgrade', 'ConflictsWith', 'UpgradeForbidden'): continue
        vals = [x.text or ''] + list(x.attrib.values())
        for v in vals:
            for u in re.findall(r'Upgrade_[A-Za-z0-9_]+', v):
                if u in upgrades: effect[u].add(oid)
            for w in re.split(r'[\s;,]+', v.strip()):
                for u in wup.get(w, ()): effect[u].add(oid)

# C-37: indirect effects the first audit missed (each one a real gate in the data, not a module on the object):
#   ability    the object owns a special power whose SpecialPowerTemplate needs the tech (Blink Packs: Explorer, Mastermind)
#   loadout    the object reacts to an object upgrade whose UpgradeTemplate needs the tech (Sonic Weaponry loadouts)
#   squad      the object is a member of a squad that reacts to the tech (Black Templars add a member to the squad)
#   deploys    the object turns into an object that reacts to the tech (Rhino -> Rhino (Deployed))
def needs(e):
    return {n.text for n in e.iter(N + 'NeededUpgrade') if n.text}
power_needs = {i: needs(e) for i, e in powers.items()}
upgrade_needs = {i: needs(e) for i, (e, _) in upgrades.items()}
indirect = collections.defaultdict(dict)
for oid, (e, p) in objects.items():
    if not playable(oid, e): continue
    r = refs(e)
    for w in r:
        for u in power_needs.get(w, ()): indirect[u].setdefault(oid, 'ability: ' + w)
        if w != oid:
            for u in upgrade_needs.get(w, ()): indirect[u].setdefault(oid, 'loadout: ' + w)
    for x in e.iter(N + 'ReplacementTemplate'):
        for u, objs in effect.items():
            if x.text in objs: indirect[u].setdefault(oid, 'deploys into ' + x.text)
    for hc in e.iter():
        if hc.tag.replace(N, '') == 'HordeContain':
            members = {m for m in refs(hc) if m in objects}
            for u, objs in effect.items():
                if oid in objs:
                    for m in members: indirect[u].setdefault(m, 'squad member of ' + oid)

def claimed(desc):
    if not desc: return []
    m = re.search(r'Upgrades? (?:all |the )?(.*?)(?: with | to |\n|$)', desc)
    if not m: return []
    return [s.strip() for s in re.split(r',\s*(?:and\s+)?|\s+and\s+', m.group(1)) if s.strip()]

rows = []
for uid, (u, p) in sorted(upgrades.items()):
    if u.get('Type') != 'PLAYER': continue
    cost = int(float(u.get('BuildCost') or 0)); time = u.get('BuildTime') or '0s'
    if cost == 0 and time in ('0s', '0', '0.0s'): continue
    icon = u.get('IconImage') or ''
    real = sorted(effect.get(uid, ()))
    shown = sorted(set(display.get(uid, ())))
    dup = sorted(o for o in set(display.get(uid, ())) if display[uid].count(o) > 1)
    desc = t(u.get('Description'))
    claim = claimed(desc)
    real_names = sorted({name_of(o) for o in real})
    rows.append({
        'tech': uid, 'file': str(p.relative_to(F)), 'name': t(u.get('DisplayName')), 'name_label': u.get('DisplayName'),
        'description_label': u.get('Description'), 'description': desc, 'icon': icon, 'icon_atlas': images.get(icon),
        'cost': cost, 'time': time, 'real_effect_objects': real, 'real_effect_names': real_names,
        'displayed_on': shown, 'displayed_twice_on': dup,
        'indirect_effect': {o: indirect[uid][o] for o in sorted(indirect.get(uid, {})) if o not in real},
        'shown_without_effect': sorted(set(shown) - set(real) - set(indirect.get(uid, {}))),
        'effect_not_shown': sorted(o for o in set(real) - set(shown) if objects[o][0].get('EditorSorting') != 'STRUCTURE'),
        'claimed_names': claim,
        'claimed_not_affected': sorted(c for c in claim if c not in real_names and not any(c.rstrip('s') in n for n in real_names)),
        'affected_not_claimed': sorted(n for n in real_names if claim and not any(c.rstrip('s') in n or n in c for c in claim)),
    })
icon_users = collections.defaultdict(list)
for r in rows: icon_users[r['icon']].append(r['tech'])
for r in rows: r['icon_shared_with'] = sorted(x for x in icon_users[r['icon']] if x != r['tech'])
dupes = [{'object': o, 'upgrade': u} for u, os_ in display.items() for o in sorted(set(os_)) if os_.count(o) > 1]
report = {'csf': str(csf_path), 'objects_read': len(objects), 'upgrades_read': len(upgrades), 'player_techs': len(rows),
          'display_duplicates': dupes, 'techs': rows}
out_path.parent.mkdir(parents=True, exist_ok=True); out_path.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding='utf-8')
print('techs', len(rows), 'display duplicates', len(dupes), '->', out_path)
