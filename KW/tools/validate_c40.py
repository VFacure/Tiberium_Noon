"""C-40 validator: decompile-and-diff compile-noon-010 against compile-noon-009; only the intended AI assets change.

    python tools/validate_c40.py <previous.big> <new.big>

Checks (named results in reports/c40-validation.json):
  personalities  the 45 family skirmish personalities (GDI, Nod, Scrin and the six subfactions, five each) changed; the
                 five Random ones are byte-identical. Each changed one now references the _TN epic states and its
                 TN_<family>LateEpic state and no Firestorm epic state (_FS); its compiled payload carries the
                 instance id of every unit in its UnitOverride mix and of the family's builder epic.
  states         the 8 _TN epic states and 3 TN_*LateEpic states were added; each _TN state is its _FS original plus one
                 TimerHeuristic (same references, payload larger); the _FS originals are unchanged.
  openings       the three mega-unit-rush openings now exist as _TN copies (and their subfaction clones) without epic
                 orders; the _FS mega-rush openings and their subfaction clones are the only removed assets.
  stream         nothing else in the gameplay stream changed, was added or was removed.
  entries        only the gameplay stream, its low-detail alias, the CSF (version label only), re-linked mission files, the
                 string-hash table and byte-identical renamed cdata files differ; the label ends in 0.1.8.
"""
import sys, json, struct, tempfile, re
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; sys.path.insert(0, str(F / 'tools'))
from archive_utils import catalog
from stream_io import load
from build_kw_localization import parse_csf
from manifest import read_manifest
from sage_hash import hash_string
import author_subfaction_ai as A

old_big, new_big = Path(sys.argv[1]), Path(sys.argv[2])


def body(cat, big, n):
    r = cat[n]
    with big.open('rb') as f: f.seek(r['offset']); return f.read(r['size'])


def stream(big, cat, base):
    tmp = Path(tempfile.mkdtemp())
    for ext in ('manifest', 'bin', 'imp', 'relo'): (tmp / (Path(base).name + '.' + ext)).write_bytes(body(cat, big, base + '.' + ext))
    h, aa = load(tmp / (Path(base).name + '.manifest'))
    return {a['name']: a for a in aa}


oc = {r['name'].replace('\\', '/'): r for r in catalog(old_big)}; nc = {r['name'].replace('\\', '/'): r for r in catalog(new_big)}
old = stream(old_big, oc, 'data/static_mod'); new = stream(new_big, nc, 'data/static_mod')
names = {}
for a in list(new.values()) + list(old.values()): names[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
for p in sorted((B / 'reference/KW').glob('*.manifest')):
    for a in read_manifest(p)[1]: names.setdefault((int(a['type_id'], 16), int(a['instance_id'], 16)), a['name'])
refs = lambda a: {names.get(tuple(r), '?') for r in a['references']}
same = lambda n: all(old[n][k] == new[n][k] for k in ('bin', 'imp', 'relo')) and old[n]['references'] == new[n]['references']
changed = sorted(n for n in old.keys() & new.keys() if not same(n))
added = sorted(new.keys() - old.keys()); removed = sorted(old.keys() - new.keys())
res = {}

# ---------------------------------------------------------------- personalities
SIDES = {'GDI': 'GDI', 'NOD': 'NOD', 'Alien': 'Alien', 'SteelTalons': 'GDI', 'ZOCOM': 'GDI', 'BlackHand': 'NOD',
         'MarkedOfKane': 'NOD', 'Reaper17': 'Alien', 'Traveler59': 'Alien'}
ARCH = ['Optimal', 'Offensive', 'Defensive', 'Guerilla', 'Overlord']
fam_p = {'AIPersonalityDefinition:%d%s%s' % (i + 1, s, a): f for s, f in SIDES.items() for i, a in enumerate(ARCH)}
rnd_p = {'AIPersonalityDefinition:%dRandom%s' % (i + 1, a) for i, a in enumerate(ARCH)}
EPIC_FS = {'AIStrategicStateDefinition:' + s for s in A.EPIC_STATES}
per = {}
for n, fam in fam_p.items():
    a = new.get(n); r = refs(a) if a else set()
    words = set(struct.unpack_from('<%dI' % (len(a['bin']) // 4), a['bin'])) if a else set()
    units = list(A.MIX[fam]) + [A.BUILDER_EPIC[fam]]
    missing_units = [u for u in units if hash_string(u.lower()) not in words]
    ok = (a is not None and n in changed and not (r & EPIC_FS) and 'AIStrategicStateDefinition:TN_%sLateEpic' % fam in r
          and not missing_units)
    per[n] = {'ok': ok, 'tn_states': sorted(x for x in r if x.endswith('_TN') or 'LateEpic' in x), 'missing_override_units': missing_units}
rand = {n: n in new and n in old and same(n) for n in rnd_p}
res['personalities'] = {'passed': all(v['ok'] for v in per.values()) and all(rand.values()), 'family_changed_ok': sum(v['ok'] for v in per.values()),
                        'random_unchanged': sum(rand.values()), 'failures': {k: v for k, v in per.items() if not v['ok']}}

# ---------------------------------------------------------------- states
TN = {'AIStrategicStateDefinition:' + s[:-3] + '_TN': 'AIStrategicStateDefinition:' + s for s in A.EPIC_STATES}
LATE = {'AIStrategicStateDefinition:TN_%sLateEpic' % f for f in A.BUILDER_EPIC}
st = {}
for tn, fs in TN.items():
    a, b = new.get(tn), new.get(fs)
    st[tn] = {'ok': a is not None and tn in added and b is not None and same(fs) and refs(a) == refs(b) and len(a['bin']) > len(b['bin']),
              'bytes': (len(b['bin']) if b else None, len(a['bin']) if a else None)}
for n in LATE:
    a = new.get(n); fam = n.split('TN_')[1].replace('LateEpic', '')
    st[n] = {'ok': a is not None and n in added and hash_string(A.BUILDER_EPIC[fam].lower()) in set(struct.unpack_from('<%dI' % (len(a['bin']) // 4), a['bin']))}
res['states'] = {'passed': all(v['ok'] for v in st.values()), **st}

# ---------------------------------------------------------------- openings
# opening orders are stored as name strings (C-40: checked in the compiled payload), so look for the names
has_epic = lambda b: any(bytes(1) + u.encode() + bytes(1) in b for u in A.EPIC_OPENING_ORDERS)
mega_new = [n for n in added if n.startswith('SkirmishOpeningMove:') and 'MegaUnitRush_TN' in n]
mega_gone = [n for n in removed if n.startswith('SkirmishOpeningMove:') and 'MegaUnitRush_FS' in n]
op = {}
for n in mega_new:
    oldn = n.replace('MegaUnitRush_TN', 'MegaUnitRush_FS')
    before = old.get(oldn)
    op[n] = {'ok': not has_epic(new[n]['bin']) and before is not None and has_epic(before['bin']) and len(new[n]['bin']) < len(before['bin']),
             'had_epic_orders_before': before is not None and has_epic(before['bin']), 'bytes': (len(before['bin']) if before else None, len(new[n]['bin']))}
res['openings'] = {'passed': len(mega_new) == 9 and all(v['ok'] for v in op.values()), 'added': mega_new, 'removed': mega_gone, **op}

# ---------------------------------------------------------------- stream
exp_changed = {n for n in fam_p}
exp_added = set(TN) | LATE | set(mega_new)
res['stream'] = {'passed': set(changed) == exp_changed and set(added) == exp_added and set(removed) == set(mega_gone),
                 'changed': len(changed), 'added': len(added), 'removed': len(removed), 'equal': len(old.keys() & new.keys()) - len(changed),
                 'unexpected_changed': sorted(set(changed) - exp_changed), 'not_changed': sorted(exp_changed - set(changed)),
                 'unexpected_added': sorted(set(added) - exp_added), 'unexpected_removed': sorted(set(removed) - set(mega_gone))}

# ---------------------------------------------------------------- entries
ent_changed = sorted(n for n in oc.keys() & nc.keys() if oc[n]['size'] != nc[n]['size'] or body(oc, old_big, n) != body(nc, new_big, n))
ok_entry = lambda n: n.startswith(('data/static_mod', 'data/static_l_mod', 'data/maps/', 'data/stringhashes.')) or n == 'cnc3.csf'
_, l0 = parse_csf(body(oc, old_big, 'cnc3.csf')); _, l1 = parse_csf(body(nc, new_big, 'cnc3.csf'))
d0 = {k.lower(): v for k, v in l0}; d1 = {k.lower(): v for k, v in l1}
csf_diff = sorted(k for k in set(d0) | set(d1) if d0.get(k) != d1.get(k))
ckey = lambda n: '.'.join(n.rsplit('/', 1)[-1].split('.')[:3])
gone_c = {ckey(n): n for n in oc.keys() - nc.keys() if n.endswith('.cdata')}
came = [n for n in nc.keys() - oc.keys() if n.endswith('.cdata')]
pairs_ok = sum(1 for n in came if ckey(n) in gone_c and body(nc, new_big, n) == body(oc, old_big, gone_c[ckey(n)]))
other_ar = sorted(n for n in nc.keys() ^ oc.keys() if not n.endswith('.cdata'))
bad = [n for n in ent_changed if not ok_entry(n)]
res['entries'] = {'passed': not bad and not other_ar and pairs_ok == len(gone_c) == len(came) and csf_diff == ['version:format2']
                  and d1['version:format2'][0][1].strip().endswith('0.1.8'),
                  'changed': ent_changed, 'unexplained_changed': bad, 'other_added_or_removed': other_ar, 'cdata_renamed': len(came),
                  'cdata_renamed_byte_identical': pairs_ok, 'csf_labels_changed': csf_diff, 'version_label': d1['version:format2'][0][1]}
res['passed'] = all(v['passed'] for v in res.values() if isinstance(v, dict))
(F / 'reports/c40-validation.json').write_text(json.dumps(res, indent=1))
for k, v in res.items():
    if isinstance(v, dict): print(f'{k:13s}', 'PASS' if v['passed'] else 'FAIL')
print('ALL PASS' if res['passed'] else 'FAILED'); sys.exit(0 if res['passed'] else 1)
