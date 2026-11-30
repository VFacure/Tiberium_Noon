"""C-43 validator (KW 0.1.10): decompile-and-diff proof that the owner's tweak lists and the queue-order review landed,
and that nothing else changed (docs/BALANCE_0.1.10.md, docs/QUEUE_ORDER.md).

    python tools/validate_c43.py <previous.big> <new.big>      writes reports/c43-validation.json, exit 1 on any FAIL

Checks (named results):
  queues    every command set of reports/command-queue-overrides-c43.json reads, in the new stream, exactly its
            after_commands; every other command set is identical to the previous build.
  order     the queue-order rules (tools/c43_queues.py) hold on the new stream: vanilla units first, one master order
            per faction and tab, no duplicates.
  removed   the aerial Mantis (GameObject:NODMantis), its build command and its four experience templates are gone; no
            command set offers the Mammoth Tank MK.II, the Eiffel, the aerial Mantis, the four epics on an Offensive
            Crawler, or the Rhino/Thunderhead outside the Reclamator Hub.
  added     the ground-Mantis build command and the Scrin requisition money object exist.
  diff      every stream asset that differs from the previous build is one C-43 meant to change (edited assets, changed
            queues, subfaction aliases of edited objects, AI personalities of the regenerated unit mix, the removed and
            added assets); everything else is byte-identical.
  strings   each tech-strings-c43.json label reads its after text; the version label reads 0.1.10.
"""
import sys, json, struct, tempfile, re
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; sys.path.insert(0, str(F / 'tools'))
from archive_utils import catalog
from stream_io import load
from build_kw_localization import parse_csf
import c43_queues as Q

old_big, new_big = Path(sys.argv[1]), Path(sys.argv[2])
res = {}


def check(name, ok, **info):
    res[name] = dict(passed=bool(ok), **info); print(('PASS ' if ok else 'FAIL ') + name, json.dumps(info)[:400])


def body(cat, big, n):
    r = cat[n]
    with big.open('rb') as f: f.seek(r['offset']); return f.read(r['size'])


def open_big(big):
    cat = {r['name'].replace(chr(92), '/'): r for r in catalog(big)}
    tmp = Path(tempfile.mkdtemp())
    for ext in ('manifest', 'bin', 'imp', 'relo'): (tmp / ('static_mod.' + ext)).write_bytes(body(cat, big, 'data/static_mod.' + ext))
    h, aa = load(tmp / 'static_mod.manifest')
    return cat, {a['name']: a for a in aa}, tmp / 'static_mod.manifest'


oc, old, om = open_big(old_big); nc, new, nm = open_big(new_big)
osets, ocmds = Q.stream_tables(om); nsets, ncmds = Q.stream_tables(nm)
ov = {r['queue']: r for r in json.loads((F / 'reports/command-queue-overrides-c43.json').read_text())['overrides']}
bad_q = {k: {'want': r['after_commands'], 'got': nsets.get(k)} for k, r in ov.items() if nsets.get(k) != r['after_commands']}
bad_q.update({k: 'changed without a C-43 override' for k in osets if k not in ov and nsets.get(k) != osets[k]})
check('queues', not bad_q, changed=len(ov), problems=bad_q)

master = Q.master_order(nsets, ncmds); viol = Q.check(nsets, ncmds, master)
check('order', not viol, violations=viol[:20])

gone = ['GameObject:NODMantis', 'LogicCommand:Command_ConstructNODMantis'] + ['ExperienceLevelTemplate:NODMantisExperienceLevel_%d' % i for i in range(1, 5)]
offered = lambda cmd: sorted(k for k, v in nsets.items() if cmd in v and k != 'AllUnitsConstruct_CommandSet')
forbid = {'Command_FSC_Construct_GDIMammothTank_EP1': [], 'Command_FSC_Construct_NODEiffel': [], 'Command_ConstructNODMantis': []}
for c in ('Command_ConstructGDIMarv', 'Command_ConstructGDIMammothMK2', 'Command_ConstructNODRedeemer', 'Command_ConstructNODDarkTwilight'):
    forbid[c] = [k for k in offered(c) if 'Crawler' in k or 'WarFactory' in k or 'DropZone' in k]
hub = ['GDIReclamatorHubCommandSet', 'GDIReclamatorHubPVEGameModeCommandSet']
rh = {c: offered(c) for c in ('Command_FSC_Regular_GDIRhino', 'Command_FSC_Regular_GDIThunderhead')}
EPICS = {'Command_ConstructGDIMarv', 'Command_ConstructGDIMammothMK2', 'Command_ConstructNODRedeemer', 'Command_ConstructNODDarkTwilight'}
leak = lambda c, v: v if c in EPICS else offered(c)  # epics: only crawler / War Factory / Drop Zone sets count; others: any set
leaks = {c: leak(c, v) for c, v in forbid.items() if leak(c, v)}
check('removed', all(g in old and g not in new for g in gone) and not leaks and all(v == hub for v in rh.values()),
      gone={g: (g in old, g not in new) for g in gone}, still_offered=leaks, rhino_thunderhead=rh)
check('added', 'LogicCommand:Command_C43_ConstructFSC_NODMantis' in new and 'GameObject:FSC_C43_SupplyClickMoneyAlien' in new
      and ncmds.get('Command_C43_ConstructFSC_NODMantis') == 'FSC_NODMantis')

# diff: what changed, and is each change one C-43 meant
auth = json.loads((F / 'reports/c43-authoring.json').read_text())
expected = {e['asset'] for e in auth['object_edits'] if ':' in e['asset'] and not e['asset'].startswith('StrategicRecruitment')}
expected |= {'LogicCommandSet:' + k for k in ov} | set(gone) | {'LogicCommand:Command_C43_ConstructFSC_NODMantis', 'GameObject:FSC_C43_SupplyClickMoneyAlien'}
alias_src = (B / 'source/kw-generated/CampaignStructureAliases.xml').read_text(encoding='utf-8')
edited_objs = {a.split(':', 1)[1] for a in expected if a.startswith('GameObject:')}
for m in re.finditer(r'<GameObject id="([^"]+)".*?<EquivalentTo>([^<]+)</EquivalentTo>', alias_src, re.S):
    if m.group(2) in edited_objs: expected.add('GameObject:' + m.group(1))
same = lambda a, b: a['bin'] == b['bin'] and a['imp'] == b['imp'] and a['relo'] == b['relo']
changed = sorted(n for n in new if n in old and not same(old[n], new[n]))
added = sorted(n for n in new if n not in old); removed = sorted(n for n in old if n not in new)
ai = lambda n: n.startswith(('AIPersonalityDefinition:', 'StrikeForceBuildTemplate:')) or 'Recruit' in n  # regenerated mix; the GC strike-force element (StrategicRecruitment.xml)
unexpected = [n for n in changed + added + removed if n not in expected and not ai(n)]
check('diff', not unexpected, changed=len(changed), added=added, removed=removed, unexpected=unexpected[:40],
      ai_or_recruitment_changed=sorted(n for n in changed if ai(n))[:60])

csf = {k.lower(): v[0][1] for k, v in parse_csf(body(nc, new_big, next(n for n in nc if n.lower().endswith('cnc3.csf'))))[1]}
st = json.loads((F / 'tech-strings-c43.json').read_text(encoding='utf-8'))['set']
wrong = [k for k, r in st.items() if csf.get(k.lower()) != r['after']]
check('strings', not wrong and '0.1.10' in csf.get('version:format2', ''), labels=len(st), wrong=wrong, version=csf.get('version:format2'))
(F / 'reports/c43-validation.json').write_text(json.dumps({'old': str(old_big), 'new': str(new_big), 'results': res}, indent=1))
ok = all(r['passed'] for r in res.values()); print('ALL PASS' if ok else 'FAILED'); sys.exit(0 if ok else 1)
