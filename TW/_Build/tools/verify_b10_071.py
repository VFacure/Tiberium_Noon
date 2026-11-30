"""Proof for compile-112-071 (B-10): only the jump-jet particle emission length changed.

1. Stream: 071 has the same assets as 070 in the same order; exactly the five GDIZT jump FX templates differ (no GameObject, no
   AI, no weapon, no string asset), and nothing named NODDisruption* differs (owner's order).
2. Decompile-and-diff (SageRecover) of each template, shipped 070 against 071: the only differences are SystemLifetime (all
   five) and the BurstDelay of the three thruster systems, to exactly the values author_b10_071 specifies. Every other line is
   identical, so art, shader, size, colours, physics and per-particle lifetime are the stock ones.
3. The trail systems keep their per-frame emission (BurstDelay unchanged); the take-off systems GDIZTJumpStart* are unchanged.
4. Every unit that jumps still draws these systems by the same ids in State_JumpJetJumping (source check), and the Lancer and
   Enforcer GameObjects compile to the same assets as in 070.
5. Archive: only data/mod.bin, data/mod.manifest and data/mod_l.manifest differ from 070.
Writes reports/verify-b10-071.json; exit 1 on a failure.
"""
import difflib, json, re, sys
from inventory import B
from stream_io import load, key
from verify_b07_067 import decompile
import author_b10_071 as au

checks, failed = [], []
F = ['bin', 'imp', 'relo', 'references', 'type_hash']
PREV, NEW = B / 'compile-112-070/release-root/data/mod.manifest', B / 'compile-112-071/release-root/data/mod.manifest'


def chk(name, ok, detail=''):
    checks.append({'check': name, 'passed': bool(ok), 'detail': str(detail)[:3000]})
    if not ok: failed.append(name)
    print('PASS' if ok else 'FAIL', name, '' if ok else str(detail)[:900], flush=True)


def changed_lines(a, b):
    la, lb = a.splitlines(), b.splitlines()
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        if op != 'equal': out.append((op, la[i1:i2], lb[j1:j2]))
    return out


def main():
    _, old = load(PREV); _, new = load(NEW)
    chk('same assets, same order', [key(a) for a in old] == [key(a) for a in new], (len(old), len(new)))
    O = {a['name']: a for a in old}; N = {a['name']: a for a in new}
    diff = sorted(n for n in O if any(O[n][f] != N[n][f] for f in F))
    want = sorted('FXParticleSystemTemplate:' + i for i in au.IDS)
    chk('exactly the five jump FX templates differ', diff == want, diff)
    chk('no GameObject, weapon, string or AI asset differs', not [n for n in diff if not n.startswith('FXParticleSystemTemplate:')], diff)
    chk('Disruption Tower untouched', not [n for n in diff if 'Disruption' in n], diff)
    report = {}
    for i in au.IDS:
        n = 'FXParticleSystemTemplate:' + i
        a = decompile(O[n], PREV); b = decompile(N[n], NEW)
        d = changed_lines(a, b)
        life = (au.TRAIL_LIFE if i in au.TRAIL else au.THRUST_LIFE)
        was = re.search(r'SystemLifetime="\d+"', a).group(0)
        ok_life = any([l.strip() for l in x[1]] == [was] and [l.strip() for l in x[2]] == ['SystemLifetime="%d"' % life] for x in d)
        exp_lines = 1 if i in au.TRAIL else 3
        chk(f'{i}: SystemLifetime now {life}', 'SystemLifetime="%d"' % life in b and ok_life, d)
        if i not in au.TRAIL:
            chk(f'{i}: BurstDelay now {au.THRUST_BURST_DELAY}', re.search(r'<BurstDelay\s+Type="CONSTANT"\s+Low="%d"\s+High="%d"' % ((au.THRUST_BURST_DELAY,) * 2), b) is not None)
        else:
            chk(f'{i}: BurstDelay unchanged', re.search(r'<BurstDelay[^>]*>', a).group(0) == re.search(r'<BurstDelay[^>]*>', b).group(0))
        chk(f'{i}: only the intended lines changed ({exp_lines})', sum(len(x[2]) for x in d) == exp_lines and all(x[0] == 'replace' for x in d), d)
        report[i] = [(x[1], x[2]) for x in d]
    for i in ('GDIZTJumpStartDist', 'GDIZTJumpStartFire', 'GDIZTLandDust'):
        n = 'FXParticleSystemTemplate:' + i
        chk(f'{i} unchanged', all(O[n][f] == N[n][f] for f in F))
    for oid in ('FSC_GDIZoneLancer', 'FSC_GDIZoneEnforcer', 'GDIZoneTrooper', 'GDIZoneDefender'):
        n = 'GameObject:' + oid
        if n in O: chk(f'{oid} unchanged', all(O[n][f] == N[n][f] for f in F))
    for fn in ('GameObject_GDIZoneTrooper.xml', 'GameObject_GDIZoneDefender.xml', 'GameObject_GDIZoneLancer.xml', 'GameObject_GDIZoneEnforcer.xml'):
        t = (B / 'source/assets' / fn).read_text(encoding='utf-8')
        k = t.index('StateName="State_JumpJetJumping"'); e = t.index('</AnimationState>', k)
        chk(f'{fn}: State_JumpJetJumping still draws the trail FX by id', all(x in t[k:e] for x in au.TRAIL))
    rep = json.loads((B / 'reports/build-b10-071.json').read_text())
    chk('archive: only the stream and alias entries changed',
        sorted(rep['entries_changed']) == sorted(['data/mod.bin', 'data/mod.manifest', 'data/mod_l.manifest']), rep['entries_changed'])
    out = dict(build='compile-112-071', task='B-10', passed=not failed, checks=checks, failed=failed, fx=report)
    (B / 'reports/verify-b10-071.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print('%d/%d passed' % (len(checks) - len(failed), len(checks)))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
