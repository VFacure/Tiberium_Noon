#!/usr/bin/env python
"""Draft unit and structure descriptions under DESCRIPTION_STANDARD.md and audit the current text.

One command:   python gen_descriptions.py
Reads (never writes) the game data of both ports and writes, in this tool's parent folder,
audit.csv, audit.md and drafts.json.  Nothing is written into any game file.

Data sources
  TW  : _AddonBuild/inputs/firestorm-112-source.pkl  (Firestorm 1.12 native XML)
        overlaid by _AddonBuild/source/assets/*.xml (addon-authored objects)
        strings: newest _AddonBuild/compile-*/release-root/data/mod.str
  KW  : Tiberium_Noon/_Build/inputs/firestorm-112-source.pkl, _Build/source/assets/*.xml
        strings: Tiberium_Noon/_Build/candidate/cnc3.csf (merged native KW CSF)
Stock Tiberium Wars / Kane's Wrath objects that Firestorm never touched have no XML in either
project; they are audited from their strings only (category no-source, drafted text empty).
"""
import sys, os, re, csv, json, glob, pickle, struct, collections
import xml.etree.ElementTree as ET
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
_root = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
if os.path.isdir(os.path.join(_root, '_AddonBuild')):
    TW = _root
else:                                   # running from the KW copy: Tiberium_Noon/docs/descriptions/tools
    TW = os.path.join(os.path.dirname(os.path.abspath(os.path.join(HERE, '..', '..', '..'))), 'Tiberium_Noon_TW')
KW = os.path.join(os.path.dirname(TW), 'Tiberium_Noon')
OUT = os.path.abspath(os.path.join(HERE, '..'))

NBSP = ' '
BULLET = NBSP * 5 + '» '          # five no-break spaces (cp1252 A0), right guillemet (BB), space
NL = '\\n'                               # the two characters backslash + n inside a .str value


def local(tag):
    return tag.split('}')[-1]


def iter_t(e, name):
    return [x for x in e.iter() if local(x.tag) == name]


# ---------------------------------------------------------------- loading
def load_pickle(path):
    p = pickle.load(open(path, 'rb'))
    return {k: ET.fromstring(v if isinstance(v, str) else v.decode('utf8', 'replace')) for k, v in p.items()}


def overlay_source(d, folder):
    n = 0
    for f in glob.glob(os.path.join(folder, '*.xml')):
        try:
            top = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        for root in ([top] if top.get('id') else list(top)):
            t = local(root.tag); i = root.get('id')
            if i and t in ('GameObject', 'WeaponTemplate', 'ArmorTemplate', 'UpgradeTemplate', 'LogicCommand', 'LogicCommandSet', 'SpecialPowerTemplate'):
                d[t + ':' + i] = root; n += 1
    return n


def parse_str(raw):
    try:
        text = raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = raw.decode('cp1252')
    out = {}
    for m in re.finditer(r'(?ims)^\s*([A-Za-z0-9_:.-]+)\s*\r?\n\s*"(.*?)"\s*\r?\nEND\b', text):
        out[m[1].lower()] = (m[1], m[2])            # later wins (see MECHANISM.md on duplicates)
    return out


def parse_csf(raw):
    assert raw[:4] == b' FSC'
    n = struct.unpack_from('<6I', raw)[2]; p = 24; out = {}

    def u():
        nonlocal p
        v = struct.unpack_from('<I', raw, p)[0]; p += 4
        return v
    for _ in range(n):
        p += 4; count = u(); ln = u(); label = raw[p:p + ln].decode('cp1252'); p += ln; first = None
        for _ in range(count):
            tag = raw[p:p + 4]; p += 4; ln = u(); data = raw[p:p + ln * 2]; p += ln * 2
            text = bytes(x ^ 255 for x in data).decode('utf-16-le')
            if tag == b'WRTS':
                e = u(); p += e
            if first is None:
                first = text
        out[label.lower()] = (label, first.replace('\r\n', '\n').replace('\n', NL))
    return out


def category(o):
    k = set(o.get('KindOf', '').split())
    if 'STRUCTURE' in k: return 'structure'
    if 'INFANTRY' in k: return 'infantry'
    if 'AIRCRAFT' in k: return 'aircraft'
    if 'VEHICLE' in k: return 'vehicle'
    return 'other'


_NF = {}


def names_fallback():
    if not _NF:
        f = os.path.join(KW, '_Build', 'candidate', 'cnc3.csf')
        try:
            _NF.update({k: v for k, v in parse_csf(open(f, 'rb').read()).items() if k.startswith(('name:', 'upgradename:'))})
        except Exception:
            _NF['-'] = ('', '')
    return _NF


class Port:
    def __init__(self, name):
        self.name = name
        if name == 'TW':
            pk = os.path.join(TW, '_AddonBuild', 'inputs', 'firestorm-112-source.pkl')
            src = os.path.join(TW, '_AddonBuild', 'source', 'assets')
            strs = sorted(glob.glob(os.path.join(TW, '_AddonBuild', 'compile-*', 'release-root', 'data', 'mod.str')), key=os.path.getmtime)
            if not strs:
                strs = [os.path.join(TW, '_AddonBuild', 'baseline', 'data', 'mod.str')]
            self.strings = parse_str(open(strs[-1], 'rb').read()); self.strings_file = os.path.relpath(strs[-1], TW)
        else:
            pk = os.path.join(KW, '_Build', 'inputs', 'firestorm-112-source.pkl')
            src = os.path.join(KW, '_Build', 'source', 'assets')
            f = os.path.join(KW, '_Build', 'candidate', 'cnc3.csf')
            self.strings = parse_csf(open(f, 'rb').read()); self.strings_file = os.path.relpath(f, KW)
        self.d = load_pickle(pk); self.overlaid = overlay_source(self.d, src)

        def sub(prefix):
            return {k[len(prefix):]: v for k, v in self.d.items() if k.startswith(prefix)}
        self.objs = sub('GameObject:'); self.weapons = sub('WeaponTemplate:'); self.armors = sub('ArmorTemplate:')
        self.upgrades = sub('UpgradeTemplate:'); self.cmds = sub('LogicCommand:'); self.sets = sub('LogicCommandSet:')
        self.buttons = {}
        for k, v in self.d.items():
            if k.startswith('UnitAbilityButtonTemplateStore'):
                for b in v.iter():
                    if b.get('Id'):
                        st = b.find('{*}State')
                        if st is not None:
                            self.buttons[b.get('Id')] = (st.get('Title', ''), st.get('Description', ''))
        self.build_indexes()

    def s(self, label):
        if not label: return ''
        v = self.strings.get(label.lower())
        if v: return v[1]
        # stock display names ("Name:<X>") are not in the TW addon table; the native CSF holds them
        fb = names_fallback()
        v = fb.get(label.lower()) if label.lower().startswith(('name:', 'upgradename:')) else None
        return v[1] if v else ''

    def label_of(self, o):
        if o is None: return ''
        if o.get('DisplayName'): return o.get('DisplayName')
        c = o.find('{*}DisplayName')
        return (c.text or '').strip() if c is not None and c.text else (c.get('Label', '') if c is not None else '')

    def oname(self, oid):
        n = self.s(self.label_of(self.objs.get(oid)))
        return n or self.s('NAME:' + oid) or self.s('Name:' + oid)

    def build_indexes(self):
        self.obj_sets = {}
        for oid, o in self.objs.items():
            sets = [o.get('CommandSet')] if o.get('CommandSet') else []
            for c in iter_t(o, 'CommandSetUpgrade'):
                for x in c:
                    if local(x.tag) == 'CommandSet' and x.text: sets.append(x.text.strip())
                if c.get('CommandSet'): sets.append(c.get('CommandSet'))
            self.obj_sets[oid] = [s for s in sets if s in self.sets]
        self.set_cmds = {sid: [c.text.strip() for c in s if local(c.tag) == 'Cmd' and c.text] for sid, s in self.sets.items()}
        self.upg_where = collections.defaultdict(set); self.built_by = collections.defaultdict(set)
        self.produces = collections.defaultdict(list); self.researches = collections.defaultdict(list)
        self.cyard_builds = collections.defaultdict(list)
        for oid, sets in self.obj_sets.items():
            for sid in sets:
                for cid in self.set_cmds[sid]:
                    c = self.cmds.get(cid)
                    if c is None: continue
                    t = c.get('Type'); obj = c.findtext('{*}Object'); up = c.findtext('{*}Upgrade')
                    if t == 'UNIT_BUILD' and obj:
                        self.produces[oid].append(obj); self.built_by[obj].add(oid)
                    elif t == 'CONSTRUCTION_YARD_CONSTRUCT' and obj:
                        self.cyard_builds[oid].append(obj); self.built_by[obj].add(oid)
                    elif t in ('OBJECT_UPGRADE', 'PLAYER_UPGRADE') and up:
                        self.upg_where[up].add(oid); self.researches[oid].append(up)
        self.requires = collections.defaultdict(list); self.unlocks = collections.defaultdict(list)
        for oid, o in self.objs.items():
            for g in iter_t(o, 'GameDependency'):
                for r in g:
                    if local(r.tag) == 'RequiredObject' and r.text:
                        self.requires[oid].append(r.text.strip()); self.unlocks[r.text.strip()].append(oid)
        self.armor_cat = collections.defaultdict(set)
        for oid, o in self.objs.items():
            cat = category(o)
            for a in iter_t(o, 'ArmorSet'):
                if a.get('Armor'): self.armor_cat[a.get('Armor')].add(cat)


# ---------------------------------------------------------------- weapons -> damage types
IGNORE_DT = {'UNRESISTABLE', 'STATUS', 'DEFAULT', 'SURRENDER', 'HEAL', 'CLEANUP_HAZARD', 'SUBDUAL_BUILDING', 'KILL_GARRISONED', 'KILL_PILOT',
             'PENALTY', 'HEALING', 'UNDEFINED', 'DEPLOY', 'FALLING', 'MELEE'}


def weapon_damage(port, tid, seen=None):
    """({damagetype: total damage}, antimask) for a weapon template, following warheads and nested templates."""
    seen = seen if seen is not None else set()
    if tid in seen or tid not in port.weapons: return {}, set()
    seen.add(tid); w = port.weapons[tid]; res = collections.Counter(); anti = set((w.get('AntiMask') or '').split())
    for e in w.iter():
        dt = e.get('DamageType'); dmg = e.get('Damage')
        if dt and dmg and dt not in IGNORE_DT:
            try: res[dt] += float(dmg.rstrip('%'))
            except ValueError: pass
        for a in ('WarheadTemplate', 'WeaponTemplate', 'Template'):
            sub = e.get(a)
            if sub and sub != tid and sub in port.weapons:
                r2, a2 = weapon_damage(port, sub, seen); res.update(r2); anti |= a2
    return res, anti


def object_weapons(o):
    base, upg = [], []
    for w in iter_t(o, 'Weapon'):
        t = w.get('Template')
        if not t or t.endswith(('_Veteran', '_Elite', '_Heroic')) or w.get('ObjectStatus'): continue
        (upg if w.get('Upgrade') else base).append(t)
    return base, upg


def armor_pct(port, armor_id, dt):
    a = port.armors.get(armor_id)
    if a is None: return None
    for r in a:
        if local(r.tag) == 'Armor' and r.get('Damage') == dt:
            try: return float(r.get('Percent').rstrip('%'))
            except Exception: return None
    try: return float((a.get('Default') or '100%').rstrip('%'))
    except Exception: return 100.0


CATS = [('infantry', 'Infantry'), ('vehicle', 'Vehicles'), ('aircraft', 'Aircraft'), ('structure', 'Structures')]


def strong_vs(port, dts, anti):
    """Categories whose mean armor percentage (over the weapon's damage types) is at least 75% of the best category and at least 50%."""
    can_air = any('AIR' in x for x in anti)
    can_ground = 'ANTI_GROUND' in anti or not can_air
    means = {}
    for key, label in CATS:
        if key == 'aircraft' and not can_air: continue
        if key != 'aircraft' and not can_ground: continue
        vals = []
        for aid, cats in port.armor_cat.items():
            if key in cats:
                for dt in dts:
                    v = armor_pct(port, aid, dt)
                    if v is not None: vals.append(v)
        if vals: means[label] = sum(vals) / len(vals)
    if not means: return []
    best = max(means.values())
    return [lab for _, lab in CATS if lab in means and means[lab] >= 0.75 * best and means[lab] >= 50]


# ---------------------------------------------------------------- the draft
TYPE_LIST = ['Basic Infantry', 'Advanced Infantry', 'Heavy Infantry', 'Elite Infantry', 'Elite Cyborg Infantry', 'Advanced Cyborg Infantry', 'Basic Cyborg Infantry',
             'Airborne Infantry', 'Suicide Infantry', 'Support Infantry', 'Utility Infantry', 'Special Infantry', 'Commando', 'Feral Unit',
             'Light Vehicle', 'Transport Vehicle', 'Utility Vehicle', 'Bunker Vehicle', 'Construction Vehicle', 'Light Tank', 'Medium Tank', 'Heavy Tank', 'Superheavy Tank',
             'Medium Artillery', 'Heavy Artillery Tank', 'Stealth Artillery', 'Hit and Run Tank', 'Hovercraft', 'Medium Hovercraft',
             'Light Walker', 'Medium Walker', 'Armored Walker', 'Heavy Walker', 'Heavy Artillery Walker', 'Heavy Utility Walker', 'Superheavy Walker',
             'Utility Platform', 'Heavy Utility Platform',
             'Light Aircraft', 'Basic Aircraft', 'Medium Aircraft', 'Heavy Aircraft', 'Assault Aircraft', 'Transport Aircraft', 'Construction Aircraft',
             'Stealth Bomber', 'Superheavy Airship', 'Heavy Anti-Air', 'Hit and Run Drone',
             'Armored Ship', 'Heavy Capital Ship', 'Superheavy Capital Ship', 'Heavy Artillery Cruiser',
             'Base Defense', 'Advanced Base Defense', 'Elite Base Defense', 'Advanced Artillery Base Defense',
             'Armed Production Structure', 'Production Structure', 'Advanced Production Structure', 'Support Structure', 'Advanced Tech Structure',
             'Strategic Structure', 'Resource Structure', 'Advanced Resource Structure', 'Power Structure']
TYPE_NORMALISE = {'Basic MG Infantry': 'Basic Infantry', 'Basic Rocket Infantry': 'Basic Infantry', 'Advanced Artillery Base Defence': 'Advanced Artillery Base Defense',
                  'Infantry Officers': 'Support Infantry', 'Mutant Commando': 'Commando', 'Cybernetic Commando': 'Commando', 'Tamed Feral Unit': 'Feral Unit'}


def split_type(text):
    parts = text.split(NL)
    head = parts[0]; dt = None; strong = None; weak = None
    m = re.match(r'^(.*?)\.\s*Damage Type:\s*(.*)$', head)
    if m:
        head, dt = m[1], m[2].strip()
    else:
        head = re.sub(r'\.\s*(Strong|Weak) vs.*$', '', head).rstrip('.')
    for line in parts:
        if re.search(r'Strong vs', line): strong = re.sub(r'^.*?Strong vs\.?\s*', '', line).rstrip('.')
        if re.search(r'Weak vs', line): weak = re.sub(r'^.*?Weak vs\.?\s*', '', line).rstrip('.')
    if dt is None:                      # Zone Lancer style: damage type placed in the Desc, not here
        pass
    return head.strip(), dt, strong, weak, parts


def parse_desc(text):
    topics = collections.OrderedDict(); cur = None; malformed = []
    for line in text.split(NL):
        m = re.match(r'^([A-Z][A-Za-z ]+):\s*(.*)$', line)
        if not m:
            m2 = re.match(r'^ +([A-Z][A-Za-z ]+):\s*()$', line)
            if m2:
                m = m2; malformed.append(f'{m2[1]}: indented label')
        if m and not line.startswith(NBSP):
            cur = m[1]; topics[cur] = []
            if m[2].strip():
                topics[cur].append(m[2].strip()); malformed.append(f'{cur}: inline value')
            if line != m[1] + ':' and not m[2].strip():
                malformed.append(f'{cur}: trailing space')
        elif cur is not None:
            if line.startswith(BULLET):
                topics[cur].append(line[len(BULLET):])
            else:
                topics[cur].append(line.strip(NBSP + ' ').lstrip('»•').strip()); malformed.append(f'{cur}: bullet not standard')
        else:
            topics.setdefault('(untitled)', []).append(line); malformed.append('free text before any topic')
    return topics, malformed


SKIP_CMD = re.compile(r'(Stance|Sell|Guard|Stop|Scatter|Attack|Move|Rally|Repair|Garrison|Evacuate|Waypoint|PlaceBeacon)', re.I)


def draft_unit(port, oid, o):
    src = []; unc = []
    base, upg = object_weapons(o)
    dts = collections.Counter(); anti = set()
    for t in base + upg:
        r, a = weapon_damage(port, t); dts.update(r); anti |= a
    top = max(dts.values()) if dts else 0
    names = [k for k, v in dts.most_common() if v >= 0.3 * top][:3]
    if names: src.append('damage types: WeaponTemplate ' + ','.join(sorted(set(base + upg))[:3]))
    else: unc.append('no weapon damage found (unarmed, or damage defined outside WeaponTemplates)')
    strong = strong_vs(port, names, anti) if names else []
    if strong: src.append('strong vs: ArmorTemplate rows of armors used by each category')
    abil = []; upgs = []
    for sid in port.obj_sets.get(oid, []):
        for cid in port.set_cmds[sid]:
            c = port.cmds.get(cid)
            if c is None or c.get('Type') != 'SPECIAL_POWER' or SKIP_CMD.search(cid): continue
            b = port.buttons.get(cid)
            n = port.s(b[0]) if b else ''
            where = ''
            spid = c.findtext('{*}SpecialPower')
            if spid:
                for m in o.iter():
                    if m.get('SpecialPowerTemplate') == spid:
                        for t in iter_t(m, 'TriggeredBy'):
                            u = (t.text or '').strip()
                            if u in port.upg_where:
                                where = ', '.join(sorted({port.oname(x) or x for x in port.upg_where[u]})); break
                    if where: break
            if n and n not in [a for a, _ in abil]: abil.append((n, where))
    if abil: src.append('abilities: SPECIAL_POWER commands of ' + ','.join(port.obj_sets[oid][:2]))
    seen = set()
    for t in iter_t(o, 'TriggeredBy'):
        u = (t.text or '').strip()
        if u in port.upg_where and u not in seen:
            seen.add(u); up = port.upgrades.get(u)
            n = port.s(port.label_of(up)) if up is not None else ''
            where = ', '.join(sorted({port.oname(b) or b for b in port.upg_where[u]}))
            if n: upgs.append((n, where))
    if upgs: src.append('upgrades: TriggeredBy upgrades + researching command sets')
    return dict(names=names, strong=strong, abil=abil, upgs=upgs, src=src, unc=unc)


def bullets(items):
    return NL.join(BULLET + (f'{n} ({w})' if w else n) for n, w in items) if items else BULLET + 'None'


def render_unit(d, typ):
    t = f"{typ}. Damage Type: {', '.join(d['names']) if d['names'] else 'None'}{NL}Strong vs. {', '.join(d['strong']) if d['strong'] else 'None'}."
    return t, f"Abilities:{NL}{bullets(d['abil'])}{NL}Upgrades:{NL}{bullets(d['upgs'])}"


def draft_structure(port, oid, o):
    d = draft_unit(port, oid, o)
    try: pe = int(float(o.get('EnergyProduction', '0')))
    except ValueError: pe = 0
    d['power'] = 'None' if pe == 0 else (f'+{pe}' if pe > 0 else str(pe))
    d['built_at'] = sorted({port.oname(b) or b for b in port.built_by.get(oid, [])})
    d['produces'] = sorted({port.oname(x) or x for x in port.produces.get(oid, []) + port.cyard_builds.get(oid, [])})
    d['researches'] = sorted({port.s(port.label_of(port.upgrades[u])) for u in port.researches.get(oid, []) if u in port.upgrades} - {''})
    d['requires'] = sorted({port.oname(x) or x for x in port.requires.get(oid, [])})
    d['unlocks'] = sorted({port.oname(x) or x for x in port.unlocks.get(oid, [])})
    d['src'].append('structure fields: EnergyProduction, command sets (UNIT_BUILD, CONSTRUCTION_YARD_CONSTRUCT, upgrades), GameDependency RequiredObject')
    return d


def render_structure(d, typ):
    def lst(items, cap=8):
        if not items: return BULLET + 'None'
        shown = [BULLET + i for i in items[:cap]]
        if len(items) > cap: shown.append(BULLET + f'and {len(items) - cap} more')
        return NL.join(shown)
    one = lambda items: ', '.join(items) if items else 'None'
    t = f"{typ}. Damage Type: {', '.join(d['names']) if d['names'] else 'None'}{NL}Strong vs. {', '.join(d['strong']) if d['strong'] else 'None'}."
    desc = (f"Built at: {one(d['built_at'])}{NL}Power: {d['power']}{NL}Requires: {one(d['requires'])}{NL}"
            f"Produces:{NL}{lst(d['produces'])}{NL}Researches:{NL}{lst(d['researches'])}{NL}Unlocks:{NL}{lst(d['unlocks'])}{NL}"
            f"Abilities:{NL}{bullets(d['abil'])}{NL}Upgrades:{NL}{bullets(d['upgs'])}")
    return t, desc


# ---------------------------------------------------------------- compliance
UNIT_TOPICS = ['Type', 'Damage Type', 'Strong vs', 'Abilities', 'Upgrades']
STRUCT_TOPICS = ['Type', 'Damage Type', 'Strong vs', 'Built at', 'Power', 'Requires', 'Produces', 'Researches', 'Unlocks', 'Abilities', 'Upgrades']
TYPE_RE = re.compile(r'^[^.\\]+\. Damage Type: [^\\]+\\nStrong vs\. [^\\]+\.$')


def audit_text(kind, ttxt, dtxt):
    head, dt, strong, weak, parts = split_type(ttxt or '')
    topics, mal = parse_desc(dtxt or '')
    problems = list(mal)
    need = UNIT_TOPICS if kind == 'unit' else STRUCT_TOPICS
    have = {'Type': bool(head) and (head in TYPE_LIST), 'Damage Type': dt is not None, 'Strong vs': strong is not None}
    if head and head not in TYPE_LIST: problems.append(f'type "{head}" not in closed list')
    if weak is not None: problems.append('extra topic: Weak vs')
    if ttxt and not TYPE_RE.match(ttxt): problems.append('Type text shape differs from standard')
    for t in need[3:]: have[t] = t in topics
    for t, items in topics.items():
        if t in ('Abilities', 'Upgrades') and not items: problems.append(f'{t} empty')
        if kind == 'unit' and t not in ('Abilities', 'Upgrades'): problems.append(f'extra topic: {t}')
    present = [t for t in need if have.get(t)]; missing = [t for t in need if not have.get(t)]
    if not present: status = 'NON-COMPLIANT'
    elif not missing and not problems: status = 'COMPLIANT'
    else: status = 'PARTIAL'
    return status, present, missing, problems


# ---------------------------------------------------------------- override validation (STEP 2)
DAMAGE_VOCAB = {'CANNON', 'ROCKET', 'GRENADE', 'GUN', 'SNIPER', 'FLAME', 'LASER', 'BLAST', 'PIERCE', 'FORCE', 'REFLECTED'}
STRONG_VOCAB = {'Infantry', 'Vehicles', 'Aircraft', 'Structures'}
STRUCT_ORDER = ['Built at', 'Power', 'Requires', 'Produces', 'Researches', 'Unlocks', 'Abilities', 'Upgrades']
MAX_BULLET = 52
MAX_UNIT_LINES = 16


def validate_text(kind, ttxt, dtxt, extra_types=()):
    """Strict check of one final Type + Desc pair against DESCRIPTION_STANDARD.md. Returns a list of problems (empty = compliant)."""
    bad = []
    if not TYPE_RE.match(ttxt or ''): return ['Type text shape: expected "<Type>. Damage Type: <..>\nStrong vs. <..>."']
    head, rest = ttxt.split('. Damage Type: ', 1); dmg, strong = rest.split(NL + 'Strong vs. ', 1); strong = strong[:-1]
    if head not in TYPE_LIST and head not in extra_types: bad.append(f'type "{head}" not in the closed list')
    if head in TYPE_LIST and (kind == 'structure') != bool(re.search(r'Structure$|Base Defense$', head)): bad.append(f'type "{head}" does not fit a {kind}')
    dl = dmg.split(', ')
    if dl != ['None'] and (len(dl) > 3 or not set(dl) <= DAMAGE_VOCAB): bad.append(f'damage types: {dmg}')
    sl = strong.split(', ')
    if sl != ['None'] and not set(sl) <= STRONG_VOCAB: bad.append(f'strong vs: {strong}')
    if sl != ['None'] and sl != [x for x in ('Infantry', 'Vehicles', 'Aircraft', 'Structures') if x in sl]: bad.append('strong vs: wrong order')
    if dl == ['None'] and sl != ['None']: bad.append('unarmed but strong vs listed')
    for label, txt in (('Type', ttxt), ('Desc', dtxt)):
        if not txt or txt != txt.strip(' \u00a0') or any(c in txt for c in '\r\n\t'): bad.append(f'{label}: stray whitespace or real line break')
        try: txt.encode('cp1252')
        except UnicodeEncodeError: bad.append(f'{label}: not representable in cp1252')
        flat = txt.replace(BULLET, '')
        if '  ' in flat or (NL + ' ') in flat or (' ' + NL) in flat or '\u00a0' in flat: bad.append(f'{label}: double or edge space around a line break')
    lines = (dtxt or '').split(NL)
    nlines = 2 + len(lines)
    topics = []; cur = None; items = collections.OrderedDict()
    for ln in lines:
        if ln.startswith(BULLET):
            body = ln[len(BULLET):]
            if cur is None: bad.append('bullet before any topic'); continue
            if not body or body != body.strip() or '»' in body: bad.append(f'{cur}: bad bullet "{body}"')
            if len(body) > MAX_BULLET: bad.append(f'{cur}: bullet longer than {MAX_BULLET} ({len(body)}): {body}')
            items[cur].append(body)
        else:
            m = re.match(r'^(Abilities|Upgrades|Produces|Researches|Unlocks):$', ln)
            m1 = re.match(r'^(Built at|Requires): (.+)$', ln); m2 = re.match(r'^Power: (None|[+-]\d+)$', ln)
            if m: cur = m[1]; topics.append(cur); items[cur] = []
            elif m1: cur = None; topics.append(m1[1])
            elif m2: cur = None; topics.append('Power')
            else: bad.append(f'unrecognised line "{ln[:50]}"')
    want = ['Abilities', 'Upgrades'] if kind == 'unit' else STRUCT_ORDER
    if topics != want: bad.append(f'topics {topics} != {want}')
    for t, it in items.items():
        if not it: bad.append(f'{t}: empty (use a None bullet)')
        if 'None' in it and len(it) > 1: bad.append(f'{t}: None mixed with entries')
        if kind == 'structure' and len(it) > 9: bad.append(f'{t}: more than 8 entries')
        if len(it) > 1 and sum(1 for x in it if re.match(r'^and \d+ more$', x)) > 1: bad.append(f'{t}: several "and N more"')
    if kind == 'unit' and nlines > MAX_UNIT_LINES: bad.append(f'{nlines} lines (limit {MAX_UNIT_LINES})')
    return bad


def validate_overrides(only=()):
    folder = os.path.join(OUT, 'overrides')
    files = sorted(glob.glob(os.path.join(folder, '*.json')))
    if only: files = [f for f in files if os.path.basename(f)[:-5] in only]
    L = ['# Override validation', '', 'Generated by `gen_descriptions.py --overrides` from `overrides/*.json` against `DESCRIPTION_STANDARD.md` (strict: an object is compliant or not; no partial).', '']
    ok = True; maxlines = {}
    for f in files:
        if f.endswith('_stats.json'): continue
        data = json.load(open(f, encoding='utf-8')); fac = data['faction']; extra = tuple(data.get('type_extra', []))
        n_obj = n_ok = 0; fails = []; mx = {'unit': 0, 'structure': 0}
        for e in data['entries']:
            probs = validate_text(e['kind'], e['type'], e['desc'], extra)
            mx[e['kind']] = max(mx[e['kind']], 2 + len(e['desc'].split(NL)))
            n_obj += len(e['ids'])
            pid = e.get('primary') or e['ids'][0]
            if probs: fails.append((pid, probs))
            else: n_ok += len(e['ids'])
        L += [f'## {fac}', '', f'- entries: {len(data["entries"])}, objects covered: {n_obj}',
              f'- compliant: {n_ok}, non-compliant: {n_obj - n_ok}, partial: 0',
              f'- longest unit text: {mx["unit"]} lines; longest structure text: {mx["structure"]} lines', '']
        for pid, pr in fails:
            L.append(f'- FAIL {pid}: ' + ' | '.join(pr)); ok = False
        L.append('')
        print(f'{fac}: {n_ok}/{n_obj} compliant; {len(fails)} failing entries')
        for pid, pr in fails[:40]: print('  FAIL', pid, pr)
    open(os.path.join(OUT, 'overrides', 'VALIDATION' + ('_' + '_'.join(only) if only else '') + '.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    return ok


COLS = ['port', 'id', 'faction', 'kind', 'category', 'name', 'type_key', 'desc_key', 'status', 'topics_present', 'topics_missing', 'problems',
        'current_type', 'current_desc', 'draft_type', 'draft_desc', 'needs_curation', 'sources']


def run():
    ports = []
    for n in ('TW', 'KW'):
        try: ports.append(Port(n))
        except Exception as e: print(f'{n}: cannot load ({e!r})')
    rows = []; drafts = {}
    for P in ports:
        used = set()
        for oid, o in sorted(P.objs.items()):
            tk, dk = o.get('TypeDescription'), o.get('Description')
            if not tk: continue
            cat = category(o); kind = 'structure' if cat == 'structure' else 'unit'
            used.add(tk.lower()); used.add((dk or '').lower())
            cur_t, cur_d = P.s(tk), P.s(dk)
            d = (draft_structure if kind == 'structure' else draft_unit)(P, oid, o)
            head = split_type(cur_t)[0]
            typ = TYPE_NORMALISE.get(head, head) if head else ''
            if typ not in TYPE_LIST:
                d['unc'].append(f'type "{head or "(none)"}" needs a hand choice from the closed list'); typ = typ or '(choose type)'
            curate = list(d['unc'])
            derived = {n for n, _ in d['abil']}
            raw = [b for b in parse_desc(cur_d)[0].get('Abilities', []) if b and b != 'None']
            hand = [b for b in raw if re.sub(r' \(.*\)$', '', b) not in derived]
            if hand:
                d['abil'] = d['abil'] + [(b, '') for b in hand]
                d['src'].append(f'{len(hand)} ability line(s) carried over from the current text, not verifiable in data')
                curate.append('abilities carried from current text, not derivable from data (script/engine/passive): ' + '; '.join(hand))
            dt_, dd_ = (render_structure if kind == 'structure' else render_unit)(d, typ)
            status, present, missing, problems = audit_text(kind, cur_t, cur_d)
            ct = parse_desc(cur_d)[0]
            if ct.get('(untitled)'): curate.append('free text in current description (not a standard topic): ' + ' / '.join(ct['(untitled)']))
            delta = []
            h2, dt2, sv2, _, _ = split_type(cur_t); h3, dt3, sv3, _, _ = split_type(dt_)
            if dt2 is not None and dt2.upper() != (dt3 or '').upper(): delta.append(f'damage type: text says {dt2}, data says {dt3}')
            if sv2 is not None and sv2 != sv3: delta.append(f'strong vs: text says {sv2}, data says {sv3}')
            tu = sorted(x for x in ct.get('Upgrades', []) if x != 'None'); du = sorted(f'{n} ({w})' if w else n for n, w in d['upgs'])
            if ct.get('Upgrades') is not None and tu != du: delta.append('upgrades differ: text ' + '; '.join(tu) + ' / data ' + '; '.join(du))
            if delta: curate.append('CONTENT DIFFERS FROM DATA: ' + ' | '.join(delta))
            if not P.label_of(o): curate.append('no display name')
            rows.append(dict(port=P.name, id=oid, faction=(o.get('Side') or 'OTHER').upper(), kind=kind, category=cat, name=P.oname(oid) or oid, type_key=tk, desc_key=dk or '',
                             status=status, topics_present='|'.join(present), topics_missing='|'.join(missing), problems='; '.join(problems),
                             current_type=cur_t, current_desc=cur_d, draft_type=dt_, draft_desc=dd_, needs_curation='; '.join(curate), sources=' | '.join(d['src'])))
            drafts[P.name + ':' + oid] = dict(type_key=tk, desc_key=dk, type=dt_, desc=dd_)
        for key, (label, val) in sorted(P.strings.items()):
            if key.startswith('type:') and key not in used:
                tail = label.split(':', 1)[1]
                dk = 'desc:' + tail
                cur_d = P.strings.get(dk.lower(), ('', ''))[1]
                head = split_type(val)[0]
                kind = 'structure' if re.search(r'Structure|Defen[cs]e|Platform$', head) else 'unit'
                status, present, missing, problems = audit_text(kind, val, cur_d)
                nm = P.strings.get('name:' + tail.lower(), ('', ''))[1]
                rows.append(dict(port=P.name, id=tail, faction='(no source)', kind=kind, category='no-source', name=nm, type_key=label, desc_key=dk,
                                 status=status, topics_present='|'.join(present), topics_missing='|'.join(missing), problems='; '.join(problems),
                                 current_type=val, current_desc=cur_d, draft_type='', draft_desc='',
                                 needs_curation='no XML for this object in either project (stock game object): needs a stock-data dump or hand curation', sources=''))
    with open(os.path.join(OUT, 'audit.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, COLS); w.writeheader()
        for r in rows:
            r = dict(r)
            for k in ('current_type', 'current_desc', 'draft_type', 'draft_desc'): r[k] = r[k].replace(NBSP, '~')   # ~ = NBSP, visible
            w.writerow(r)
    json.dump(drafts, open(os.path.join(OUT, 'drafts.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    write_md(rows, ports)
    return rows


def write_md(rows, ports):
    c = collections.Counter((r['port'], r['faction'], r['status']) for r in rows)
    L = ['# Description audit', '',
         'Generated by `tools/gen_descriptions.py`. `COMPLIANT` = every topic present in the standard format; `PARTIAL` = some topics present or format deviations; '
         '`NON-COMPLIANT` = no standard topic found. Rows with faction `(no source)` are stock-game objects with no XML in either project (audited from strings only).', '']
    for P in ports:
        L += [f'## {P.name} port', '', f'Strings read from `{P.strings_file}` ({len(P.strings)} labels); objects with XML: {len(P.objs)}; addon-authored overlay files: {P.overlaid}.', '',
              '| Faction | Objects | Compliant | Partial | Non-compliant |', '|---|---:|---:|---:|---:|']
        tot = [0, 0, 0, 0]
        for f in sorted({r['faction'] for r in rows if r['port'] == P.name}):
            a = [c[(P.name, f, s)] for s in ('COMPLIANT', 'PARTIAL', 'NON-COMPLIANT')]
            L.append(f'| {f} | {sum(a)} | {a[0]} | {a[1]} | {a[2]} |'); tot = [tot[0] + sum(a)] + [tot[i + 1] + a[i] for i in range(3)]
        L += [f'| **Total** | **{tot[0]}** | **{tot[1]}** | **{tot[2]}** | **{tot[3]}** |', '']
        k = collections.Counter(r['kind'] for r in rows if r['port'] == P.name)
        ns = sum(1 for r in rows if r['port'] == P.name and r['category'] == 'no-source')
        L += [f'Units: {k["unit"]}, structures: {k["structure"]}. Objects with no XML source (string-only audit): {ns}.', '']
    cur = [r for r in rows if r['needs_curation']]
    L += ['## Objects needing hand curation', '', f'{len(cur)} of {len(rows)} rows carry a curation note (column `needs_curation` of audit.csv). Reasons:', '']
    why = collections.Counter()
    keys = ['no weapon damage found', 'type "', 'abilities carried from current text', 'free text in current description', 'CONTENT DIFFERS FROM DATA', 'no XML for this object', 'no display name']
    for r in cur:
        for k in keys:
            if k in r['needs_curation']: why[k.rstrip('"').strip()] += 1
    for k, v in why.most_common(): L.append(f'- {k}: {v} rows')
    for P in ports:
        sub = [r for r in cur if r['port'] == P.name]
        L += ['', f'{P.name}: {len(sub)} rows with a curation note.']
    open(os.path.join(OUT, 'audit.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    if '--overrides' in sys.argv:
        sys.exit(0 if validate_overrides([a for a in sys.argv[1:] if not a.startswith('--')]) else 1)
    rows = run(); print(len(rows), 'rows written to', OUT)
