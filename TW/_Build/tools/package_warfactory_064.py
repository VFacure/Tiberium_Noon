"""compile-112-064 = deployed 063 archive with data/mod.* and data/mod_l.* replaced (C-31: real Nod War Factory restored in the Nod yard).

Reads  ai-candidates/compile-112-063.big (the deployed 063) and compile-112-064/release-root/data/*
Writes ai-candidates/compile-112-064.big (never the project-root runtime, never Documents); ai-candidates/compile-112-063.big stays as the one rollback.
"""
from addon_io import *
import os, datetime

BUILD = 'compile-112-064'
root_big = B / 'ai-candidates/compile-112-063.big'   # the deployed 063 archive
stage = B / BUILD / 'release-root'
REPL = [f'data/mod.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version', 'str')] + [f'data/mod_l.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version')]
new_data = {n: (stage / n).read_bytes() for n in REPL}
dep = json.loads((B / 'reports/deployment-112.json').read_text())
old_sha = dep['files_sha256']['Tiberium_Noon.big']
assert dep['compiled_build'] == 'compile-112-063' and sha(root_big) == old_sha, 'rollback candidate is not the deployed 063'
mat = json.loads((B / 'reports/build-warfactory-064.json').read_text()); assert mat['passed']
cand_dir = B / 'ai-candidates'
roll = cand_dir / 'compile-112-063.big'
assert roll.exists() and sha(roll) == old_sha
dest = cand_dir / (BUILD + '.big'); pending = dest.with_suffix('.big.pending')
assert not dest.exists(), 'fresh candidate expected'
rows = catalog(root_big)
names = [r['name'] for r in rows]
for n in REPL: assert names.count(n.replace('/', chr(92))) == 1 or names.count(n) == 1, n
key_of = lambda nm: nm.replace(chr(92), '/')
enc = [n.replace('/', chr(92)).encode('ascii') + b'\0' for n in names]
start = 16 + sum(8 + len(e) for e in enc)
sizes = [len(new_data[key_of(r['name'])]) if key_of(r['name']) in new_data else r['size'] for r in rows]
order = sorted(range(len(rows)), key=lambda i: rows[i]['offset'])
offs = {}; cur = start
for i in order: offs[i] = cur; cur += sizes[i]
total = cur; assert total < 2 ** 32
with root_big.open('rb') as src, pending.open('wb') as out:
    out.write(b'BIG4' + struct.pack('<I', total) + struct.pack('>II', len(rows), start))
    for i, e in enumerate(enc): out.write(struct.pack('>II', offs[i], sizes[i]) + e)
    assert out.tell() == start
    for i in order:
        r = rows[i]; k = key_of(r['name'])
        if k in new_data: out.write(new_data[k]); continue
        src.seek(r['offset']); left = r['size']
        while left:
            b = src.read(min(left, 8 * 1024 * 1024)); assert b; out.write(b); left -= len(b)
    assert out.tell() == total
new_rows = catalog(pending); assert [r['name'] for r in new_rows] == names
changed = []
with root_big.open('rb') as a, pending.open('rb') as b:
    for ro, rn in zip(rows, new_rows):
        k = key_of(ro['name'])
        if k in new_data:
            b.seek(rn['offset']); assert b.read(rn['size']) == new_data[k]; changed.append(k); continue
        assert ro['size'] == rn['size'], ro['name']
        ha = hashlib.sha256(); hb = hashlib.sha256()
        a.seek(ro['offset']); b.seek(rn['offset']); left = ro['size']
        while left:
            x = a.read(min(left, 8 * 1024 * 1024)); y = b.read(len(x)); ha.update(x); hb.update(y); left -= len(x)
        assert ha.digest() == hb.digest(), ro['name']
pending.replace(dest)
res = dict(build=BUILD, archive=str(dest), bytes=total, sha256=sha(dest), entries=len(rows), entries_changed=changed,
           other_entries_byte_identical=len(rows) - len(changed), previous_build='compile-112-063', previous_sha256=old_sha, rollback_archive=str(roll),
           mod_str_sha256=hashlib.sha256(new_data['data/mod.str']).hexdigest(), stable_runtime_replaced=False, documents_deployed=False,
           created_at=datetime.datetime.now().astimezone().isoformat())
(B / 'reports/package-warfactory-064.json').write_text(json.dumps(res, indent=2)); print(json.dumps(res, indent=2))
