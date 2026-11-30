"""C-42 validator: the skirmish crash fix (docs/CRASH_C42.md).

    python tools/validate_c42.py <previous.big> <new.big>    full check, writes reports/c42-validation.json
    python tools/validate_c42.py --single <build.big>         regression check on one build (exit 1 if it carries the fault)

The fault (C-39, 0.1.7 and 0.1.8): 19 compiled objects (Hand of Nod, its PVE copy, Secret Shrine, the four Black Hand /
Marked of Kane aliases, the six deployed crawlers and their six AI copies) had their research queue typed INVALID (-1).
The KW AI orders every unit into the factory's default queue, the lowest Type in the object's queue map, which was then
that research queue. Stock KW never has an INVALID queue next to a typed queue.

Checks (named results):
  default_queue  (also --single) in each of the 19 compiled objects the research queue's Type field reads 5 (UPGRADE),
                 not -1 (INVALID). Fails on compile-noon-009 / -010, passes on the fixed build.
  source         no GameObject in the compile inputs (_Build/source) has an INVALID production queue next to a typed one
                 (the stock invariant, over every object, not only the 19).
  ai_refs        the C-40 AI data (kw-generated/SubfactionAI.xml) names only objects and states that exist in the new build
                 or in stock KW; UnitOverride shares per strategy sum to at most 100 %; the only negative shares are the
                 three C-40 builder epics (-1 % = excluded until the TN_*LateEpic state, docs/AI_PERSONALITIES.md).
  diff           (two builds) the 19 objects differ from the previous build by that one 32-bit field, -1 -> 5, and nothing else
                 in them; no other stream asset changed, none added or removed.
  entries        (two builds) only the gameplay stream, its low-detail alias, the CSF version label, re-linked mission files,
                 the string-hash table and byte-identical renamed cdata files differ.
"""
import sys, json, struct, tempfile, re, collections, os
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; sys.path.insert(0, str(F / 'tools'))
from archive_utils import catalog
from stream_io import load
from build_kw_localization import parse_csf
from manifest import read_manifest

C39 = json.loads((F / 'reports/c39-validation.json').read_text())['research']
OBJECTS = {k: v['field']['offset'] for k, v in C39.items() if isinstance(v, dict) and v.get('field')}
assert len(OBJECTS) == 19, len(OBJECTS)
EPICS = {'FSC_GDIArcus', 'FSC_NODMontauk', 'AlienConquerorBattleship'}


def body(cat, big, n):
    r = cat[n]
    with big.open('rb') as f: f.seek(r['offset']); return f.read(r['size'])


def open_big(big):
    cat = {r['name'].replace(chr(92), '/'): r for r in catalog(big)}
    tmp = Path(tempfile.mkdtemp())
    for ext in ('manifest', 'bin', 'imp', 'relo'): (tmp / ('static_mod.' + ext)).write_bytes(body(cat, big, 'data/static_mod.' + ext))
    h, aa = load(tmp / 'static_mod.manifest')
    return cat, {a['name']: a for a in aa}


CTX_PATH = F / 'reports/c42-fieldctx.json'   # the bytes around the research-queue Type field of each object, from a passing build
CTX = json.loads(CTX_PATH.read_text()) if CTX_PATH.exists() else {}
N_CTX = 24


def _hits(b, pre, post):
    i = b.find(pre)
    while i != -1:
        if b[i + len(pre) + 4:i + len(pre) + 4 + len(post)] == post: yield i + len(pre)
        i = b.find(pre, i + 1)


def field_value(n, b):
    """The research queue's Type of one compiled object. Later builds insert modules into some of these objects (C-46), which moves the
    field, so it is found by the bytes around it (unique in the object); the fixed offset of the first measurement is the fallback."""
    c = CTX.get(n)
    if c:
        pre, post = bytes.fromhex(c['pre']), bytes.fromhex(c['post']); at = list(_hits(b, pre, post))
        if len(at) == 1: return struct.unpack_from('<i', b, at[0])[0]
    return struct.unpack_from('<i', b, OBJECTS[n])[0]


def default_queue(stream):
    rows = {}
    for n in OBJECTS:
        v = field_value(n, stream[n]['bin']) if n in stream else None
        rows[n] = {'research_queue_type': v, 'ok': v == 5}
    return {'passed': all(r['ok'] for r in rows.values()), **rows}


if sys.argv[1] == '--make-ctx':   # python tools/validate_c42.py --make-ctx <passing build.big>: record the bytes around the field
    _, st = open_big(Path(sys.argv[2])); out = {}
    for n, off in OBJECTS.items():
        b = st[n]['bin']; assert struct.unpack_from('<i', b, off)[0] == 5, (n, 'not a passing build')
        for k in range(N_CTX, 1200, 8):   # the smallest window around the field that is unique in the object
            pre, post = b[max(0, off - k):off], b[off + 4:off + 4 + k]
            if len([1 for i in _hits(b, pre, post)]) == 1: break
        else: raise SystemExit('no unique context for ' + n)
        out[n] = {'pre': pre.hex(), 'post': post.hex()}
    CTX_PATH.write_text(json.dumps(out, indent=1)); print('wrote', CTX_PATH, len(out), 'objects'); sys.exit(0)


if sys.argv[1] == '--single':
    big = Path(sys.argv[2]); _, st = open_big(big); r = default_queue(st)
    bad = sorted(n for n, v in r.items() if isinstance(v, dict) and not v['ok'])
    print(big.name, 'default_queue', 'PASS' if r['passed'] else 'FAIL (%d objects with the research queue typed INVALID: %s ...)' % (len(bad), ', '.join(b.split(':')[1] for b in bad[:3])))
    sys.exit(0 if r['passed'] else 1)

old_big, new_big = Path(sys.argv[1]), Path(sys.argv[2])
oc, old = open_big(old_big); nc, new = open_big(new_big)
res = {'builds': {'previous': old_big.name, 'new': new_big.name}}
res['default_queue'] = default_queue(new)
res['default_queue_previous'] = {'passed': not default_queue(old)['passed'], 'note': 'the previous build must FAIL default_queue'}

# ---------------------------------------------------------------- source (every object)
RANK = {'INVALID': -1, 'MAIN_STRUCTURE': 0, 'OTHER_STRUCTURE': 1, 'INFANTRY': 2, 'VEHICLE': 3, 'AIRCRAFT': 4, 'UPGRADE': 5}
mixed = []; scanned = 0
for d in ('kw-converted', 'kw-generated', 'kw-native', '.'):
    for f in sorted(os.listdir(B / 'source' / d)):
        if not f.endswith('.xml'): continue
        s = (B / 'source' / d / f).read_text(encoding='utf-8', errors='replace')
        if '<ProductionUpdate' not in s: continue
        for m in re.finditer(r'<GameObject\b[^>]*\bid="([^"]+)"(.*?)</GameObject>', s, re.S):
            ts = [(re.search(r'\sType="([^"]*)"', t) or [None, 'INVALID'])[1] for t in re.findall(r'<ProductionUpdate\b[^>]*>', m.group(2))]
            if not ts: continue
            scanned += 1
            if 'INVALID' in ts and any(t != 'INVALID' for t in ts): mixed.append({'object': m.group(1), 'file': d + '/' + f, 'queues': ts})
res['source'] = {'passed': not mixed, 'objects_with_queues_scanned': scanned, 'mixed_invalid_and_typed': mixed}

# ---------------------------------------------------------------- ai_refs
names = set(new)
for p in sorted((B / 'reference/KW').glob('*.manifest')):
    for a in read_manifest(p)[1]: names.add(a['name'])
s = (B / 'source/kw-generated/SubfactionAI.xml').read_text(encoding='utf-8')
issues = collections.defaultdict(list)
for u in sorted(set(re.findall(r'<UnitOverride UnitName="([^"]+)"', s))):
    if 'GameObject:' + u not in names: issues['unit_override_missing_object'].append(u)
for m in re.finditer(r'<UnitOverride UnitName="([^"]+)" Percentage="([^"]+)"', s):
    if float(m.group(2).rstrip('%')) <= 0 and m.group(1) not in EPICS: issues['unexpected_nonpositive_share'].append(m.group(1))
sums = []
for m in re.finditer(r'<(UnitBuilderUnitChoiceStrategy\w*)\b[^>]*>(.*?)</\1>', s, re.S):
    tot = sum(max(0.0, float(x.rstrip('%'))) for x in re.findall(r'Percentage="([^"]+)"', m.group(2))); sums.append(tot)
    if tot > 100.001: issues['override_sum_over_100'].append(round(tot, 3))
for st in re.findall(r'<States>([^<]+)</States>', s):
    for x in st.split():
        if 'AIStrategicStateDefinition:' + x not in names: issues['state_missing'].append(x)
for t in set(re.findall(r'<CreateUnits[^>]*UnitName="([^"]+)"', s)):
    if 'GameObject:' + t not in names: issues['create_units_missing'].append(t)
res['ai_refs'] = {'passed': not issues, 'unit_overrides': len(re.findall(r'<UnitOverride ', s)),
                  'strategies': len(sums), 'max_share_sum': round(max(sums), 3) if sums else None, 'issues': dict(issues)}

# ---------------------------------------------------------------- diff
changed = sorted(n for n in old.keys() & new.keys() if any(old[n][k] != new[n][k] for k in ('bin', 'imp', 'relo')) or old[n]['references'] != new[n]['references'])
added = sorted(new.keys() - old.keys()); removed = sorted(old.keys() - new.keys())
per = {}
for n, off in OBJECTS.items():
    a, b = old[n]['bin'], new[n]['bin']
    dif = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]
    same_rest = len(a) == len(b) and old[n]['imp'] == new[n]['imp'] and old[n]['relo'] == new[n]['relo'] and old[n]['references'] == new[n]['references']
    per[n] = {'ok': same_rest and bool(dif) and min(dif) >= off and max(dif) < off + 4
              and struct.unpack_from('<i', a, off)[0] == -1 and struct.unpack_from('<i', b, off)[0] == 5, 'bytes_differing': len(dif)}
res['diff'] = {'passed': all(v['ok'] for v in per.values()) and set(changed) == set(OBJECTS) and not added and not removed,
               'changed': len(changed), 'added': added, 'removed': removed, 'equal': len(old.keys() & new.keys()) - len(changed),
               'unexpected_changed': sorted(set(changed) - set(OBJECTS)), 'not_changed': sorted(set(OBJECTS) - set(changed)), **per}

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
                  and d1['version:format2'][0][1].strip().endswith('0.1.9'),
                  'changed': ent_changed, 'unexplained_changed': bad, 'other_added_or_removed': other_ar, 'cdata_renamed': len(came),
                  'cdata_renamed_byte_identical': pairs_ok, 'csf_labels_changed': csf_diff, 'version_label': d1['version:format2'][0][1]}
res['passed'] = all(v['passed'] for v in res.values() if isinstance(v, dict) and 'passed' in v)
(F / 'reports/c42-validation.json').write_text(json.dumps(res, indent=1))
for k, v in res.items():
    if isinstance(v, dict) and 'passed' in v: print(f'{k:22s}', 'PASS' if v['passed'] else 'FAIL')
print('ALL PASS' if res['passed'] else 'FAILED'); sys.exit(0 if res['passed'] else 1)
