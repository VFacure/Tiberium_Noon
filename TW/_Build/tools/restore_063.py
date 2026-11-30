"""Rebuild ai-candidates/compile-112-063.big (the 063 archive) from the 064 archive and the 063 staging root, and prove it equals the
recorded 063: 063 and 064 differ only in data/mod.* and data/mod_l.* (package_warfactory_064.py made 064 that way), so 064 with those 11
entries taken from compile-112-063/release-root is 063. The result must match previous_sha256 of reports/package-warfactory-064.json.
The file is only read by verify_warfactory_064.py (064 against 063)."""
import hashlib, json, struct
from addon_io import catalog, sha
from inventory import B

root_big = B / 'ai-candidates/compile-112-064.big'
stage = B / 'compile-112-063/release-root'
dest = B / 'ai-candidates/compile-112-063.big'; pending = dest.with_suffix('.big.pending')
want = json.loads((B / 'reports/package-warfactory-064.json').read_text())['previous_sha256']
assert not dest.exists()
REPL = [f'data/mod.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version', 'str')] + [f'data/mod_l.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version')]
new_data = {n: (stage / n).read_bytes() for n in REPL}
rows = catalog(root_big)
names = [r['name'] for r in rows]
kf = lambda nm: nm.replace(chr(92), '/')
for n in REPL: assert [kf(x) for x in names].count(n) == 1, n
enc = [n.replace('/', chr(92)).encode('ascii') + b'\0' for n in names]
start = 16 + sum(8 + len(e) for e in enc)
sizes = [len(new_data[kf(r['name'])]) if kf(r['name']) in new_data else r['size'] for r in rows]
order = sorted(range(len(rows)), key=lambda i: rows[i]['offset'])
offs = {}; cur = start
for i in order: offs[i] = cur; cur += sizes[i]
total = cur
with root_big.open('rb') as src, pending.open('wb') as o:
    o.write(b'BIG4' + struct.pack('<I', total) + struct.pack('>II', len(rows), start))
    for i, e in enumerate(enc): o.write(struct.pack('>II', offs[i], sizes[i]) + e)
    for i in order:
        r = rows[i]; k = kf(r['name'])
        if k in new_data: o.write(new_data[k]); continue
        src.seek(r['offset']); left = r['size']
        while left:
            b = src.read(min(left, 8 << 20)); assert b; o.write(b); left -= len(b)
got = sha(pending)
print('rebuilt', got, 'recorded', want, 'EQUAL' if got == want else 'DIFFERENT')
if got == want:
    pending.replace(dest)
else:
    pending.unlink()
    raise SystemExit('rebuilt 063 differs from the recorded one; not kept')
