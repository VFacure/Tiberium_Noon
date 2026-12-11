"""Proof of compile-112-079 (Zone Defender gate): the changed unit, decompiled from the 079 stream, is exactly the author's edit
applied to the same unit decompiled from the shipped 078 stream; its gate equals the Zone Lancer's and Zone Enforcer's; nothing
else in the stream changed.

    python verify_zd_079.py        writes reports/verify-zd-079.json
"""
import json, sys
from inventory import B
from stream_io import load, key
from verify_b07_067 import decompile
import author_zd_079 as A

NEW = B / 'compile-112-079/release-root/data/mod.manifest'
OLD = B / 'compile-112-078/release-root/data/mod.manifest'
F = ['bin', 'imp', 'relo', 'references', 'type_hash']


def main():
    _, old = load(OLD); _, new = load(NEW)
    O = {a['name']: a for a in old}; N = {a['name']: a for a in new}
    checks = []
    def chk(ok, what):
        checks.append(dict(passed=bool(ok), check=what)); print('PASS' if ok else 'FAIL', what)
    chk(set(O) == set(N), 'the same assets as the 078 stream (none added or removed)')
    changed = sorted(n for n in N if any(N[n][f] != O[n][f] for f in F))
    chk(changed == sorted('GameObject:' + u for u in A.UNITS), f'exactly the Zone Defender changed ({len(changed)} asset)')
    for u in A.UNITS:
        n = 'GameObject:' + u
        expect, _ = A.edit(u, decompile(O[n], OLD))
        got = decompile(N[n], NEW)
        chk(got == expect, f'{u}: the 079 unit is the 078 unit with only its gate edited')
    gates = {p: A.gate(decompile(N['GameObject:' + p], NEW)) for p in (A.UNIT,) + A.PEERS}
    chk(len(set(map(str, gates.values()))) == 1 and gates[A.UNIT] == ([], [A.NEW_GATE]),
        f'the Zone Defender, Zone Lancer and Zone Enforcer need the same thing: {gates[A.UNIT]}')
    passed = all(c['passed'] for c in checks)
    (B / 'reports/verify-zd-079.json').write_text(json.dumps(dict(passed=passed, checks=checks), indent=1))
    print(f'{sum(c["passed"] for c in checks)}/{len(checks)} checks; {"ALL PASSED" if passed else "FAILED"}')
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())
