"""compile-112-069: B-09 (TW 0.1.6). The Zone Trooper jump-jet fumes on the Zone Lancer and the Zone Enforcer.

Source edit: author_b09_069.py (log in reports/author-b09-069.txt). This tool turns the compile into the shipped stream:

  compile-112-069/mod_crawler.manifest          new compile of _Build/source (B-09 edit)
  compile-112-069-control/mod_crawler.manifest  control compile of the same source before the edit (asset-for-asset equal to
                                                compile-112-068)

Stream: incremental merge into the shipped 068 stream (the 058 rule). The two CHANGED assets replace their shipped copies in
place; the control copy of each must equal the shipped 068 copy. No asset is added or removed.
Text and scripts: unchanged (data/mod.str already lists Jump Jets for both units since B-08).
Archive: compile-112-068.big with data/mod.* and data/mod_l.* replaced (mod.str and mod.version copied unchanged); every
other entry byte-identical. Writes reports/build-b09-069.json.
"""
import datetime, hashlib, json, shutil, struct
from inventory import B, R, read_manifest
from stream_io import load, write, key
from build_lod_alias_112_055 import build_alias
from addon_io import catalog, sha

BUILD, PREV = 'compile-112-069', 'compile-112-068'
D, P = B / BUILD, B / PREV
ROOT = D / 'release-root'
F = ['bin', 'imp', 'relo', 'references', 'type_hash']
same = lambda a, b: all(a[f] == b[f] for f in F)
CHANGED = ['GameObject:FSC_GDIZoneEnforcer', 'GameObject:FSC_GDIZoneLancer']


def main():
    bh, base = load(B / 'baseline/data/mod.manifest')
    _, dep = load(P / 'release-root/data/mod.manifest')
    dm = {key(a): a for a in dep}
    _, new = load(D / 'mod_crawler.manifest'); _, ctl = load(B / (BUILD + '-control/mod_crawler.manifest'))
    N = {a['name']: a for a in new if a['bin']}; C = {a['name']: a for a in ctl if a['bin']}
    assert set(C) == set(N), set(C) ^ set(N)
    ch = sorted(n for n in C if not same(N[n], C[n]))
    assert ch == CHANGED, ch
    for n in ch:
        assert key(C[n]) == key(N[n]) and key(C[n]) in dm, n
        assert same(C[n], dm[key(C[n])]), ('drift: shipped 068 differs from the control compile', n)
    result = {key(a): a for a in dep}
    for n in ch: result[key(N[n])] = N[n]
    ordered = [result[key(a)] for a in dep]
    known = {key(a) for a in ordered}
    for mp in (R / 'references/TW').glob('*.manifest'): known.update(key(a) for a in read_manifest(mp)[1])
    known.update(key(a) for a in base)
    missing = [(n, f'{t:08x}:{i:08x}') for n in ch for t, i in N[n]['references'] if f'{t:08x}:{i:08x}' not in known]
    assert not missing, missing
    U = lambda b, p: struct.unpack_from('<I', b, p)[0]
    def offs(blob):
        if not blob: return []
        v = list(struct.unpack('<' + 'I' * (len(blob) // 4), blob)); assert v.pop() == 0xffffffff; return v
    for n in ch:
        a = N[n]
        for p in offs(a['relo']): assert p + 4 <= len(a['bin']) and 0 < U(a['bin'], p) <= len(a['bin']), (n, 'relo')
        for p in offs(a['imp']): assert p + 4 <= len(a['bin']) and U(a['bin'], p) < len(a['references']), (n, 'imp')
    if ROOT.exists(): shutil.rmtree(ROOT)
    out = ROOT / 'data/mod.manifest'; out.parent.mkdir(parents=True)
    write(out, ordered, inherited_header=bh)
    _, chk = load(out); cm = {key(a): a for a in chk}
    tk = {key(N[n]) for n in ch}
    untouched = sum(1 for a in dep if key(a) not in tk and all(a[f] == cm[key(a)][f] for f in F + ['instance_hash']))
    assert untouched == len(dep) - len(ch), untouched
    assert all(same(cm[key(N[n])], N[n]) for n in ch) and len(chk) == len(dep)
    for e in ('version', 'str'):
        shutil.copy2(P / ('release-root/data/mod.' + e), ROOT / ('data/mod.' + e))
    h, n_alias = build_alias(out, ROOT / 'data/mod_l.manifest')
    root_big = B / 'ai-candidates' / (PREV + '.big')
    pinned = json.loads((B.parent / 'inputs/INPUTS.json').read_text())[PREV + '.big']['sha256']
    assert sha(root_big) == pinned, 'the 068 archive is not the pinned input'
    rows = catalog(root_big); names = [r['name'] for r in rows]
    kf = lambda nm: nm.replace(chr(92), '/')
    REPL = [f'data/mod.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version', 'str')] + [f'data/mod_l.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version')]
    new_data = {n: (ROOT / n).read_bytes() for n in REPL}
    with root_big.open('rb') as f:  # mod.str and mod.version must be the shipped bytes
        byname = {kf(r['name']): r for r in rows}
        for n in ('data/mod.str', 'data/mod.version'):
            r = byname[n]; f.seek(r['offset']); assert f.read(r['size']) == new_data[n], n
    dest = B / 'ai-candidates' / (BUILD + '.big'); pending = dest.with_suffix('.big.pending')
    if dest.exists(): dest.unlink()
    for n in REPL: assert [kf(x) for x in names].count(n) == 1, n
    enc = [n.replace('/', chr(92)).encode('ascii') + b'\0' for n in names]
    start = 16 + sum(8 + len(e) for e in enc)
    sizes = [len(new_data[kf(r['name'])]) if kf(r['name']) in new_data else r['size'] for r in rows]
    order = sorted(range(len(rows)), key=lambda i: rows[i]['offset'])
    offs_ = {}; cur = start
    for i in order: offs_[i] = cur; cur += sizes[i]
    total = cur; assert total < 2 ** 32
    with root_big.open('rb') as src, pending.open('wb') as o:
        o.write(b'BIG4' + struct.pack('<I', total) + struct.pack('>II', len(rows), start))
        for i, e in enumerate(enc): o.write(struct.pack('>II', offs_[i], sizes[i]) + e)
        assert o.tell() == start
        for i in order:
            r = rows[i]; k = kf(r['name'])
            if k in new_data: o.write(new_data[k]); continue
            src.seek(r['offset']); left = r['size']
            while left:
                b = src.read(min(left, 8 << 20)); assert b; o.write(b); left -= len(b)
        assert o.tell() == total
    new_rows = catalog(pending); assert [r['name'] for r in new_rows] == names
    changed = []
    with root_big.open('rb') as a, pending.open('rb') as b:
        for ro, rn in zip(rows, new_rows):
            k = kf(ro['name'])
            b.seek(rn['offset']); a.seek(ro['offset'])
            if k in new_data:
                assert b.read(rn['size']) == new_data[k]
                if rn['size'] != ro['size'] or a.read(ro['size']) != new_data[k]: changed.append(k)
                continue
            assert ro['size'] == rn['size'], ro['name']
            ha = hashlib.sha256(); hb = hashlib.sha256(); left = ro['size']
            while left:
                x = a.read(min(left, 8 << 20)); y = b.read(len(x)); ha.update(x); hb.update(y); left -= len(x)
            assert ha.digest() == hb.digest(), ro['name']
    pending.replace(dest)
    rep = dict(build=BUILD, task='B-09', method='incremental merge into the shipped 068 stream (new vs control compile, control equal to '
               'shipped); the two changed assets replace their shipped copies; alias regenerated; text and scripts unchanged',
               changed_assets=ch, assets_total=len(ordered), untouched_assets_byte_identical=untouched, alias_assets=n_alias,
               archive=str(dest), bytes=total, sha256=sha(dest), entries=len(rows), entries_changed=changed,
               other_entries_byte_identical=len(rows) - len(changed), previous_build=PREV, previous_sha256=pinned,
               created_at=datetime.datetime.now().astimezone().isoformat(), passed=True)
    (B / 'reports/build-b09-069.json').write_text(json.dumps(rep, indent=2, ensure_ascii=False))
    print(json.dumps({k: rep[k] for k in ('build', 'changed_assets', 'untouched_assets_byte_identical', 'bytes', 'sha256', 'entries_changed')}, indent=1))


if __name__ == '__main__':
    main()
