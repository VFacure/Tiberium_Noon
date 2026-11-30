"""compile-112-070: M-32 (TW 0.1.7). The localisation sweep: strings only.

Source edit: author_m32_070.py writes compile-112-070/release-root/data/mod.str (log reports/author-m32-070.json).
Archive: compile-112-069.big with the single entry data/mod.str replaced; every other entry (stream, scripts, maps, art) stays byte-identical.
Writes ai-candidates/compile-112-070.big and reports/build-m32-070.json.
"""
import datetime, hashlib, json, struct
from inventory import B
from addon_io import catalog, sha

BUILD, PREV = 'compile-112-070', 'compile-112-069'
ROOT = B / BUILD / 'release-root'


def main():
    root_big = B / 'ai-candidates' / (PREV + '.big')
    pinned = json.loads((B.parent / 'inputs/INPUTS.json').read_text())[PREV + '.big']['sha256']
    assert sha(root_big) == pinned, 'the 069 archive is not the pinned input'
    rows = catalog(root_big); names = [r['name'] for r in rows]
    kf = lambda nm: nm.replace(chr(92), '/')
    new_data = {'data/mod.str': (ROOT / 'data/mod.str').read_bytes()}
    assert [kf(x) for x in names].count('data/mod.str') == 1
    dest = B / 'ai-candidates' / (BUILD + '.big'); pending = dest.with_suffix('.big.pending')
    if dest.exists(): dest.unlink()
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
    rep = dict(build=BUILD, task='M-32', method='069 archive with the single entry data/mod.str replaced; all other entries byte-identical',
               archive=str(dest), bytes=total, sha256=sha(dest), entries=len(rows), entries_changed=changed,
               other_entries_byte_identical=len(rows) - len(changed), previous_build=PREV, previous_sha256=pinned,
               created_at=datetime.datetime.now().astimezone().isoformat(), passed=True)
    (B / 'reports/build-m32-070.json').write_text(json.dumps(rep, indent=2, ensure_ascii=False))
    print(json.dumps({k: rep[k] for k in ('build', 'bytes', 'sha256', 'entries_changed', 'other_entries_byte_identical')}, indent=1))


if __name__ == '__main__':
    main()
