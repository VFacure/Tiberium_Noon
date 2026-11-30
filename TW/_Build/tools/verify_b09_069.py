"""Proof for compile-112-069 (B-09): only the jump-jet fumes changed.

1. Stream: 069 has the same assets as 068 in the same order; exactly FSC_GDIZoneLancer and FSC_GDIZoneEnforcer differ.
2. Decompile-and-diff (SageRecover) of both objects, shipped 068 against 069: the only difference is the ParticleSysBone
   elements author_b09_069 adds to State_JumpJetInitiate and State_JumpJetJumping (fx, bone and order as specified, the
   attributes the Zone Trooper's own use). Everything else in each object is identical.
3. The FX are the Zone Trooper's: each particle system the units now use is one the shipped GDIZoneTrooper draw uses in the
   same jump state.
4. The bones exist in each model's skeleton.
5. Archive: only data/mod.{manifest,bin,imp,relo} and data/mod_l.manifest differ from 068; mod.str is the shipped one.
6. Hands off the Disruption Tower (owner's order): nothing named NODDisruption* differs between 068 and 069.
Writes reports/verify-b09-069.json; exit 1 on a failure.
"""
import json, re, sys
import xml.etree.ElementTree as ET
from inventory import B
from stream_io import load, key
from verify_b07_067 import decompile
import author_b09_069 as au

NS = '{uri:ea.com:eala:asset}'
checks, failed = [], []
F = ['bin', 'imp', 'relo', 'references', 'type_hash']


def chk(name, ok, detail=''):
    checks.append({'check': name, 'passed': bool(ok), 'detail': str(detail)[:3000]})
    if not ok: failed.append(name)
    print('PASS' if ok else 'FAIL', name, '' if ok else str(detail)[:900], flush=True)


def states(xml):
    """{StateName: [(bone, fx, attrs)]} of the ParticleSysBones under each named AnimationState, and the XML with them removed."""
    r = ET.fromstring(xml)
    out = {}
    for st in r.iter(NS + 'AnimationState'):
        n = st.get('StateName')
        ps = [c for c in st if c.tag == NS + 'ParticleSysBone']
        if n:  # an object can have several draws with the same state names: collect them all
            out.setdefault(n, []).extend([(p.get('BoneName'), p.get('FXParticleSystemTemplate'), tuple(sorted((k, v) for k, v in p.attrib.items()
                       if k not in ('BoneName', 'FXParticleSystemTemplate')))) for p in ps])
    return out


def only_inserted_fx(a, b):
    """True when b is a plus inserted lines only, and every inserted line belongs to a ParticleSysBone element. Returns the
    number of inserted elements."""
    import difflib
    la, lb = a.splitlines(), b.splitlines()
    ins = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        if op != 'insert':
            return None
        ins += lb[j1:j2]
    txt = '\n'.join(x.strip() for x in ins)
    elems = re.findall(r'<ParticleSysBone\n(?:\w+="[^"]*"\n)*\w+="[^"]*" />', txt)
    return len(elems) if '\n'.join(elems) == txt else None


def main():
    _, old = load(B / 'compile-112-068/release-root/data/mod.manifest')
    _, new = load(B / 'compile-112-069/release-root/data/mod.manifest')
    chk('same assets, same order', [key(a) for a in old] == [key(a) for a in new], (len(old), len(new)))
    O = {a['name']: a for a in old}; N = {a['name']: a for a in new}
    diff = sorted(n for n in O if any(O[n][f] != N[n][f] for f in F))
    chk('exactly the two units differ', diff == ['GameObject:FSC_GDIZoneEnforcer', 'GameObject:FSC_GDIZoneLancer'], diff)
    chk('Disruption Tower untouched', not [n for n in diff if 'Disruption' in n], diff)
    zt = states(decompile(O['GameObject:GDIZoneTrooper'], B / 'compile-112-068/release-root/data/mod.manifest')) \
        if 'GameObject:GDIZoneTrooper' in O else None
    if zt is None:  # the Zone Trooper is a stock object; use the B-08 decompile of the shipped stock stream
        from pathlib import Path
        import os
        p = Path(os.environ.get('TEMP', '')) / 'claude/b08/x067/GameObject/GDIZoneTrooper.xml'
        zt = states(p.read_text(encoding='utf-8')) if p.exists() else None
    report = {}
    for fn, oid, skl, thr in au.UNITS:
        n = 'GameObject:' + oid
        a = decompile(O[n], B / 'compile-112-068/release-root/data/mod.manifest')
        b = decompile(N[n], B / 'compile-112-069/release-root/data/mod.manifest')
        sa, sb = states(a), states(b)
        want = {'State_JumpJetInitiate': [(thr, f) for f in au.INITIATE],
                'State_JumpJetJumping': [(thr, f) for f in au.THRUST] + [(au.TRAIL_BONE, f) for f in au.TRAIL]}
        for st, w in want.items():
            chk(f'{oid} {st}: no FX before', sa.get(st) == [], sa.get(st))
            chk(f'{oid} {st}: the specified FX after', [(x[0], x[1]) for x in sb.get(st, [])] == w, sb.get(st))
            attrs = {x[2] for x in sb.get(st, [])}
            chk(f'{oid} {st}: Zone Trooper attributes', attrs == {(('FollowBone', 'True'), ('OnlyIfOnLand', 'False'),
                ('OnlyIfOnWater', 'False'), ('PersistID', '0'))}, attrs)
            if zt is not None:
                ztfx = {x[1] for x in zt.get(st, [])}
                chk(f'{oid} {st}: every FX is the Zone Trooper\'s in this state', {f for _, f in w} <= ztfx, ({f for _, f in w}, ztfx))
        other_a = {k: v for k, v in sa.items() if k not in want}; other_b = {k: v for k, v in sb.items() if k not in want}
        chk(f'{oid}: other states\' FX unchanged', other_a == other_b)
        k = only_inserted_fx(a, b)
        chk(f'{oid}: everything else identical (the diff is only the inserted ParticleSysBones)', k == sum(len(w) for w in want.values()), k)
        bones = (B / 'source/assets' / skl).read_text(encoding='utf-8')
        chk(f'{oid}: bones {thr}, {au.TRAIL_BONE} in {skl}', all('Pivot Name="%s"' % x in bones for x in (thr, au.TRAIL_BONE)))
        report[oid] = {st: sb.get(st) for st in want}
    chk('Zone Trooper reference draw available', zt is not None)
    rep = json.loads((B / 'reports/build-b09-069.json').read_text())
    chk('archive: only the stream and alias entries changed',
        sorted(rep['entries_changed']) == sorted(['data/mod.bin', 'data/mod.imp', 'data/mod.manifest', 'data/mod.relo', 'data/mod_l.manifest']),
        rep['entries_changed'])
    out = dict(build='compile-112-069', task='B-09', passed=not failed, checks=checks, failed=failed, fx=report)
    (B / 'reports/verify-b09-069.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print('%d/%d passed' % (len(checks) - len(failed), len(checks)))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
