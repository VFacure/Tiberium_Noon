"""compile-112-066: B-05. Tiberium Silo and Scrin Growth Accelerator (AlienSporePod, shown as Terraforming Nexus) balance change.

Values (before -> after):
  GDITiberiumSilo, NODTiberiumSilo: BuildCost 500 -> 1000, BuildTime 5 -> 10, ActiveBody MaxHealth 3000 -> 6000,
                                    AutoDepositUpdate DepositAmount 40 -> 80 per second, MaxSimultaneousOfType 8 -> 2
  AlienSporePod:                    AutoDepositUpdate DepositAmount 80 -> 40 per second (cap 4 and everything else unchanged;
                                    UpgradeBonusScalar 2 for Overlord's Blessing stays)
  data/mod.str: the three income descriptions.

Why a patch of the shipped assets and not a recompile: the 053 merge (reports/merge-balance-r6-053.json, left_as_052) keeps
these three objects as the earlier stream carries them; the crawler compile of _Build/source holds lower-fidelity copies
(different layout, different instance hash). A recompile merge would swap in those copies. So the shipped 065 assets are
patched in place (the compiled object holds its ActiveBody twice, once reached from the object root and once from the module list;
both MaxHealth copies are set): every value is overwritten at a fixed offset after asserting the old value there, and nothing else in
the asset (imp, relo, references, ids) moves. The offsets were found by patch-and-decompile (tools/decompile_assets.py) and are
proven by tools/verify_balance_066.py, which decompiles 065 and 066 and diffs the XML. The authored source XML in
_Build/source/assets carries the same new values so a future compile of the source agrees.

Archive: the 065 archive with data/mod.* and data/mod_l.* replaced, every other entry copied byte for byte.
Output: compile-112-066/release-root/data/*, ai-candidates/compile-112-066.big, reports/build-balance-066.json.
"""
import hashlib, json, re, shutil, struct, datetime
from inventory import B, read_manifest
from stream_io import load, write, key
from build_lod_alias_112_055 import build_alias
from addon_io import catalog, sha

BUILD = 'compile-112-066'
P = B / 'compile-112-065'
ROOT = B / BUILD / 'release-root'
F = ['bin', 'imp', 'relo', 'references', 'type_hash']

I32 = lambda v: struct.pack('<i', v)
F32 = lambda v: struct.pack('<f', v)
# asset -> [(field, offset, old bytes, new bytes)]
PATCH = {
    'GameObject:GDITiberiumSilo': [
        ('BuildTime', 152, F32(5.0), F32(10.0)), ('BuildCost', 572, I32(500), I32(1000)), ('MaxSimultaneousOfType', 578, b'\x08', b'\x02'),
        ('ActiveBody MaxHealth', 13456, F32(3000.0), F32(6000.0)), ('ActiveBody MaxHealth (module list copy)', 27916, F32(3000.0), F32(6000.0)),
        ('AutoDepositUpdate DepositAmount', 27764, I32(40), I32(80))],
    'GameObject:NODTiberiumSilo': [
        ('BuildTime', 152, F32(5.0), F32(10.0)), ('BuildCost', 572, I32(500), I32(1000)), ('MaxSimultaneousOfType', 578, b'\x08', b'\x02'),
        ('ActiveBody MaxHealth', 9104, F32(3000.0), F32(6000.0)), ('ActiveBody MaxHealth (module list copy)', 19224, F32(3000.0), F32(6000.0)),
        ('AutoDepositUpdate DepositAmount', 19096, I32(40), I32(80))],
    'GameObject:AlienSporePod': [
        ('AutoDepositUpdate DepositAmount', 22076, I32(80), I32(40))],
}
bh, _ = load(B / 'baseline/data/mod.manifest')
_, dep = load(P / 'release-root/data/mod.manifest')
patched_bins = {}
for a in dep:
    if a['name'] in PATCH:
        b = bytearray(a['bin'])
        for field, off, old, new in PATCH[a['name']]:
            assert bytes(b[off:off + len(old)]) == old, (a['name'], field, off, bytes(b[off:off + len(old)]), old)
            b[off:off + len(new)] = new
        patched_bins[a['name']] = bytes(b)
assert set(patched_bins) == set(PATCH)
ordered = []
for a in dep:
    if a['name'] in patched_bins:
        a = dict(a); a['bin'] = patched_bins[a['name']]
    ordered.append(a)
out = ROOT / 'data/mod.manifest'; out.parent.mkdir(parents=True, exist_ok=True)
write(out, ordered, inherited_header=bh)
_, chk = load(out); cm = {key(a): a for a in chk}
assert len(chk) == len(dep)
om = {key(a): a for a in dep}
changed_assets = []
for a in chk:
    o = om[key(a)]
    if a['name'] in PATCH:
        assert all(a[f] == o[f] for f in ('imp', 'relo', 'references', 'type_hash', 'instance_hash')), a['name']
        d = [i for i in range(len(o['bin'])) if o['bin'][i] != a['bin'][i]]
        assert len(a['bin']) == len(o['bin']) and d
        allowed = {p + k for _, p, old, new in PATCH[a['name']] for k in range(len(old))}
        assert set(d) <= allowed, (a['name'], 'bytes changed outside the patched fields')
        changed_assets.append(a['name'])
    else:
        assert all(a[f] == o[f] for f in F + ['instance_hash']), a['name']
untouched = len(dep) - len(PATCH)
h, n_alias = build_alias(out, ROOT / 'data/mod_l.manifest')
shutil.copy2(P / 'release-root/data/mod.version', ROOT / 'data/mod.version')

# ---- strings
S = [('Desc:FSC_GDITiberiumSiloIncome', 'Generates $40 per second', 'Generates $80 per second'),
     ('Desc:FSC_NODTiberiumSiloIncome', 'Generates $40 per second', 'Generates $80 per second'),
     ('Desc:FSC_AlienSporePodIncome', 'Generates $80 per second ($160 with Blessing)', 'Generates $40 per second ($80 with Blessing)')]
s = (P / 'release-root/data/mod.str').read_bytes()
for k, old, newt in S:
    m = re.search(re.escape(k.encode()) + rb'\r?\n"((?:[^"]|"")*)"', s)
    assert m, k
    body = m.group(1)
    assert body.count(old.encode()) == 1, (k, body[:200])
    s = s[:m.start(1)] + body.replace(old.encode(), newt.encode()) + s[m.end(1):]
(ROOT / 'data/mod.str').write_bytes(s)

# ---- archive
root_big = B / 'ai-candidates/compile-112-065.big'
pinned = json.loads((B.parent / 'inputs/INPUTS.json').read_text())['compile-112-065.big']['sha256']
assert sha(root_big) == pinned, 'the 065 archive is not the pinned input'
REPL = [f'data/mod.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version', 'str')] + \
       [f'data/mod_l.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version')]
new_data = {n: (ROOT / n).read_bytes() for n in REPL}
dest = B / 'ai-candidates' / (BUILD + '.big'); pending = dest.with_suffix('.big.pending')
assert not dest.exists(), 'fresh candidate expected'
rows = catalog(root_big)
names = [r['name'] for r in rows]
kf = lambda nm: nm.replace(chr(92), '/')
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
        ha = hashlib.sha256(); hb = hashlib.sha256()
        a.seek(ro['offset']); b.seek(rn['offset']); left = ro['size']
        while left:
            x = a.read(min(left, 8 << 20)); y = b.read(len(x)); ha.update(x); hb.update(y); left -= len(x)
        assert ha.digest() == hb.digest(), ro['name']
pending.replace(dest)
rep = dict(build=BUILD, task='B-05', method='in-place value patch of three shipped 065 assets (offsets asserted), strings in data/mod.str, alias regenerated',
           patched_assets=changed_assets, patches={n: [{'field': f, 'offset': o, 'before': ob.hex(), 'after': nb.hex()} for f, o, ob, nb in v] for n, v in PATCH.items()},
           strings_changed=[k for k, _, _ in S], assets_total=len(ordered), untouched_assets_byte_identical=untouched,
           alias_assets=n_alias, archive=str(dest), bytes=total, sha256=sha(dest), entries=len(rows), entries_changed=changed,
           other_entries_byte_identical=len(rows) - len(changed), previous_build='compile-112-065', previous_sha256=pinned,
           created_at=datetime.datetime.now().astimezone().isoformat(), passed=True)
(B / 'reports/build-balance-066.json').write_text(json.dumps(rep, indent=2)); print(json.dumps(rep, indent=1)[:2500])
