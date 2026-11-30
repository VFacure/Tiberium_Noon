"""B-07 tech audit over the decompiled shipped TW 0.1.3 data (mod stream over stock patch9)."""
import json, re, sys, glob, os
import xml.etree.ElementTree as ET
S = os.environ.get('AUDIT_WORK') or os.path.dirname(os.path.abspath(__file__)) + '/..'
NS = '{uri:ea.com:eala:asset}'
M = json.load(open(S + '/audit/merged.json'))
up, cmds, sets, objs = M['up'], M['cmds'], M['sets'], M['objs']
stock_str = json.load(open(S + '/audit/stock_strings.json'))
modstr = open(sys.argv[1], 'rb').read().decode('latin1')
MOD = {m.group(1).lower(): m.group(2) for m in re.finditer(r'(?m)^([A-Za-z0-9_]+:[A-Za-z0-9_]+)\r?\n"((?:[^"]|"")*)"', modstr)}


def tx(k):
    if not k:
        return None
    k = k.lower()
    return MOD.get(k, stock_str.get(k))


bs = ET.parse(glob.glob(S + '/d066/xml/UnitAbilityButtonTemplateStore/*.xml')[0]).getroot()
BTN = {}
for b in bs.iter():
    if b.get('Id'):
        st = b.find(NS + 'State')
        if st is not None:
            BTN[b.get('Id')] = {'kind': b.tag.replace(NS, ''), 'image': st.get('Image'), 'title': st.get('Title'), 'desc': st.get('Description')}
obj_by_cs = {}
for n, o in objs.items():
    if o.get('cs'):
        obj_by_cs.setdefault(o['cs'], []).append(n)
buy = {}
for cid, c in cmds.items():
    if c['Type'] in ('PLAYER_UPGRADE', 'OBJECT_UPGRADE'):
        for u in c.get('Upgrade', []) or []:
            buy.setdefault(u, []).append(cid)
res_at = {}
for sid, l in sets.items():
    for cid in l:
        c = cmds.get(cid)
        if c and c['Type'] == 'PLAYER_UPGRADE':
            for u in c.get('Upgrade') or []:
                for o in obj_by_cs.get(sid, []):
                    if objs[o]['side'] in ('GDI', 'NOD', 'Alien'):
                        res_at.setdefault(u, set()).add(o)
built = {}
for sid, l in sets.items():
    prods = [o for o in obj_by_cs.get(sid, []) if objs[o]['side'] in ('GDI', 'NOD', 'Alien')]
    for cid in l:
        c = cmds.get(cid)
        if c and c['Type'] in ('UNIT_BUILD', 'CONSTRUCTION_YARD_CONSTRUCT'):
            for ob in c.get('Object') or []:
                built.setdefault(ob, set()).update(prods)
TECH = {u for u in buy if up.get(u, {}).get('Type') == 'PLAYER'}
COSMETIC = {'SubObjectsUpgrade', 'AudioLoopUpgrade'}


def objpath(oid):
    p = S + '/d066/xml/GameObject/%s.xml' % oid
    return p if os.path.exists(p) else S + '/dstock/xml/GameObject/%s.xml' % oid


def classify(oid, u):
    p = objpath(oid)
    e = ET.parse(p).getroot()[0]
    txt = open(p, encoding='utf-8').read()
    eff, cos = [], []
    for b in e.iter():
        t = b.tag.replace(NS, '')
        tr = [c.text for c in b if c.tag.replace(NS, '') in ('TriggeredBy', 'RequiresUpgrade', 'RequiredUpgrade') and c.text == u]
        if not tr:
            continue
        if t in COSMETIC:
            cos.append(t)
            continue
        if t == 'StatusBitsUpgrade':
            toks = (b.get('StatusToSet') or '').split() + (b.get('StatusToClear') or '').split()
            used = [k for k in toks if re.search(r'ObjectStatus="[^"]*\b%s\b' % k, txt) or re.search(r'Status[A-Za-z]*="[^"]*\b%s\b' % k, txt.replace(b.get('StatusToSet') or '@@', ''))]
            eff.append('StatusBits[%s]%s' % (' '.join(toks), '' if used else ':weapon-template-gate'))
            continue
        if t == 'ModelConditionUpgrade':
            fl = (b.get('AddConditionFlags') or '').split()
            used = [f for f in fl if re.search(r'(?:Conditions|ModelConditions[A-Za-z]*)="[^"]*\b%s\b' % f, txt.split('<Draws>')[0] + (txt.split('</Draws>')[1] if '</Draws>' in txt else ''))]
            (eff if used else cos).append('ModelCondition[%s]%s' % (' '.join(fl), '' if used else ':visual'))
            continue
        extra = b.get('AttributeModifier') or b.get('ArmorSetFlag') or b.get('AddMaxHealth') or b.get('LocomotorSetFlag') or b.get('CommandSet') or b.get('SpecialPowerTemplate') or ''
        eff.append(t + ('[%s]' % extra if extra else ''))
    return eff, cos


def parse_desc(s):
    if not s or 'Upgrades:' not in s:
        return None
    part = s.split('Upgrades:', 1)[1]
    items = [re.sub(r'^[^A-Za-z0-9]+', '', x).strip() for x in re.split(r'\\n|\n', part) if x.strip()]
    out = []
    for it in items:
        if not it or it.lower().startswith('none'):
            continue
        m = re.match(r'(.*?)\s*\((.*)\)\s*$', it)
        out.append((m.group(1).strip(), m.group(2).strip()) if m else (it, ''))
    return out


name2up = {}
for u in TECH:
    if tx(up[u].get('DisplayName')):
        name2up.setdefault(tx(up[u]['DisplayName']).lower().strip(), set()).add(u)
    for cid in buy[u]:
        if cid in BTN and tx(BTN[cid]['title']):
            name2up.setdefault(tx(BTN[cid]['title']).lower().strip(), set()).add(u)
units = sorted(o for o in built if o in objs and objs[o]['side'] in ('GDI', 'NOD', 'Alien'))
rows = []
S_OBJ = json.load(open(S + '/audit/stock.json'))['objs']
NEUTRAL = {u for u in TECH if u.startswith('Upgrade_MultifunctionUpgradeCenter')}


def members(o):
    t = open(objpath(o), encoding='utf-8').read()
    # squad members, and (B-08) spawned drones: the Combat Engineer's repair drone is the MRT's, which carries Battle Drones
    return sorted(set(re.findall(r'<InitialPayload\s+Name="([^"]+)"', t)) | set(re.findall(r'UnitType="([^"]+)"', t)) |
                  {x for x in re.findall(r'<SpawnTemplate>([^<]+)</SpawnTemplate>', t) if 'RepairDrone' in x})


def research_of(o):
    cs = objs[o].get('cs')
    return sorted({u for cid in sets.get(cs, []) for u in (cmds.get(cid, {}).get('Upgrade') or []) if cmds.get(cid, {}).get('Type') == 'PLAYER_UPGRADE'})


for o in units:
    ob = objs[o]
    real, cosm = {}, {}
    mem = [m for m in members(o) if m in objs]
    base = o[:-5] if o.endswith('Squad') else o
    txt = open(objpath(o), encoding='utf-8').read()
    named = set(re.findall(r'[>"]([A-Za-z0-9_]+)[<"]', txt))
    rel = sorted({x for x in objs if x != o and (x.startswith(base + '_') or x.startswith(base + 'Deployed') or x.startswith(base + 'RepairDrone'))
                  and objs[x]['side'] == objs[o]['side'] and not x.endswith(('Husk', 'Debris_01'))} - set(mem))
    mem = mem + [x for x in rel if os.path.exists(objpath(x))]
    for src in [o] + mem:
        for u in objs[src]['trig']:
            if u not in TECH or u in NEUTRAL:
                continue
            eff, cos = classify(src, u)
            tag = '' if src == o else '@' + src
            if eff:
                real.setdefault(u, []).extend(x + tag for x in eff); cosm.pop(u, None)
            elif u not in real:
                cosm.setdefault(u, []).extend(x + tag for x in cos)
    desc = tx(ob['desc'])
    pd = parse_desc(desc)
    du = [{'text': n, 'where': w, 'ids': sorted(name2up.get(n.lower(), []))} for n, w in (pd or [])]
    rows.append({'unit': o, 'side': ob['side'], 'name': (tx('Name:' + o) or ''), 'type_key': ob['type'], 'desc_key': ob['desc'], 'desc': desc,
                 'display': ob['disp'], 'real': real, 'cosmetic_only': cosm, 'desc_upgrades': du, 'desc_has_upgrades_section': pd is not None,
                 'stock_object': bool(ob.get('_stock')), 'built_by': sorted(built.get(o, [])),
                 'members': mem, 'researches': research_of(o), 'stock_display': (S_OBJ.get(o) or {}).get('disp'), 'stock_desc_key': (S_OBJ.get(o) or {}).get('desc')})
tech = {}
for u in sorted(TECH):
    tech[u] = {'name': tx(up[u].get('DisplayName')), 'icon': up[u].get('IconImage'), 'desc_key': up[u].get('Description'), 'desc': tx(up[u].get('Description')),
               'buttons': {c: dict(BTN.get(c) or {}, title_text=tx((BTN.get(c) or {}).get('title')), desc_text=tx((BTN.get(c) or {}).get('desc'))) for c in buy[u]},
               'researched_at': sorted(res_at.get(u, [])), 'stock_template': bool(up[u].get('_stock'))}
json.dump({'rows': rows, 'tech': tech}, open(S + '/audit/audit.json', 'w'), indent=1)
print(len(rows), 'units;', len(TECH), 'techs')
