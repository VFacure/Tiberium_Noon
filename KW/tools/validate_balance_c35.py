"""C-35 validator: the silo and Growth Accelerator balance change reached the built stream, and nothing else changed.

    python tools/validate_balance_c35.py <previous.big> <new.big>

Checks (named results in reports/balance-c35-validation.json):
  source     the three compile inputs carry the new values (tools/author_balance_c35.py) and the generated subfaction
             aliases (kw-generated/CampaignStructureAliases.xml) carry exactly their prototype's new values.
  aliases    the six subfaction aliases of the three objects exist (Steel Talons, ZOCOM, Black Hand, Marked of Kane,
             Reaper-17, Traveler-59) and each has the prototype's cost, time, cap, health and income.
  stream     against the previous build, the changed stream assets are exactly the three objects and their six aliases;
             every other asset is byte-identical; imports and relocations of the changed ones are identical.
  bytes      in each changed asset every differing byte lies inside a field encoding of this change (old value in the
             old payload, new value in the new payload): BuildCost int32, BuildTime float, MaxSimultaneousOfType byte,
             MaxHealth float, DepositAmount int32. Nothing else in the payload moved.
  strings    the built cnc3.csf carries the three new income lines and not the old ones.
  entries    the BIG entries that differ are only the gameplay stream, its low-detail alias, the CSF and mission
             files that hold a copy of a changed alias.
"""
import sys, json, struct, tempfile, hashlib, xml.etree.ElementTree as E
from pathlib import Path

sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
sys.path.insert(0, str(F / 'tools'))
from archive_utils import catalog
from stream_io import load
import author_balance_c35 as A
from build_kw_localization import parse_csf

N = 'uri:ea.com:eala:asset'; t = lambda x: '{' + N + '}' + x
ALIASES = {'GDITiberiumSilo': ['SteelTalonsTiberiumSilo', 'ZOCOMTiberiumSilo'],
           'NODTiberiumSilo': ['BlackHandTiberiumSilo', 'MarkedOfKaneTiberiumSilo'],
           'AlienSporePod': ['Reaper17GrowthStimulator', 'Traveler59SporePod']}
I32 = lambda v: struct.pack('<i', v); F32 = lambda v: struct.pack('<f', v)
ENC = {  # object -> [(field, old bytes, new bytes)]
    'silo': [('BuildCost', I32(500), I32(1000)), ('BuildTime', F32(5), F32(10)), ('MaxSimultaneousOfType', b'\x08', b'\x02'),
             ('MaxHealth', F32(3000), F32(6000)), ('DepositAmount', I32(40), I32(80))],
    'pod': [('DepositAmount', I32(80), I32(40))]}
res = {}


def check(name, ok, **info):
    res[name] = dict(passed=bool(ok), **info); print(('PASS ' if ok else 'FAIL ') + name, json.dumps(info)[:300])


def vals(e):
    g = lambda tag, attr: [x.get(attr) for x in e.iter(t(tag))]
    return {'BuildCost': e.get('BuildCost'), 'BuildTime': e.get('BuildTime'), 'MaxSimultaneousOfType': e.get('MaxSimultaneousOfType'),
            'MaxHealth': g('ActiveBody', 'MaxHealth'), 'DepositAmount': g('AutoDepositUpdate', 'DepositAmount'),
            'UpgradeBonusScalar': g('AutoDepositUpdate', 'UpgradeBonusScalar')}


def main(old, new):
    # source
    applied = A.main(False)
    ix = json.loads((B / 'inputs/tw-golden-index.json').read_text()); cv = json.loads((B / 'reports/source-conversion-map.json').read_text())
    proto = {o: vals(A.element((B / cv[ix['GameObject:' + o]['file']]).read_bytes(), o)) for o in ALIASES}
    want = {'GDITiberiumSilo': ('1000', '10', '2', ['6000'], ['80']), 'NODTiberiumSilo': ('1000', '10', '2', ['6000'], ['80']),
            'AlienSporePod': ('1500', '15', '4', ['3000'], ['40'])}
    src_ok = applied and all((p['BuildCost'], p['BuildTime'], p['MaxSimultaneousOfType'], p['MaxHealth'], p['DepositAmount']) == want[o]
                             for o, p in proto.items()) and proto['AlienSporePod']['UpgradeBonusScalar'] == ['2']
    check('source', src_ok, prototypes=proto)
    root = E.parse(B / 'source/kw-generated/CampaignStructureAliases.xml').getroot()
    found = {}
    for e in root:
        eq = [x.text for x in e.findall(t('EquivalentTo'))]
        if eq and eq[0] in ALIASES: found[e.get('id')] = (eq[0], vals(e))
    expect = {a: p for p, al in ALIASES.items() for a in al}
    check('aliases', set(found) == set(expect) and all(found[a][0] == expect[a] and found[a][1] == proto[expect[a]] for a in expect),
          aliases={a: v[0] for a, v in found.items()})
    # stream
    names = {'GameObject:' + o for o in ALIASES} | {'GameObject:' + a for a in expect}
    ro = {r['name'].replace('\\', '/'): r for r in catalog(old)}; rn = {r['name'].replace('\\', '/'): r for r in catalog(new)}
    def read(big, r):
        with open(big, 'rb') as f: f.seek(r['offset']); return f.read(r['size'])
    with tempfile.TemporaryDirectory() as tmp:
        sa = {}
        for tag, big, rows in (('old', old, ro), ('new', new, rn)):
            d = Path(tmp) / tag; d.mkdir()
            for n in ('data/static_mod.manifest', 'data/static_mod.bin', 'data/static_mod.imp', 'data/static_mod.relo'):
                (d / Path(n).name).write_bytes(read(big, rows[n]))
            sa[tag] = {a['name']: a for a in load(d / 'static_mod.manifest')[1]}
    ao, an = sa['old'], sa['new']
    sig = lambda a: (a['bin'], a['imp'], a['relo'])
    changed = sorted(n for n in ao if n in an and sig(ao[n]) != sig(an[n]))
    check('stream', set(changed) == names and set(ao) == set(an) and all(ao[n]['imp'] == an[n]['imp'] and ao[n]['relo'] == an[n]['relo'] for n in changed),
          changed=changed, equal=sum(1 for n in ao if n in an and sig(ao[n]) == sig(an[n])), added=sorted(set(an) - set(ao)), removed=sorted(set(ao) - set(an)))
    # bytes
    detail = {}; bytes_ok = True
    for n in changed:
        x, y = ao[n]['bin'], an[n]['bin']
        if len(x) != len(y): bytes_ok = False; detail[n] = 'length changed'; continue
        enc = ENC['pod' if 'SporePod' in n or 'GrowthStimulator' in n else 'silo']
        diff = {i for i in range(len(x)) if x[i] != y[i]}; covered = set(); hits = {}
        for field, ob, nb in enc:
            for off in range(0, len(x) - len(ob) + 1):
                if x[off:off + len(ob)] == ob and y[off:off + len(nb)] == nb and any(off + k in diff for k in range(len(ob))):
                    covered |= set(range(off, off + len(ob))); hits.setdefault(field, []).append(off)
        ok = diff <= covered and set(hits) == {f for f, _, _ in enc}
        bytes_ok &= ok; detail[n] = {'bytes_changed': len(diff), 'fields_at_offsets': hits, 'passed': ok}
    check('bytes', bytes_ok and bool(changed), assets=detail)
    # strings
    labels = {l.lower(): v for l, v in parse_csf(read(new, rn['lang/english/cnc3.csf'] if 'lang/english/cnc3.csf' in rn else
                                                   next(r for k, r in rn.items() if k.endswith('cnc3.csf'))))[1]}
    s = {k: labels[k.lower()][0][1] for k in ('Desc:FSC_GDITiberiumSiloIncome', 'Desc:FSC_NODTiberiumSiloIncome', 'Desc:FSC_AlienSporePodIncome')}
    check('strings', 'Generates $80 per second' in s['Desc:FSC_GDITiberiumSiloIncome'] and 'Generates $80 per second' in s['Desc:FSC_NODTiberiumSiloIncome']
          and 'Generates $40 per second ($80 with Blessing)' in s['Desc:FSC_AlienSporePodIncome'] and '$40' not in s['Desc:FSC_GDITiberiumSiloIncome'].split('Generates')[1],
          texts={k: v.split('Abilities:')[-1].strip() for k, v in s.items()})
    # entries
    diff_entries = sorted(n for n in set(ro) | set(rn) if n not in ro or n not in rn or ro[n]['size'] != rn[n]['size']
                          or hashlib.sha256(read(old, ro[n])).digest() != hashlib.sha256(read(new, rn[n])).digest())
    # Every build re-links: cdata files are named after the stream's manifest hash (renamed, same bytes), and the
    # patched mission maps and string hashes are re-emitted with a new link checksum, their assets in another order
    # and a few recorded instance hashes changed (the same pattern as noon-002 -> noon-003, which had no gameplay change
    # in them). Accepted only when every asset's payload, imports, relocations and references are identical.
    unexplained = []; relinked = []; renamed_cdata = 0
    def cdata_key(n): p = n.rsplit('/', 1)[-1].split('.'); return '.'.join(p[:3])
    gone = {cdata_key(n): n for n in diff_entries if n.endswith('.cdata') and n in ro and n not in rn}
    for n in diff_entries:
        if n.startswith('data/static_mod.') or n.startswith('data/static_l_mod.') or n.endswith('cnc3.csf'): continue
        if n.endswith('.cdata'):
            if n in rn and n not in ro and cdata_key(n) in gone and read(new, rn[n]) == read(old, ro[gone[cdata_key(n)]]): renamed_cdata += 1; continue
            if n in ro and n not in rn: continue  # paired from the added side
            unexplained.append(n); continue
        base, ext = n.rsplit('.', 1)
        if ext in ('manifest', 'bin', 'imp', 'relo') and all(base + '.' + e in ro and base + '.' + e in rn for e in ('manifest', 'bin', 'imp', 'relo')):
            if base in relinked: continue
            with tempfile.TemporaryDirectory() as tmp:
                got = []
                for tag, big, rows in (('old', old, ro), ('new', new, rn)):
                    d = Path(tmp) / tag; d.mkdir()
                    for e in ('manifest', 'bin', 'imp', 'relo'): (d / ('x.' + e)).write_bytes(read(big, rows[base + '.' + e]))
                    got.append({a['name']: (a['bin'], a['imp'], a['relo'], a['references']) for a in load(d / 'x.manifest')[1]})
            if got[0] == got[1]: relinked.append(base); continue
        unexplained.append(n)
    paired = renamed_cdata == len(gone)
    check('entries', not unexplained and paired, changed=len(diff_entries), renamed_cdata_identical=renamed_cdata,
          relinked_asset_identical=relinked, unexplained=unexplained)
    res['previous'] = str(old); res['new'] = str(new); res['passed'] = all(v['passed'] for v in res.values() if isinstance(v, dict))
    (F / 'reports/balance-c35-validation.json').write_text(json.dumps(res, indent=1))
    print('C-35 balance validation', 'PASSED' if res['passed'] else 'FAILED'); return res['passed']


if __name__ == '__main__':
    sys.exit(0 if main(Path(sys.argv[1]), Path(sys.argv[2])) else 1)
