"""compile-112-076: C-47 (TW 0.1.13). The crash at skirmish start ("[FS] Tournament Odyssey", any map in fact) fixed by putting the stream
in dependency order (docs: _shared/docs/C47_ODYSSEY_CRASH.md).

No compile and no asset change: the shipped 075 stream is rewritten with exactly the same 26,611 assets, each byte-identical (payload,
imports, relocations, references, hashes), in dependency order (tools/stream_order.py): every asset after all the same-stream assets it
references, as TwBuild itself always writes a stream. The incremental merges since B-08 had appended their new assets at the end, after the
assets that import them (683 forward references), and the game loads such an import as NULL.

Text and version: data/mod.str and data/mod.version copied from 075. Alias data/mod_l.* regenerated. Archive: compile-112-075.big with
data/mod.* and data/mod_l.* replaced, every other entry byte-identical.  Writes reports/build-c47-076.json.   python build_c47_076.py
"""
import datetime, hashlib, json, shutil, struct, sys
from inventory import B
from stream_io import load, write, key
from build_lod_alias_112_055 import build_alias
from addon_io import catalog, sha
from stream_order import dependency_order, forward_refs

BUILD, PREV = 'compile-112-076', 'compile-112-075'
D, P = B / BUILD, B / PREV
ROOT = D / 'release-root'
F = ['bin', 'imp', 'relo', 'references', 'type_hash', 'instance_hash']


def main():
    bh, base = load(B / 'baseline/data/mod.manifest')
    _, dep = load(P / 'release-root/data/mod.manifest')
    before = forward_refs(dep)
    ordered = dependency_order(dep)
    after = forward_refs(ordered)
    assert not after, after[:5]
    if ROOT.exists(): shutil.rmtree(ROOT)
    out = ROOT / 'data/mod.manifest'; out.parent.mkdir(parents=True)
    write(out, ordered, inherited_header=bh)
    _, chk = load(out)
    old = {key(a): a for a in dep}
    assert len(chk) == len(dep) and {key(a) for a in chk} == set(old)
    assert all(a['name'] == old[key(a)]['name'] and all(a[f] == old[key(a)][f] for f in F) for a in chk), 'an asset changed'
    assert not forward_refs(chk)
    shutil.copy2(P / 'release-root/data/mod.version', ROOT / 'data/mod.version')
    shutil.copy2(P / 'release-root/data/mod.str', ROOT / 'data/mod.str')
    h, n_alias = build_alias(out, ROOT / 'data/mod_l.manifest')
    root_big = B / 'ai-candidates' / (PREV + '.big')
    pinned = json.loads((B.parent / 'inputs/INPUTS.json').read_text())[PREV + '.big']['sha256']
    assert sha(root_big) == pinned, 'the 075 archive is not the pinned input'
    rows = catalog(root_big); names = [r['name'] for r in rows]
    kf = lambda nm: nm.replace(chr(92), '/')
    REPL = [f'data/mod.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version', 'str')] + [f'data/mod_l.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version')]
    new_data = {n: (ROOT / n).read_bytes() for n in REPL}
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
            if k in new_data:
                b.seek(rn['offset']); assert b.read(rn['size']) == new_data[k]; changed.append(k); continue
            assert ro['size'] == rn['size'], ro['name']
            ha = hashlib.sha256(); hb = hashlib.sha256(); a.seek(ro['offset']); b.seek(rn['offset']); left = ro['size']
            while left:
                x = a.read(min(left, 8 << 20)); y = b.read(len(x)); ha.update(x); hb.update(y); left -= len(x)
            assert ha.digest() == hb.digest(), ro['name']
    pending.replace(dest)
    moved = sum(1 for x, y in zip(dep, ordered) if x['name'] != y['name'])
    rep = dict(build=BUILD, task='C-47', method='the 075 stream rewritten in dependency order (stream_order.py); no asset added, removed or changed',
               assets_total=len(ordered), assets_byte_identical=len(ordered), positions_changed=moved,
               forward_references_before=len(before), forward_references_after=0, forward_reference_examples_before=before[:40],
               alias_assets=n_alias, archive=str(dest), bytes=total, sha256=sha(dest), entries=len(rows), entries_changed=changed,
               other_entries_byte_identical=len(rows) - len(changed), previous_build=PREV, previous_sha256=pinned,
               created_at=datetime.datetime.now().astimezone().isoformat(), passed=True)
    (B / 'reports/build-c47-076.json').write_text(json.dumps(rep, indent=2, ensure_ascii=False))
    print(json.dumps({k: v for k, v in rep.items() if k in ('build', 'assets_total', 'positions_changed', 'forward_references_before', 'forward_references_after', 'sha256', 'entries_changed')}, indent=1))


if __name__ == '__main__':
    main()
