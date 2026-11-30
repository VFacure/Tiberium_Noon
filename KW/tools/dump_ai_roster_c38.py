"""C-38 (A): what the KW skirmish AI can build from the uplink rosters, read from the compiled candidate stream.

    python tools/dump_ai_roster_c38.py     ->  reports/ai-roster-c38.json  (summary printed)

For every uplink-gated unit (GameObject GameDependency NeededUpgrade = an Orbital Command / Subterranean Operations
uplink) it records: the uplink, the compiled AI flag SkirmishAIInformation UnitBuilderStandardCombatUnit, the unit's
production queue type, every compiled command set that offers its UNIT_BUILD command, whether the AI crawler copy that
grants the uplink offers it and has a production queue of that type, and the same command sets in TW's frozen reference
(inputs/tw-commandsets.json). Personalities: every skirmish AIPersonalityDefinition in the build, by Side, with the
family whose objects it builds (subfactions build the family's objects; docs/SUBFACTION_RESTORE.md).
"""
from pathlib import Path
import sys, json, re, struct, collections
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
sys.path.insert(0, str(F / 'tools'))
from stream_io import load_selected
from manifest import read_manifest
from kw_source_resolve import resolve

man = B / 'candidate/data/static_mod.manifest'
names = {}
for p in [*sorted((B / 'reference/KW').glob('*.manifest')), man]:
    for a in read_manifest(p)[1]: names[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
_, sets = load_selected(man, lambda a: a['name'].startswith('LogicCommandSet:'))
cs = {}
for a in sets:
    if len(a['bin']) < 12: continue
    n, p = struct.unpack_from('<II', a['bin'], 4)
    cs[a['name'].split(':', 1)[1]] = [names[tuple(a['references'][struct.unpack_from('<I', a['bin'], p + 4 * i)[0]])].split(':', 1)[1] for i in range(n)]
_, cmds = load_selected(man, lambda a: a['name'].startswith('LogicCommand:') and ('Construct' in a['name'] or 'Regular' in a['name']))
builds = {}
for a in cmds:
    objs = [names.get(tuple(r), '') for r in a['references'] if names.get(tuple(r), '').startswith('GameObject:')]
    if objs: builds[a['name'].split(':', 1)[1]] = objs[0].split(':', 1)[1]
by_unit = collections.defaultdict(list)
for c, o in builds.items(): by_unit[o].append(c)
gold = json.loads((B / 'inputs/tw-commandsets.json').read_text())

# uplink-gated units, from the compiled source files
units = {}
for c, o in builds.items():
    p = resolve('GameObject:' + o)
    if not p or not p.exists(): continue
    s = p.read_text(encoding='utf-8')
    m = re.search(r'<GameObject id="%s".*?</GameObject>' % re.escape(o), s, re.S)
    if not m: continue
    t = m.group(0)
    need = re.findall(r'<GameDependency>\s*<NeededUpgrade>([^<]*Uplink[^<]*)</NeededUpgrade>', t)
    if not need: continue
    q = re.search(r' ProductionQueueType="([^"]*)"', t)
    units[o] = {'uplink': need[0], 'queue_type': q and q.group(1)}
# compiled AI flag: SkirmishAIInformation (BaseBuildingLocation, DPS ptr 0, DamageType, AntiMask, UnitBuilderStandardCombatUnit)
_, objs = load_selected(man, lambda a: a['name'].split(':', 1)[-1] in units and a['name'].startswith('GameObject:'))
for a in objs:
    b = a['bin']; flag = None
    for off in range(0, min(len(b), 4096) - 20, 4):
        loc, dps, dt, am = struct.unpack_from('<IIII', b, off)
        if loc < 8 and dps == 0 and dt == 20 and am == 2 and b[off + 17:off + 20] == b'\0\0\0' and b[off + 16] in (0, 1):
            flag = bool(b[off + 16]); break
    units[a['name'].split(':', 1)[1]]['ai_unit_builder_flag_compiled'] = flag

ai = (B / 'source/kw-generated/CrawlerAI.xml').read_text(encoding='utf-8')
crawlers = {}
for m in re.finditer(r'<GameObject id="(FR_AI_FSC_\w+)".*?</GameObject>', ai, re.S):
    t = m.group(0)
    crawlers[m.group(1)] = {'command_set': re.search(r'CommandSet="([^"]*)"', t).group(1),
                            'grants': re.findall(r'<GrantUpgradeCreate id="ModuleTag_FR_Auto\w+" UpgradeToGrant="([^"]*)"', t),
                            'queues': re.findall(r'<ProductionUpdate [^>]*? Type="([^"]*)"', t)}
rows = []
for o, u in sorted(units.items()):
    offer = sorted(k for k, v in cs.items() if any(c in v for c in by_unit[o]))
    tw = sorted(k for k, v in gold.items() if any(c in v for c in by_unit[o]))
    granting = [k for k, v in crawlers.items() if u['uplink'] in v['grants']]
    rows.append(dict(unit=o, **u, build_commands=by_unit[o], kw_command_sets=offer, tw_command_sets_frozen=tw,
                     ai_crawler_granting_uplink=granting,
                     ai_crawler_offers_it=[k for k in granting if crawlers[k]['command_set'] in offer],
                     ai_crawler_has_queue=[k for k in granting if u['queue_type'] in crawlers[k]['queues']]))
pers = collections.defaultdict(list)
import xml.etree.ElementTree as ET
for p in [B / 'source/kw-generated/SubfactionAI.xml', *sorted((B / 'recovered-native/AIPersonalityDefinition').glob('*.xml'))]:
    for e in ET.parse(p).getroot():
        if e.tag.endswith('AIPersonalityDefinition') and e.get('SkirmishPersonality') == 'True':
            side = next((c.text for c in e if c.tag.endswith('Side')), None)
            pers[side].append(e.get('id'))
FAMILY = {'GDI': 'GDI', 'SteelTalons': 'GDI', 'ZOCOM': 'GDI', 'NOD': 'NOD', 'BlackHand': 'NOD', 'MarkedOfKane': 'NOD', 'Alien': 'Alien', 'Reaper17': 'Alien', 'Traveler59': 'Alien'}
fam_units = {f: [r['unit'] for r in rows if r['uplink'].startswith('Upgrade_FSC_' + f)] for f in ('GDI', 'NOD')}
personalities = {side: {'family': FAMILY.get(side), 'personalities': sorted(v), 'uplink_roster': fam_units.get(FAMILY.get(side), [])} for side, v in sorted(pers.items())}
problems = [r['unit'] for r in rows if not (r['ai_unit_builder_flag_compiled'] and r['kw_command_sets'] and r['ai_crawler_offers_it'] and r['ai_crawler_has_queue'])]
missing_vs_tw = {r['unit']: sorted(set(r['tw_command_sets_frozen']) - set(r['kw_command_sets'])) for r in rows if set(r['tw_command_sets_frozen']) - set(r['kw_command_sets'])}
out = {'purpose': 'C-38 (A): uplink roster reachable by the KW skirmish AI, from the compiled candidate (docs/AI_ROSTER.md)',
       'build': str(man), 'units': rows, 'ai_crawlers': crawlers, 'personalities_by_side': personalities,
       'units_with_a_data_gap': problems, 'tw_command_sets_missing_in_kw': missing_vs_tw}
(F / 'reports/ai-roster-c38.json').write_text(json.dumps(out, indent=1))
print(len(rows), 'uplink-gated units;', 'data gaps:', problems or 'none', '; TW sets missing in KW:', missing_vs_tw or 'none')
print({s: (v['family'], len(v['personalities']), len(v['uplink_roster'])) for s, v in personalities.items()})
