"""compile-112-079: the Zone Defenders need the Defensive Orbital Uplink (TW 1.0.2; author_zd_079.py).

Stream: incremental merge into the shipped 078 stream (the 058 rule). The one CHANGED asset, GameObject:GDIZoneDefenderSquad,
replaces its shipped copy in place; the control copy must equal its shipped copy up to the decompiler's float rounding (the
shipped bytes are restored wherever it differs). A reference the unit gains must be one the Zone Lancer already holds. No asset
is added or removed; the stream is written in dependency order. Text and scripts unchanged.
Archive: compile-112-078.big with data/mod.* and data/mod_l.* replaced; every other entry byte-identical.
Writes reports/build-zd-079.json.   python build_zd_079.py
"""
import datetime, hashlib, json, shutil, struct
from inventory import B, R, read_manifest
from stream_io import load, write, key
from build_lod_alias_112_055 import build_alias
from addon_io import catalog, sha
from stream_order import dependency_order, forward_refs
import author_zd_079 as A
from verify_b07_067 import decompile

BUILD, PREV = 'compile-112-079', 'compile-112-078'
D, P = B / BUILD, B / PREV
ROOT = D / 'release-root'
F = ['bin', 'imp', 'relo', 'references', 'type_hash']
same = lambda a, b: all(a[f] == b[f] for f in F)
CHANGED = sorted('GameObject:' + u for u in A.UNITS)
MAX_ULP, TAIL = 8, 64
FROM_ART = set()
RESTORED = {}


def restore(n, ctl, ship, new):
    """The new bytes with the shipped bytes put back wherever the control differs from the shipped copy."""
    if ctl == ship:
        return new
    assert len(ctl) == len(ship) and len(ctl) % 4 == 0, n
    W = len(ctl) // 4
    cw, sw = struct.unpack('<%dI' % W, ctl), struct.unpack('<%dI' % W, ship)
    words = [i for i in range(W) if cw[i] != sw[i]]
    fixed = bytearray(new)
    if len(new) == len(ctl):
        nw = struct.unpack('<%dI' % W, new)
        for i in words:
            assert abs(cw[i] - sw[i]) <= MAX_ULP, (n, 'drift beyond float rounding at byte', 4 * i)
            assert nw[i] == cw[i], (n, 'the edit touches a word the control rounds differently', 4 * i)
            fixed[4 * i:4 * i + 4] = ship[4 * i:4 * i + 4]
        RESTORED[n] = dict(words=len(words), mode='position')
    else:
        shift = len(new) - len(ctl)
        for i in words:
            p = 4 * i
            assert p >= len(ctl) - TAIL, (n, 'drift outside the trailing block of a resized mesh', p)
            assert new[p + shift:p + shift + 4] == ctl[p:p + 4], (n, 'the trailing block moved', p)
            fixed[p + shift:p + shift + 4] = ship[p:p + 4]
        RESTORED[n] = dict(words=len(words), mode='tail', shift=shift)
    return bytes(fixed)


def main():
    bh, base = load(B / 'baseline/data/mod.manifest')
    _, dep = load(P / 'release-root/data/mod.manifest')
    dm = {key(a): a for a in dep}
    _, new = load(D / 'mod_zd_new_crawler.manifest'); _, ctl = load(B / (BUILD + '-control/mod_zd_control_crawler.manifest'))
    N = {a['name']: a for a in new if a['bin']}; C = {a['name']: a for a in ctl if a['bin']}
    assert set(C) == set(N), set(C) ^ set(N)
    ch = sorted(n for n in C if not same(N[n], C[n]))
    assert ch == CHANGED, ch
    stubs = sorted(set(C) - set(ch))
    assert all(same(C[n], dm[key(C[n])]) for n in stubs), 'a stub upgrade differs from its shipped copy'
    FIXED = {}
    for n in ch:
        assert key(C[n]) == key(N[n]) and key(C[n]) in dm, n
        s_ = dm[key(C[n])]
        if n in FROM_ART:
            # Firestorm compiled this mesh from art; the XML compile lays out the same data with other relocations, so the
            # bytes cannot be restored word by word. The control must decompile to exactly the shipped mesh instead, and the
            # new compile is taken whole.
            assert C[n]['references'] == s_['references'] and C[n]['type_hash'] == s_['type_hash'], ('drift (refs)', n)
            assert decompile(C[n], B / (BUILD + '-control/mod_zd_control_crawler.manifest')) == \
                decompile(s_, P / 'release-root/data/mod.manifest'), ('the control is not the shipped mesh', n)
            FIXED[n] = N[n]
            RESTORED[n] = dict(mode='whole (control decompiles to the shipped mesh)')
        else:
            assert all(C[n][f] == s_[f] for f in F if f != 'bin'), ('drift (not bin)', n)
            FIXED[n] = dict(N[n], bin=restore(n, C[n]['bin'], s_['bin'], N[n]['bin']))
        # The gate changed, so the unit must differ from its shipped copy.
        assert not same(FIXED[n], s_), ('nothing changed', n)
        # The compiler fills instance_hash (the asset's change marker) with a value that differs on every run. Derive it from
        # the compiled content instead, so the same source always gives the same stream (and a changed asset a new marker).
        h = hashlib.sha256(FIXED[n]['bin'] + FIXED[n]['imp'] + FIXED[n]['relo'] + str(FIXED[n]['references']).encode()
                           + FIXED[n]['type_hash'].encode()).hexdigest()[:8]
        assert h != s_['instance_hash'], n
        FIXED[n] = dict(FIXED[n], instance_hash=h)
    # A reference the unit gains must be one the Zone Lancer (same gate) already holds; the gate itself is a weak reference.
    lancer = {tuple(r) for r in next(a for a in dep if a['name'] == 'GameObject:FSC_GDIZoneLancerSquad')['references']}
    GAINED, LOST = {}, {}
    for n in ch:
        gained = {tuple(r) for r in FIXED[n]['references']} - {tuple(r) for r in C[n]['references']}
        assert gained <= lancer, (n, 'gains a reference the Zone Lancer does not hold', [f'{t:08x}:{i:08x}' for t, i in gained - lancer])
        GAINED[n] = [f'{t:08x}:{i:08x}' for t, i in sorted(gained)]
        LOST[n] = [f'{t:08x}:{i:08x}' for t, i in sorted({tuple(r) for r in C[n]['references']} - {tuple(r) for r in FIXED[n]['references']})]
    result = {key(a): a for a in dep}
    for n in ch: result[key(N[n])] = FIXED[n]
    ordered = dependency_order([result[key(a)] for a in dep])
    assert not forward_refs(ordered)
    known = {key(a) for a in ordered}
    for mp in (R / 'references/TW').glob('*.manifest'): known.update(key(a) for a in read_manifest(mp)[1])
    known.update(key(a) for a in base)
    missing = [(n, f'{t:08x}:{i:08x}') for n in ch for t, i in FIXED[n]['references'] if f'{t:08x}:{i:08x}' not in known]
    assert not missing, missing
    U = lambda b, p: struct.unpack_from('<I', b, p)[0]

    def offs(blob):
        if not blob: return []
        v = list(struct.unpack('<' + 'I' * (len(blob) // 4), blob)); assert v.pop() == 0xffffffff; return v
    for n in ch:
        a = FIXED[n]
        for p in offs(a['relo']): assert p + 4 <= len(a['bin']) and 0 < U(a['bin'], p) <= len(a['bin']), (n, 'relo')
        for p in offs(a['imp']): assert p + 4 <= len(a['bin']) and U(a['bin'], p) < len(a['references']), (n, 'imp')
    if ROOT.exists(): shutil.rmtree(ROOT)
    out = ROOT / 'data/mod.manifest'; out.parent.mkdir(parents=True)
    write(out, ordered, inherited_header=bh)
    _, chk = load(out); cm = {key(a): a for a in chk}
    tk = {key(N[n]) for n in ch}
    untouched = sum(1 for a in dep if key(a) not in tk and all(a[f] == cm[key(a)][f] for f in F + ['instance_hash']))
    assert untouched == len(dep) - len(ch), untouched
    assert all(same(cm[key(N[n])], FIXED[n]) for n in ch) and len(chk) == len(dep)
    assert not forward_refs(chk)
    for e in ('version', 'str'):
        shutil.copy2(P / ('release-root/data/mod.' + e), ROOT / ('data/mod.' + e))
    h, n_alias = build_alias(out, ROOT / 'data/mod_l.manifest')
    root_big = B / 'ai-candidates' / (PREV + '.big')
    pinned = json.loads((B.parent / 'inputs/INPUTS.json').read_text())[PREV + '.big']['sha256']
    assert sha(root_big) == pinned, 'the 078 archive is not the pinned input'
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
    rep = dict(build=BUILD, task='Zone Defender gate', gained_references=GAINED, lost_references=LOST, method='incremental merge into the shipped 078 stream (new vs control compile, control equal to '
               'shipped up to float rounding); the changed unit replaces its shipped copy; any gained reference is one the Zone Lancer holds; dependency order; alias '
               'regenerated; text and scripts unchanged',
               changed_assets=ch, shipped_bytes_restored=RESTORED, assets_total=len(ordered), untouched_assets_byte_identical=untouched,
               alias_assets=n_alias, archive=str(dest), bytes=total, sha256=sha(dest), entries=len(rows), entries_changed=changed,
               other_entries_byte_identical=len(rows) - len(changed), previous_build=PREV, previous_sha256=pinned,
               created_at=datetime.datetime.now().astimezone().isoformat(), passed=True)
    (B / 'reports/build-zd-079.json').write_text(json.dumps(rep, indent=2, ensure_ascii=False))
    print(json.dumps({k: rep[k] for k in ('build', 'changed_assets', 'shipped_bytes_restored', 'untouched_assets_byte_identical', 'bytes',
                                          'sha256', 'entries_changed')}, indent=1))


if __name__ == '__main__':
    main()
