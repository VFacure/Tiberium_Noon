"""C-36: port the TW 0.1.4 (B-07) tech-text fixes to KW, each one checked against KW's own data first.

    python tools/author_tech_text_c36.py            writes tech-strings-c36.json (applied by build_kw_localization.py)

TW's list (TW/_Build/tools/build_b07_067.py) is the reference: the same edits, so both editions show the same text.
An edit is written only when the KW data proves it:
  'up'   a unit's "Upgrades:" list gains "<Tech> (<Building>)": every object whose Description is that label must
         really get the tech (reports/tech-audit-c36.json real effects), and the line must be missing;
  'res'  a structure's "Researches:" list gains a tech: the structure's command set must hold a command that
         researches it (LogicCommand Upgrade=...);
  'loc'  "(Tank Armory)" -> "(Tech Center)" for three techs: the Tech Center (GDIArmory) command set must research
         each and the Tank Armory (GDIMedicalBay) command set must not.
An edit the KW data does not support is reported as skipped (with the reason), never written.
Reads the candidate CSF as built WITHOUT these edits (`_Build/candidate/cnc3.csf` after build_kw_localization.py of the
previous build); the output records each label's full before and after text, and the build asserts the before.
"""
from pathlib import Path
import sys, json, re, xml.etree.ElementTree as E
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; S = B / 'source'; sys.path.insert(0, str(F / 'tools'))
from build_kw_localization import parse_csf
N = '{uri:ea.com:eala:asset}'

audit = json.loads((F / 'reports/tech-audit-c36.json').read_text(encoding='utf-8'))
by_name = {r['name']: r for r in audit['techs']}
_, labels = parse_csf((B / 'candidate/cnc3.csf').read_bytes()); csf = {k.lower(): (k, v) for k, v in labels}
if (F / 'tech-strings-c36.json').exists():  # re-run safety: work from the text before the C-36 edits
    for k, r in json.loads((F / 'tech-strings-c36.json').read_text(encoding='utf-8'))['set'].items():
        csf[k.lower()] = (k, [(b' RTS', r['before'], b'')])

# objects compiled into KW (kw-converted renders), their Description label and CommandSet
objs = {}
for p in (S / 'kw-converted').glob('render_GameObject_*.xml'):
    for e in E.parse(p).getroot():
        if e.tag == N + 'GameObject': objs[e.get('id')] = e
desc_of = {}
for i, e in objs.items():
    d = e.get('Description')
    if d: desc_of.setdefault(d.lower(), []).append(i)
# research links from the compiled stream (the base LogicCommands are not in the source XML)
import struct
from stream_io import load
from manifest import read_manifest
_, stream = load(B / 'candidate/data/static_mod.manifest'); A = {a['name']: a for a in stream}
rn = {(int(a['type_id'], 16), int(a['instance_id'], 16)): a['name'] for a in stream}
for mp in sorted((B / 'reference/KW').glob('*.manifest')):
    for a in read_manifest(mp)[1]: rn.setdefault((int(a['type_id'], 16), int(a['instance_id'], 16)), a['name'])
def set_cmds(cs):
    a = A.get('LogicCommandSet:' + cs)
    if not a: return []
    n, off = struct.unpack_from('<II', a['bin'], 4)
    return [rn.get(tuple(a['references'][struct.unpack_from('<I', a['bin'], off + 4 * i)[0]])) for i in range(n)]
def researches(obj_id):
    out = set()
    for c in set_cmds(objs[obj_id].get('CommandSet')):
        a = A.get(c or '')
        if a: out |= {rn.get(tuple(r), '').split(':', 1)[-1] for r in a['references'] if rn.get(tuple(r), '').startswith('UpgradeTemplate:')}
    return out
PLAYABLE = lambda i: 'PVE' not in i and not i.startswith('FR_AI_') and not i.endswith('_Husk')

TEXT = []
for k in ('Desc:FSC_Unit_GDIMammothTank_EP1', 'Desc:FSC_Unit_GDISheppardTank', 'Desc:GDIColossus', 'Desc:GDIGolumCannon', 'Desc:GDIMammothTank',
          'Desc:GDIPaladinTank', 'Desc:GDIPredatorTank', 'Desc:GDITitan'):
    TEXT.append((k, 'up', ('Rail Guns', 'Tech Center', 'Rail Accelerators (')))
for k in ('Desc:NODBlackHand', 'Desc:NODCommando', 'Desc:NODConfessorSquad', 'Desc:NODFanatic', 'Desc:NODMilitantRocket', 'Desc:NODMilitantRifle',
          'Desc:NODSaboteur', 'Desc:NODShadow', 'Desc:NODTiberiumTrooper'):
    TEXT.append((k, 'up', ('Tiberium Infusion', 'Secret Shrine', None)))
for k in ('Desc:NODConfessorSquad', 'Desc:NODMilitantRifle', 'Desc:NODMilitantRocket'):
    TEXT.append((k, 'up', ('Black Templars', 'Secret Shrine', None)))
for k in ('Desc:NODScorpionTank', 'Desc:NODReckoner'):
    TEXT.append((k, 'up', ('Dozer Blade', 'Operations Center', None)))
TEXT.append(('Desc:GDIMRT', 'up', ('HE Ammo', 'Tank Armory', None)))
TEXT.append(('Desc:GDIOrcaRig', 'up', ('Thermobaric Missiles', 'Tech Center', None)))
TEXT.append(('Desc:GDITechCenter', 'res', 'Rail Guns'))
TEXT.append(('Desc:GDIAirfield', 'res', 'Stratofighter Booster'))
TEXT.append(('Desc:NODOperationsCenter', 'res', 'Dozer Blade'))
TEXT.append(('Desc:NODOperationsCenter', 'res', 'EMP Retrofitting'))
TEXT.append(('Desc:NODSecretShrine', 'res', 'Tiberium Infusion'))
TANK_TO_TECH = ['Thermobaric Missiles', 'Ceramic Plating', 'Sonic Repulsion Field']

def bullet(body):
    m = re.search('\n(\xa0+)(.) ', body); assert m, body[:80]; return '\n' + m.group(1) + m.group(2) + ' '

def edit(body, kind, pl, k):
    BUL = bullet(body)
    if kind == 'up':
        name, bld, before = pl; line = f'{name} ({bld})'
        assert '\nUpgrades:' in body, k
        if (BUL + line) in body: return None, 'already listed'
        head, ups = body.split('\nUpgrades:', 1)
        if ups.strip(BUL) == 'None': ups = BUL + line
        elif before and (BUL + before) in ups:
            assert ups.count(BUL + before) == 1, k; ups = ups.replace(BUL + before, BUL + line + BUL + before)
        else:
            assert '\n' not in ups.replace(BUL, ''), (k, 'Upgrades is not the last section'); ups = ups + BUL + line
        return head + '\nUpgrades:' + ups, None
    assert '\nResearches:' in body, k
    head, rest = body.split('\nResearches:', 1)
    lst, sep, after = rest.partition('\nUnlocks:')
    names = [x for x in lst.split(BUL) if x]
    if pl in names: return None, 'already listed'
    names = sorted([n for n in names if n != 'None'] + [pl], key=str.lower)
    return head + '\nResearches:' + ''.join(BUL + n for n in names) + sep + after, None

out, log, skipped = {}, [], []
def cur(k): return out[k]['after'] if k in out else csf[k.lower()][1][0][1]
for k, kind, pl in TEXT:
    key = csf[k.lower()][0]; tech = by_name[pl[0] if kind == 'up' else pl]
    if kind == 'up':
        users = [o for o in desc_of.get(k.lower(), []) if PLAYABLE(o)]
        lacking = [o for o in users if o not in tech['real_effect_objects']]
        if not users or lacking:
            skipped.append({'key': key, 'kind': kind, 'tech': tech['tech'], 'reason': f'KW data: {lacking or "no compiled object uses this label"} do not get it'}); continue
        proof = {'objects': users}
    else:
        users = desc_of.get(k.lower(), []); ok = [o for o in users if tech['tech'] in researches(o)]
        if not ok:
            skipped.append({'key': key, 'kind': kind, 'tech': tech['tech'], 'reason': f'KW command sets of {users} do not research it'}); continue
        proof = {'researched_by': ok}
    body = cur(key); nb, why = edit(body, kind, pl, key)
    if nb is None: skipped.append({'key': key, 'kind': kind, 'tech': tech['tech'], 'reason': why}); continue
    out.setdefault(key, {'before': body}); out[key]['after'] = nb
    log.append({'key': key, 'kind': kind, 'tech': tech['tech'], 'added': pl if kind == 'res' else f'{pl[0]} ({pl[1]})', **proof})

tech_center = researches('GDIArmory'); tank_armory = researches('GDIMedicalBay') if 'GDIMedicalBay' in objs else set()
swaps = {}
for name in TANK_TO_TECH:
    t = by_name[name]['tech']
    if t not in tech_center or t in tank_armory:
        skipped.append({'kind': 'loc', 'tech': t, 'reason': 'KW: not researched at the Tech Center only'}); continue
    old, new = f'{name} (Tank Armory)', f'{name} (Tech Center)'; n = 0
    for lk, (key, vals) in sorted(csf.items()):
        body = cur(key)
        if len(vals) == 1 and old in body:
            out.setdefault(key, {'before': body}); out[key]['after'] = body.replace(old, new); n += body.count(old)
    swaps[old] = n

for k, r in out.items(): assert r['before'] != r['after'], k
doc = {'purpose': 'C-36: KW port of the TW 0.1.4 (B-07) tech-text fixes; every edit checked against the KW data by '
                  'tools/author_tech_text_c36.py. build_kw_localization.py asserts each label\'s before text and sets the after text.',
       'edits': log, 'tank_armory_to_tech_center': swaps, 'skipped': skipped, 'set': out}
(F / 'tech-strings-c36.json').write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding='utf-8')
print('labels', len(out), 'line edits', len(log), 'location swaps', swaps, 'skipped', len(skipped))
for s in skipped: print('  skipped', s)
