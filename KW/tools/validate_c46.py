"""C-46 validator: the nine themed uplinks (docs/SUBFACTION_UPGRADES.md).

    python tools/validate_c46.py [static_mod.manifest]     default: the current candidate; writes reports/c46-validation.json

Checks (named results), on the compile inputs and on the compiled stream:
  upgrades   nine UpgradeTemplates, PLAYER, BuildCost 0, BuildTime 1s, in the compile inputs; each exists in the stream
  effects    each side's AttributeModifier has exactly RATE_OF_FIRE 110% and HEALTH_MULT 110%
  commands   the nine research commands are PLAYER_UPGRADE on their upgrade, each with a button template
  crawlers   every human crawler of a family (and the Scrin Signal Transmitter) lists exactly ONE themed uplink in its own set (the main side's),
             and each subfaction of the family has its own copy of that set with exactly ONE themed uplink (its own); the crawler references
             all of those sets
  ai         every AI crawler set lists ALL the family's themed uplinks, and every AI crawler grants all of them
  units      for each side the set of compiled objects that reference its modifier equals EXACTLY the unit list of tools/c46_sides.py
             (+ promotion variants); every one also references the side's upgrade, the subfaction marker or the main side's conflicts
  names      every label of the nine uplinks exists in the localisation and the description has the required wording
"""
import sys, json, re
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; sys.path.insert(0, str(F / 'tools'))
from manifest import read_manifest
from build_kw_localization import parse_csf
from kw_source_resolve import resolve
import c46_sides as C

man = Path(sys.argv[1]) if len(sys.argv) > 1 else B / 'candidate/data/static_mod.manifest'
ids = {}
for p in [*sorted((B / 'reference/KW').glob('*.manifest')), man]:
    for a in read_manifest(p)[1]: ids[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
refs = {}
for a in read_manifest(man)[1]: refs[a['name']] = [ids.get(tuple(r), '?') for r in a['references']]
res = {}


def check(name, ok, **info):
    res[name] = dict(passed=bool(ok), **info); print(('PASS ' if ok else 'FAIL ') + name, json.dumps(info)[:300])


GEN = (B / 'source/kw-generated/SubfactionUpgradesC46.xml').read_text(encoding='utf-8')
bad = []
for side in C.SIDES:
    m = re.search(r'<UpgradeTemplate id="%s"([^>]*)>' % re.escape(C.upgrade_id(side)), GEN)
    if not m or 'Type="PLAYER"' not in m.group(1) or 'BuildCost="0"' not in m.group(1) or 'BuildTime="1s"' not in m.group(1): bad.append(side)
    if 'UpgradeTemplate:' + C.upgrade_id(side) not in refs: bad.append(side + ' (not in stream)')
check('upgrades', not bad, sides=len(C.SIDES), problems=bad)
bad = []
for side in C.SIDES:
    m = re.search(r'<AttributeModifier id="%s"[^>]*>(.*?)</AttributeModifier>' % re.escape(C.modifier_id(side)), GEN, re.S)
    mods = re.findall(r'<Modifier Type="(\w+)" Value="([^"]+)"', m.group(1)) if m else None
    if mods != [('RATE_OF_FIRE', '110%'), ('HEALTH_MULT', '110%')] or 'AttributeModifier:' + C.modifier_id(side) not in refs: bad.append((side, mods))
check('effects', not bad, problems=bad)
bad = []
for side in C.SIDES:
    c = 'LogicCommand:' + C.command_id(side)
    if c not in refs or 'UpgradeTemplate:' + C.upgrade_id(side) not in refs[c]: bad.append((side, 'command'))
    if 'UnitAbilityButtonTemplate:FR_Button_' + C.command_id(side) not in refs: bad.append((side, 'button'))
check('commands', not bad, problems=bad)

def source_set(oid):
    t = resolve('GameObject:' + oid).read_text(encoding='utf-8'); a = t.index('<GameObject id="%s"' % oid)
    return re.search(r'\sCommandSet="([^"]*)"', t[a:t.index('>', a)]).group(1)


setcmds = {k.split(':', 1)[1]: [x.split(':', 1)[1] for x in v if x.startswith('LogicCommand:')] for k, v in refs.items() if k.startswith('LogicCommandSet:')}
ours = {C.command_id(s): s for s in C.SIDES}
themed = lambda lst: [ours[c] for c in lst if c in ours]
bad = []; n = 0
for fam, hosts in C.HOSTS.items():
    sides = C.FAMILIES[fam]
    for host in hosts:
        r = refs.get('GameObject:' + host, [])
        base = source_set(host)
        if themed(setcmds[base]) != [sides[0]]: bad.append((host, base, themed(setcmds[base])))
        for sub in sides[1:]:
            v = 'FSC_C46_%s_%s' % (sub, base)
            if 'LogicCommandSet:' + v not in refs: bad.append((host, v, 'not in the stream'))
            elif not re.search(r'<CommandSetUpgrade id="ModuleTag_C46_CS_%s" CommandSet="%s">\s*<TriggeredBy>%s</TriggeredBy>' % (sub, re.escape(v), C.SIDES[sub]['marker']), resolve('GameObject:' + host).read_text(encoding='utf-8')): bad.append((host, v, 'no CommandSetUpgrade module'))
            elif themed(setcmds.get(v, [])) != [sub]: bad.append((host, v, themed(setcmds.get(v, []))))
            elif [c for c in setcmds[v] if c not in ours] != [c for c in setcmds[base] if c not in ours]: bad.append((host, v, 'differs from the base set elsewhere'))
        n += 1
check('crawlers', not bad, hosts=n, problems=bad)
bad = []
for fam, hosts in C.HOSTS.items():
    if fam == 'Alien': continue
    sides = C.FAMILIES[fam]
    for host in hosts:
        r = refs.get('GameObject:FR_AI_' + host, [])
        base = 'FR_AI_' + source_set(host)
        if sorted(themed(setcmds[base])) != sorted(sides): bad.append((base, themed(setcmds[base])))
        miss = [s for s in sides if 'UpgradeTemplate:' + C.upgrade_id(s) not in r]
        if miss: bad.append(('FR_AI_' + host, 'does not grant', miss))
check('ai', not bad, problems=bad)
bad = []; counts = {}
for side, d in C.SIDES.items():
    want = set()
    for u in d['units']:
        want.add(u)
        for v in ('Veteran', 'Elite', 'Heroic'):
            if 'GameObject:%s_%s' % (u, v) in refs: want.add('%s_%s' % (u, v))
    got = {k.split(':', 1)[1] for k, v in refs.items() if k.startswith('GameObject:') and 'AttributeModifier:' + C.modifier_id(side) in v}
    counts[side] = len(got)
    alias = {g for g in got - want if resolve('GameObject:' + g) is None and g.endswith('MCV') and side == 'Alien'}
    if alias: counts[side + ' alias clones'] = sorted(alias); got -= alias
    if got != want: bad.append((side, 'extra', sorted(got - want), 'missing', sorted(want - got)))
    for o in got:  # the module's triggers are attributes, not stream references: check the compile input
        rp = resolve('GameObject:' + o)   # the subfaction MCVs are clones of AlienMCV generated at every build (kw-generated/CampaignStructureAliases.xml): they carry the Scrin module, inert for subfaction players (its ConflictsWith markers)
        t = (rp if rp is not None else B / 'source/kw-generated/CampaignStructureAliases.xml').read_text(encoding='utf-8'); a = t.index('<GameObject id="%s"' % o); body = t[a:t.index('</GameObject>', a)]
        m = re.search(r'<AttributeModifierUpgrade id="ModuleTag_C46_%s" RequiresAllTriggers="(\w+)"[^>]*AttributeModifier="%s">(.*?)</AttributeModifierUpgrade>' % (side, re.escape(C.modifier_id(side))), body, re.S)
        trig = re.findall(r'<TriggeredBy>([^<]+)', m.group(2)) if m else None; conf = re.findall(r'<ConflictsWith>([^<]+)', m.group(2)) if m else None
        if not m or trig != [C.upgrade_id(side)] + ([d['marker']] if d['marker'] else []) or conf != d['conflicts'] or m.group(1) != ('True' if d['marker'] else 'False'): bad.append((side, o, 'module', trig, conf))
check('units', not bad, objects=counts, problems=bad[:10])
csf = {k.lower(): v[0][1] for k, v in parse_csf((B / 'candidate/cnc3.csf').read_bytes())[1]}
bad = []
for side in C.SIDES:
    if csf.get(C.name_label(side).lower()) != C.SIDES[side]['title']: bad.append((side, 'name'))
    t = csf.get(C.desc_label(side).lower(), '')
    if not (t.startswith('Provides faster rate of fire and increased health to ') and t.endswith('.')): bad.append((side, 'desc', t))
check('names', not bad, problems=bad)
(F / 'reports/c46-validation.json').write_text(json.dumps({'manifest': str(man), 'results': res}, indent=1))
ok = all(r['passed'] for r in res.values()); print('ALL PASS' if ok else 'FAILED'); sys.exit(0 if ok else 1)
