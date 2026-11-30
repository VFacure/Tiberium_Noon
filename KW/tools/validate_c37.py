"""C-37 validator: decompile-and-diff compile-noon-006 against compile-noon-005; only the intended assets change.

    python tools/validate_c37.py <previous.big> <new.big>

Checks (named results in reports/c37-validation.json):
  stream     every changed/added/removed gameplay-stream asset is a C-37 asset (the objects tools/author_c37.py edited,
             their regenerated subfaction aliases, the two command sets, the two new weapons, the Enforcer command set,
             and the removed Air Supremacy research, command and button); all others byte-identical.
  removed    Upgrade_GDIAirSupremacy and its purchase command are gone from the stream, and no compiled asset
             references them (reference tables of every asset read back).
  queues     the compiled GDIAirTowerCommandSet and FSC_GDIZoneLancerSquadCommandSet equal
             reports/command-queue-overrides-c37.json; the Enforcer squad uses its own set with the Jump Jet command.
  weapons    the two new weapons exist and differ from their originals only in the intended fields (source check).
  entries    the BIG entries that differ are the gameplay stream (+ low-detail alias), the CSF (version label, the C-36
             and C-37 reviewed labels exactly as in tech-strings-c37.json), re-linked mission files, the string-hash
             table, and byte-identical renamed cdata files.
"""
import sys, json, struct, tempfile, re
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; sys.path.insert(0, str(F / 'tools'))
from archive_utils import catalog
from stream_io import load
from build_kw_localization import parse_csf
from manifest import read_manifest

old_big, new_big = Path(sys.argv[1]), Path(sys.argv[2])
def stream(big):
    cat = {r['name'].replace('\\', '/'): r for r in catalog(big)}; tmp = Path(tempfile.mkdtemp())
    with big.open('rb') as f:
        for ext in ('manifest', 'bin', 'imp', 'relo'):
            r = cat['data/static_mod.' + ext]; f.seek(r['offset']); (tmp / ('static_mod.' + ext)).write_bytes(f.read(r['size']))
    h, aa = load(tmp / 'static_mod.manifest')
    return cat, {a['name']: a for a in aa}
oc, old = stream(old_big); nc, new = stream(new_big)
names = {}
for a in list(new.values()) + list(old.values()): names[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
for p in sorted((B / 'reference/KW').glob('*.manifest')):
    for a in read_manifest(p)[1]: names.setdefault((int(a['type_id'], 16), int(a['instance_id'], 16)), a['name'])

auth = json.loads((F / 'reports/c37-authoring.json').read_text())
EDITED = {'GameObject:' + r['object'] for r in auth['object_edits']}
# subfaction aliases: generated copies of the family objects (kw-generated/CampaignStructureAliases.xml); an alias of an
# edited object changes with it
alias_src = (B / 'source/kw-generated/CampaignStructureAliases.xml').read_text(encoding='utf-8')
ALIASES = set()
for m in re.finditer(r'<GameObject id="([^"]+)".*?</GameObject>', alias_src, re.S):
    eq = re.findall(r'<EquivalentTo>([^<]+)</EquivalentTo>', m.group(0))
    if any('GameObject:' + x in EDITED for x in eq): ALIASES.add('GameObject:' + m.group(1))
C37_CHANGED = EDITED | ALIASES | {'LogicCommandSet:GDIAirTowerCommandSet', 'LogicCommandSet:FSC_GDIZoneLancerSquadCommandSet'}
C37_ADDED = {'WeaponTemplate:FSC_C37_GDIZoneTrooperRailgunAccelerated', 'WeaponTemplate:FSC_C37_GDIPaladinLaserEmitterOverkill',
             'LogicCommandSet:FSC_C37_GDIZoneEnforcerSquadCommandSet'}
C37_REMOVED = {'UpgradeTemplate:Upgrade_GDIAirSupremacy', 'LogicCommand:Command_PurchaseUpgradeGDIAirSupremacy',
               'ButtonSingleStateData:FR_State_Command_PurchaseUpgradeGDIAirSupremacy',
               'UnitAbilityButtonTemplate:FR_Button_Command_PurchaseUpgradeGDIAirSupremacy'}
# a removed button changes the store/containers that list the buttons (if any): accepted only by type, reported by name
CONTAINER_TYPES = ('UnitAbilityButtonTemplateStore:', 'PlayerPowerButtonTemplateStore:')

res = {}
changed = sorted(n for n in old.keys() & new.keys() if any(old[n][k] != new[n][k] for k in ('bin', 'imp', 'relo')) or old[n]['references'] != new[n]['references'])
added = sorted(new.keys() - old.keys()); removed = sorted(old.keys() - new.keys())
unexpected = ([n for n in changed if n not in C37_CHANGED and not n.startswith(CONTAINER_TYPES)]
              + [n for n in added if n not in C37_ADDED] + [n for n in removed if n not in C37_REMOVED])
res['stream'] = {'passed': not unexpected and set(added) == C37_ADDED, 'changed': changed, 'added': added, 'removed': removed,
                 'unexpected': unexpected, 'missing_added': sorted(C37_ADDED - set(added)),
                 'edited_but_unchanged': sorted(EDITED - set(changed)), 'equal': len(old.keys() & new.keys()) - len(changed)}

gone = ['UpgradeTemplate:Upgrade_GDIAirSupremacy', 'LogicCommand:Command_PurchaseUpgradeGDIAirSupremacy']
refs_to = [a['name'] for a in new.values() if any(names.get(tuple(r)) in gone for r in a['references'])]
res['removed'] = {'passed': not any(g in new for g in gone) and not refs_to, 'still_in_stream': [g for g in gone if g in new], 'referenced_by': refs_to}

def queue(name):
    a = new['LogicCommandSet:' + name]; n, p = struct.unpack_from('<II', a['bin'], 4)
    return [names[tuple(a['references'][struct.unpack_from('<I', a['bin'], p + 4 * i)[0]])].split(':', 1)[1] for i in range(n)]
ov = json.loads((F / 'reports/command-queue-overrides-c37.json').read_text())['overrides']
bad = [{'queue': r['queue'], 'want': r['after_commands'], 'got': queue(r['queue'])} for r in ov if queue(r['queue']) != r['after_commands']]
enf = queue('FSC_C37_GDIZoneEnforcerSquadCommandSet') if 'LogicCommandSet:FSC_C37_GDIZoneEnforcerSquadCommandSet' in new else []
res['queues'] = {'passed': not bad and enf == ['Command_GDICallForTransportInfantry', 'Command_Stop', 'Command_AttackMove', 'Command_ZoneTrooperSquadFireJumpJets'],
                 'checked': len(ov), 'bad': bad, 'enforcer_set': enf}

gen = (B / 'source/kw-generated/TechCoverageC37.xml').read_text(encoding='utf-8')
def wt(src, ident):
    m = re.search(r'<WeaponTemplate id="%s".*?</WeaponTemplate>' % re.escape(ident), src, re.S); return m.group(0) if m else ''
sys.path.insert(0, str(F / 'tools')); from kw_source_resolve import resolve
zt0 = wt(resolve('WeaponTemplate:GDIZoneTrooperRailgun').read_text(encoding='utf-8'), 'GDIZoneTrooperRailgun')
zt1 = wt(gen, 'FSC_C37_GDIZoneTrooperRailgunAccelerated')
pl0 = wt(resolve('WeaponTemplate:FSC_GDIPaladinLaserEmitter').read_text(encoding='utf-8'), 'FSC_GDIPaladinLaserEmitter')
pl1 = wt(gen, 'FSC_C37_GDIPaladinLaserEmitterOverkill')
res['weapons'] = {'passed': zt1.replace('FSC_C37_GDIZoneTrooperRailgunAccelerated', 'GDIZoneTrooperRailgun').replace('MinSeconds="1.5s" MaxSeconds="1.8s"', 'MinSeconds="1.8s" MaxSeconds="2.2s"') == zt0
                  and pl1.replace('FSC_C37_GDIPaladinLaserEmitterOverkill', 'FSC_GDIPaladinLaserEmitter').replace('Damage="1150" DamageTaperOff="-1" Radius="10"', 'Damage="1000" DamageTaperOff="-1" Radius="8"') == pl0
                  and 'WeaponTemplate:FSC_C37_GDIZoneTrooperRailgunAccelerated' in new and 'WeaponTemplate:FSC_C37_GDIPaladinLaserEmitterOverkill' in new}

def body(cat, big, n):
    r = cat[n]
    with big.open('rb') as f: f.seek(r['offset']); return f.read(r['size'])
ent_changed = sorted(n for n in oc.keys() & nc.keys() if oc[n]['size'] != nc[n]['size'] or body(oc, old_big, n) != body(nc, new_big, n))
ok_entry = lambda n: n.startswith('data/static_mod') or n.startswith('data/static_l_mod') or n == 'cnc3.csf' or n.startswith('data/maps/')
_, l0 = parse_csf(body(oc, old_big, 'cnc3.csf')); _, l1 = parse_csf(body(nc, new_big, 'cnc3.csf'))
d0 = {k.lower(): v for k, v in l0}; d1 = {k.lower(): v for k, v in l1}
csf_diff = sorted(k for k in set(d0) | set(d1) if d0.get(k) != d1.get(k))
tech = {k.lower(): v for k, v in json.loads((F / 'tech-strings-c37.json').read_text(encoding='utf-8'))['set'].items()}
tech_ok = all(d0.get(k, [(0, None)])[0][1] == r['before'] and d1.get(k, [(0, None)])[0][1] == r['after'] for k, r in tech.items())
csf_ok = sorted(csf_diff) == sorted(['version:format2', *tech]) and tech_ok
ckey = lambda n: '.'.join(n.rsplit('/', 1)[-1].split('.')[:3])
gone_c = {ckey(n): n for n in oc.keys() - nc.keys() if n.endswith('.cdata')}
came = [n for n in nc.keys() - oc.keys() if n.endswith('.cdata')]
pairs_ok = sum(1 for n in came if ckey(n) in gone_c and body(nc, new_big, n) == body(oc, old_big, gone_c[ckey(n)]))
other_ar = sorted(n for n in nc.keys() ^ oc.keys() if not n.endswith('.cdata'))
bad_changed = [n for n in ent_changed if not (ok_entry(n) or n.startswith('data/stringhashes.'))]
res['entries'] = {'passed': not bad_changed and not other_ar and pairs_ok == len(gone_c) == len(came) and csf_ok,
                  'changed': ent_changed, 'unexplained_changed': bad_changed, 'other_added_or_removed': other_ar,
                  'cdata_renamed': len(came), 'cdata_renamed_byte_identical': pairs_ok,
                  'csf_labels_changed': len(csf_diff), 'csf_unexpected': sorted(set(csf_diff) - {'version:format2', *tech}),
                  'csf_c37_labels_as_approved': tech_ok}
res['passed'] = all(v['passed'] for v in res.values() if isinstance(v, dict))
(F / 'reports/c37-validation.json').write_text(json.dumps(res, indent=1))
for k, v in res.items():
    if isinstance(v, dict): print(f'{k:10s}', 'PASS' if v['passed'] else 'FAIL')
print('ALL PASS' if res['passed'] else 'FAILED'); sys.exit(0 if res['passed'] else 1)
