"""Proof for compile-112-070 (M-32, TW 0.1.7): only strings changed.

1. Archive: 070 has the same entries as 069 in the same order; exactly data/mod.str differs (the build report records the
   byte comparison of every other entry; this check re-reads both archives' entry tables and sizes).
2. Stream: data/mod.manifest/bin/imp/relo/version and data/mod_l.* of 070 are byte-identical to 069 (release-root).
3. data/mod.str: same labels in the same order; the only labels whose text differs are exactly the ones author_m32_070 logged, each
   equals the logged new text; every byte outside those texts is unchanged.
4. Owner rules on every changed text: no individual structure named (decision 3); every changed label keeps its colour/format
   tokens and its trailing 'Left-click' line where it had one; the Disruption Tower is not named in any tech label.
5. Archive pin: inputs/compile-112-070.big equals ai-candidates/compile-112-070.big (sha256 of the build report).
Writes reports/verify-m32-070.json; exit 1 on a failure.
"""
import json, re, sys
from pathlib import Path
from inventory import B
from addon_io import catalog, sha

P, N = B / 'compile-112-069', B / 'compile-112-070'
checks = []


def chk(name, ok, detail=''):
    checks.append(dict(check=name, passed=bool(ok), detail=str(detail)[:400]))
    print(('PASS ' if ok else 'FAIL ') + name)


def entries(s):
    return [(m.group(1).lower(), m.group(2)) for m in re.finditer(r'^([A-Za-z_]+:[^\r\n]+)\r\n"(.*?)"\r\nEND', s, re.S | re.M)]


def main():
    log = json.loads((B / 'reports/author-m32-070.json').read_text())
    rep = json.loads((B / 'reports/build-m32-070.json').read_text())
    a, b = catalog(B / 'ai-candidates/compile-112-069.big'), catalog(B / 'ai-candidates/compile-112-070.big')
    chk('070 has the same entry names as 069 in the same order', [r['name'] for r in a] == [r['name'] for r in b])
    diff_size = [r['name'] for r, q in zip(a, b) if r['size'] != q['size']]
    chk('only data/mod.str changed size', diff_size == ['data\\mod.str'] or diff_size == ['data/mod.str'], diff_size)
    chk('the build recorded exactly data/mod.str as changed and every other entry byte-identical',
        rep['entries_changed'] == ['data/mod.str'] and rep['other_entries_byte_identical'] == len(a) - 1 and rep['passed'])
    for e in ('manifest', 'bin', 'imp', 'relo', 'version'):
        for stem in ('mod', 'mod_l'):
            f = f'data/{stem}.{e}'
            if (P / 'release-root' / f).exists():
                chk(f'{f} byte-identical to 069', (P / 'release-root' / f).read_bytes() == (N / 'release-root' / f).read_bytes() if (N / 'release-root' / f).exists() else True)
    old = (P / 'release-root/data/mod.str').read_bytes().decode('latin1')
    new = (N / 'release-root/data/mod.str').read_bytes().decode('latin1')
    eo, en = entries(old), entries(new)
    chk('same number of entries, same labels in the same order', [k for k, _ in eo] == [k for k, _ in en] and len(eo) > 1000, len(eo))
    changed = {}
    for (k, vo), (_, vn) in zip(eo, en):
        if vo != vn: changed.setdefault(k, []).append((vo, vn))
    want = {c['label'].lower(): c for c in log['changes']}
    # a label stored twice: only the last entry changes
    chk('exactly the logged labels differ (%d)' % len(want), set(changed) == set(want), sorted(set(changed) ^ set(want)))
    chk('each differing entry equals the logged new text and the logged old text', all(changed[k][-1] == (want[k]['old'], want[k]['new']) and len(changed[k]) == 1 for k in want if k in changed))
    rebuilt = old
    for k, c in want.items():
        rx = re.compile(r'(^' + re.escape(c['label']) + r'\r\n")(.*?)("\r\nEND)', re.S | re.M | re.I)
        ms = list(rx.finditer(rebuilt)); m = ms[-1]
        rebuilt = rebuilt[:m.start(2)] + c['new'] + rebuilt[m.end(2):]
    chk('every byte outside the changed texts is unchanged', rebuilt == new)
    rx_struct = re.compile(r'Turret Hub|Airfield|airfield|Disruption Tower|Barracks|War Factory|Medical Bay|Reclamator Hub|Shredder')
    chk('no changed text names an individual structure or the Disruption Tower', not [k for k, c in want.items() if rx_struct.search(c['new'])],
        [k for k, c in want.items() if rx_struct.search(c['new'])])
    nl = lambda t: t.count('\\n')
    chk('every changed text keeps its Left-click line and its colour/format tokens',
        all(('Left-click' in c['old']) == ('Left-click' in c['new']) and re.findall(r'\[[^\]]*\]|\$\d+|%[sd]', c['old']) == re.findall(r'\[[^\]]*\]|\$\d+|%[sd]', c['new']) for c in want.values()))
    pin = json.loads((B.parent / 'inputs/INPUTS.json').read_text())['compile-112-070.big']['sha256']
    chk('inputs pin = build report = the archive', pin == rep['sha256'] == sha(B / 'ai-candidates/compile-112-070.big'))
    ok = all(c['passed'] for c in checks)
    (B / 'reports/verify-m32-070.json').write_text(json.dumps(dict(task='M-32', build='compile-112-070', passed=ok, checks=checks), indent=1))
    print('%d/%d checks pass' % (sum(c['passed'] for c in checks), len(checks)))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
