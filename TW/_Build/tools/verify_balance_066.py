"""Proof for compile-112-066 (B-05): only the silo, Growth Accelerator (AlienSporePod) values and their three strings changed.

1. Stream: the 066 and 065 data streams hold the same assets in the same order; exactly the three GameObjects differ, and their
   binaries differ only at the patched fields (imp, relo, references and ids identical); every other asset is identical.
2. Decompile: the project's SageRecover decompiles the shipped 065 and 066 objects; the XML diff is exactly the listed attributes.
3. Strings: data/mod.str differs only in the three income descriptions, by exactly the number change.
4. Archive: every entry except data/mod.* and data/mod_l.* is byte-identical to 065 (build-balance-066.json).
Writes reports/verify-balance-066.json; exit 1 on a failure.
"""
import difflib, glob, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
from inventory import B
from stream_io import load, write, key

R = B / 'tools/runner'
TW = B.parent
sys.path.insert(0, str(TW.parent / '_shared'))
from asset_paths import ASSETS_ROOT  # noqa: E402
REFS = sorted(glob.glob(str(Path(ASSETS_ROOT) / 'resonance-unpacked/Unpack/references/TW/*.manifest')))
checks, failed = [], []


def chk(name, ok, detail=''):
    checks.append({'check': name, 'passed': bool(ok), 'detail': str(detail)[:2000]})
    if not ok: failed.append(name)
    print('PASS' if ok else 'FAIL', name, '' if ok else str(detail)[:500], flush=True)


def decompile(asset):
    d = tempfile.mkdtemp(prefix='b066_')
    try:
        os.makedirs(d + '/mini'); os.makedirs(d + '/xml')
        write(d + '/mini/mod.manifest', [asset])
        n = asset['name']
        (Path(d) / 'in.tsv').write_text(f"{n}\t{n.replace(':', '/')}.xml\n")
        args = [str(R / 'SageRecover.exe'), str(R / 'Games/Tiberium Wars.xml')] + [d + '/mini/mod.' + e for e in ('manifest', 'bin', 'imp', 'relo')] + [d + '/in.tsv', d + '/xml'] + REFS
        subprocess.run(args, capture_output=True, text=True, cwd=str(R), check=True)
        z = zipfile.ZipFile(d + '/xml.zip')
        return z.read(z.namelist()[0]).decode('utf-8', 'replace').replace('\r\n', '\n')
    finally:
        shutil.rmtree(d, ignore_errors=True)


def norm(t):
    return [re.sub(r'\s+', ' ', l).strip() for l in t.splitlines() if l.strip()]


EXPECT = {
    'GameObject:GDITiberiumSilo': {'BuildCost="500"': 'BuildCost="1000"', 'BuildTime="5"': 'BuildTime="10"', 'MaxSimultaneousOfType="8"': 'MaxSimultaneousOfType="2"',
                                   'MaxHealth="3000"': 'MaxHealth="6000"', 'DepositAmount="40"': 'DepositAmount="80"'},
    'GameObject:NODTiberiumSilo': {'BuildCost="500"': 'BuildCost="1000"', 'BuildTime="5"': 'BuildTime="10"', 'MaxSimultaneousOfType="8"': 'MaxSimultaneousOfType="2"',
                                   'MaxHealth="3000"': 'MaxHealth="6000"', 'DepositAmount="40"': 'DepositAmount="80"'},
    'GameObject:AlienSporePod': {'DepositAmount="80"': 'DepositAmount="40"'},
}
STR = {'Desc:FSC_GDITiberiumSiloIncome': ('$40 per second', '$80 per second'), 'Desc:FSC_NODTiberiumSiloIncome': ('$40 per second', '$80 per second'),
       'Desc:FSC_AlienSporePodIncome': ('$80 per second ($160 with Blessing)', '$40 per second ($80 with Blessing)')}


def main():
    new_p, old_p = B / 'compile-112-066/release-root/data/mod.manifest', B / 'compile-112-065/release-root/data/mod.manifest'
    _, new = load(new_p); _, old = load(old_p)
    chk('same asset count and order in the 065 and 066 streams', [key(a) for a in new] == [key(a) for a in old], (len(new), len(old)))
    diff_assets = [a['name'] for a, o in zip(new, old) if any(a[f] != o[f] for f in ('bin', 'imp', 'relo', 'references', 'type_hash', 'instance_hash', 'instance_id', 'type_id'))]
    chk('exactly the three GameObjects differ', sorted(diff_assets) == sorted(EXPECT), diff_assets)
    ok = True
    for a, o in zip(new, old):
        if a['name'] in EXPECT:
            ok &= all(a[f] == o[f] for f in ('imp', 'relo', 'references', 'type_hash', 'instance_hash')) and len(a['bin']) == len(o['bin'])
    chk('the three assets keep imp, relo, references, ids and size; only value bytes changed', ok)
    for name, ex in EXPECT.items():
        ao = next(a for a in old if a['name'] == name); an = next(a for a in new if a['name'] == name)
        xo, xn = norm(decompile(ao)), norm(decompile(an))
        d = [l for l in difflib.unified_diff(xo, xn, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        minus = sorted(l[1:].strip() for l in d if l[0] == '-'); plus = sorted(l[1:].strip() for l in d if l[0] == '+')
        want_minus = sorted(ex); want_plus = sorted(ex.values())
        # attribute lines may carry the closing '/>' or '>' of their tag: compare on the attribute token
        tok = lambda L: sorted(re.sub(r'\s*/?>$', '', x) for x in L)
        chk(f'decompiled {name}: the XML differs from 065 only by {len(ex)} attribute(s): ' + ', '.join(f'{k} -> {v}' for k, v in ex.items()),
            tok(minus) == tok(want_minus) and tok(plus) == tok(want_plus), {'minus': minus, 'plus': plus})
    # strings
    def entries(p):
        t = Path(p).read_bytes().decode('latin1')
        return {m.group(1): m.group(2) for m in re.finditer(r'(?m)^([A-Za-z0-9_]+:[A-Za-z0-9_]+)\r?\n"((?:[^"]|"")*)"', t)}
    so, sn = entries(B / 'compile-112-065/release-root/data/mod.str'), entries(B / 'compile-112-066/release-root/data/mod.str')
    ch = sorted(k for k in so if so[k] != sn.get(k))
    chk('data/mod.str: same keys, exactly the three income descriptions differ', set(so) == set(sn) and ch == sorted(STR), ch)
    chk('each description differs only by its number text',
        all(sn[k] == so[k].replace(a, b) and so[k].count(a) == 1 for k, (a, b) in STR.items()))
    # archive
    rep = json.loads((B / 'reports/build-balance-066.json').read_text())
    chk('archive: only data/mod.* and data/mod_l.* entries differ from 065', all(e.startswith(('data/mod.', 'data/mod_l.')) for e in rep['entries_changed']) and rep['other_entries_byte_identical'] == rep['entries'] - len(rep['entries_changed']))
    out = {'build': 'compile-112-066', 'passed': not failed, 'failed': failed, 'checks': checks}
    (B / 'reports/verify-balance-066.json').write_text(json.dumps(out, indent=1))
    print(len(checks), 'checks;', 'ALL PASSED' if not failed else f'FAILED: {failed}')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
