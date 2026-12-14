"""compile-112-072: B-12 (TW 0.1.9). The owner's tweak lists of 2026-11-21 (docs/BALANCE_0.1.10.md, docs/QUEUE_ORDER.md).

Source edits: author_b12_072.py + run_b12_072.py (log reports/author-b12-072.txt / .json). This tool compiles the source (one full compile,
under the harness COMPILE.lock) and turns the compile into the shipped stream:

  compile-112-072/mod_crawler.manifest          new compile of _Build/source (B-12 edits)
  compile-112-072-control/mod_crawler.manifest  control compile of the same source before the edits (compile of the 0.1.8 source)

Stream (incremental merge into the shipped 071 stream, the 058 / B-08 rule):
  CHANGED   source assets whose new compile differs from the control (rebased on the shipped decompile and edited); replace the shipped copy.
  OVERRIDE  assets the source now carries that the shipped stream already held (stock / Firestorm objects): replace the shipped copy in place.
  NEW       assets the shipped stream did not hold: appended.
  REMOVED   assets dropped from the stream (aerial Mantis); nothing may reference them any more.
  The set of touched assets must equal the set the author logged: nothing else changes (every other asset byte-identical).
Text:      data/mod.str, the asserted edits of reports/author-b12-072.json (old body asserted, new body written, every copy).
Archive:   compile-112-071.big with data/mod.* and data/mod_l.* replaced; every other entry byte-identical.
Writes reports/build-b13-073.json.   python build_b12_072.py [--no-compile]
"""
import datetime, hashlib, json, os, re, shutil, struct, subprocess, sys, time
from pathlib import Path
from inventory import B, R, read_manifest
from stream_io import load, write, key
from build_lod_alias_112_055 import build_alias
from addon_io import catalog, sha

BUILD, PREV = 'compile-112-073', 'compile-112-072'
D, P = B / BUILD, B / PREV
CTL = B / PREV   # the control: the compile of the B-12 source (0.1.9), which is the committed source before B-13
ROOT = D / 'release-root'
F = ['bin', 'imp', 'relo', 'references', 'type_hash']
same = lambda a, b: all(a[f] == b[f] for f in F)
TWBUILD = B / 'tools/runner/TwBuild.exe'
LOCK = Path(os.environ.get('MAGI_HARNESS', r'C:\Magi Harness')) / 'COMPILE.lock'
AUTH = json.loads((B / 'reports/author-b13-073.json').read_text(encoding='utf-8'))
LOGTXT = (B / 'reports/author-b13-073.txt').read_text(encoding='utf-8').splitlines()
AF = B.parent.parent / '_assets/kw-airfield'
AUTH.setdefault('removed', []); AUTH.setdefault('text_edits', {}); AUTH.setdefault('text_delete', [])


def lock():
    if LOCK.exists():
        age = time.time() - LOCK.stat().st_mtime
        if age < 90 * 60:
            raise SystemExit(f'COMPILE.lock held ({LOCK.read_text()!r}, {age/60:.0f} min old): another agent is compiling; retry later')
    LOCK.write_text(f'Balthazar {datetime.datetime.now().isoformat(timespec="seconds")} B-13 TW compile-112-073\n')


def unlock():
    try:
        if LOCK.exists() and LOCK.read_text().startswith('Balthazar'):
            LOCK.unlink()
    except OSError:
        pass


def compile_source():
    if D.exists():
        shutil.rmtree(D)
    D.mkdir(parents=True)
    t0 = time.time()
    r = subprocess.run([str(TWBUILD), str(B / 'source/mod.xml'), str(D), 'mod.manifest,' + str(B / 'baseline/data/mod.manifest')],
                       capture_output=True, text=True, cwd=str(TWBUILD.parent))
    (B / 'reports/b13-compile.log').write_text(r.stdout + r.stderr, encoding='utf-8')
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-1500:]
    assert 'RESULT True' in r.stdout, r.stdout[-1500:]
    print(f'compile ok in {time.time() - t0:.0f} s')


def touched_from_log():
    """The (type, id) pairs the author wrote, from its log, as 'Type:id'."""
    changed, new, removed = set(), set(), set()
    for ln in LOGTXT:
        m = re.match(r'(\w+):(\S+) (rebased|NEW|REMOVED)\b', ln)
        if not m:
            continue
        if 'binary, _assets' in ln:
            continue   # appended from the binary reference stream, not compiled
        (changed if m.group(3) == 'rebased' else new if m.group(3) == 'NEW' else removed).add(m.group(1) + ':' + m.group(2))
    return changed, new, removed


def entries(s, k):
    return list(re.finditer(r'(?m)^' + re.escape(k) + r'\r?\n"((?:[^"]|"")*)"', s))


def apply_text(s):
    log = []
    for k, (old, new, copies) in sorted(AUTH['text_edits'].items()):
        ms = entries(s, k)
        assert len(ms) == copies, (k, len(ms), copies)
        for m in reversed(ms):
            assert m.group(1) == old, (k, 'the shipped text is not the one the author read')
            s = s[:m.start(1)] + new + s[m.end(1):]
        log.append({'key': k, 'copies': copies, 'before': old, 'after': new})
    for k, body in sorted(AUTH.get('text_add', {}).items()):
        assert not entries(s, k), (k, 'already in mod.str')
        CRLF = chr(13) + chr(10)
        s = s.rstrip(CRLF) + CRLF + CRLF + k + CRLF + '"' + body + '"' + CRLF + 'END' + CRLF
        log.append({'key': k, 'kind': 'add', 'after': body})
    for k in AUTH['text_delete']:
        ms = list(re.finditer(r'(?m)^' + re.escape(k) + r'\r?\n"(?:[^"]|"")*"\r?\nEND\r?\n(?:\r?\n)?', s))
        assert len(ms) == 1, (k, len(ms))
        s = s[:ms[0].start()] + s[ms[0].end():]
        log.append({'key': k, 'kind': 'delete'})
    return s, log


def main():
    if '--no-compile' not in sys.argv:
        lock()
        try:
            compile_source()
        finally:
            unlock()
    bh, base = load(B / 'baseline/data/mod.manifest')
    _, dep = load(P / 'release-root/data/mod.manifest')
    dm = {key(a): a for a in dep}
    D_by_name = {a['name']: a for a in dep}
    _, new = load(D / 'mod_crawler.manifest'); _, ctl = load(CTL / 'mod_crawler.manifest')
    N = {a['name']: a for a in new if a['bin']}; C = {a['name']: a for a in ctl if a['bin']}
    ch_log, new_log, rem_log = touched_from_log()
    # removed: in the control, not in the new compile (source assets) ... plus shipped-only assets the author removed
    gone_src = set(C) - set(N)
    removed = sorted(set(AUTH_REMOVED()) | gone_src)
    assert set(removed) == rem_log | gone_src and all(n in D_by_name for n in removed), (sorted(set(removed) - set(D_by_name)), rem_log, gone_src)
    ch = sorted(n for n in C if n in N and not same(N[n], C[n]))
    only = sorted(set(N) - set(C))
    expect_ch = {n for n in ch_log if n in C}
    expect_only = {n for n in (ch_log | new_log) if n not in C}
    assert set(ch) == expect_ch, {'unexpected': sorted(set(ch) - expect_ch), 'missing': sorted(expect_ch - set(ch))}
    assert set(only) == expect_only, {'unexpected': sorted(set(only) - expect_only), 'missing': sorted(expect_only - set(only))}
    for n in ch:
        assert key(C[n]) == key(N[n]) and key(C[n]) in dm, ('changed asset not in the shipped stream', n)
    OVERRIDE = [n for n in only if key(N[n]) in dm]
    NEW = [n for n in only if key(N[n]) not in dm]
    rem = {key(D_by_name[n]) for n in removed}
    result = {key(a): a for a in dep}
    for n in ch + OVERRIDE: result[key(N[n])] = N[n]
    ordered = [result[key(a)] for a in dep if key(a) not in rem] + [N[n] for n in NEW]
    rem_ids = {(int(D_by_name[n]['type_id'], 16), int(D_by_name[n]['instance_id'], 16)) for n in removed}
    still = [(a['name'], r) for a in ordered for r in a['references'] if tuple(r) in rem_ids]
    assert not still, still
    known = {key(a) for a in ordered}
    for mp in (R / 'references/TW').glob('*.manifest'): known.update(key(a) for a in read_manifest(mp)[1])
    known.update(key(a) for a in base)
    known -= rem
    taken = ch + OVERRIDE + NEW
    # A typed reference the compiler resolves with another type hash than the shipped asset (AITargetingHeuristic 373e10fa vs 0c8e0d1d for
    # TargetHeuristic="..."): the shipped asset's own (type, instance) pair is the one the engine resolves, so it replaces the compiled one.
    ref_fixed = {}
    for n in taken:
        a = N[n]
        if key(a) not in dm: continue
        sh = {r[1]: tuple(r) for r in dm[key(a)]['references']}
        fixed = []
        for r in a['references']:
            if f'{r[0]:08x}:{r[1]:08x}' not in known and r[1] in sh and sh[r[1]] != tuple(r):
                ref_fixed.setdefault(n, []).append((f'{r[0]:08x}:{r[1]:08x}', f'{sh[r[1]][0]:08x}:{sh[r[1]][1]:08x}'))
                fixed.append(sh[r[1]])
            else:
                fixed.append(tuple(r))
        if n in ref_fixed:
            N[n] = dict(a, references=[list(x) if isinstance(a['references'][0], list) else x for x in fixed])
    result = {key(a): a for a in dep}
    for n in ch + OVERRIDE: result[key(N[n])] = N[n]
    _, BIN = load(AF / 'bin/kw_airfield.manifest')
    BINN = sorted(a['name'] for a in BIN)
    assert BINN == sorted(AUTH['binary']), 'the binary reference stream is not the one the author wrote'
    assert not [a for a in BIN if key(a) in dm or key(a) in {key(x) for x in N.values()}], 'a binary KW asset collides with an asset of the stream'
    ordered = [result[key(a)] for a in dep if key(a) not in rem] + [N[n] for n in NEW] + BIN
    known.update(key(a) for a in BIN)
    missing = [(n, f'{t:08x}:{i:08x}') for n in taken for t, i in N[n]['references'] if f'{t:08x}:{i:08x}' not in known]
    missing += [(a['name'], f'{t:08x}:{i:08x}') for a in BIN for t, i in a['references'] if f'{t:08x}:{i:08x}' not in known]
    assert not missing, missing
    U = lambda b, p: struct.unpack_from('<I', b, p)[0]
    def offs(blob):
        if not blob: return []
        v = list(struct.unpack('<' + 'I' * (len(blob) // 4), blob)); assert v.pop() == 0xffffffff; return v
    for n in taken:
        a = N[n]
        for p in offs(a['relo']): assert p + 4 <= len(a['bin']) and 0 < U(a['bin'], p) <= len(a['bin']), (n, 'relo')
        for p in offs(a['imp']): assert p + 4 <= len(a['bin']) and U(a['bin'], p) < len(a['references']), (n, 'imp')
    if ROOT.exists(): shutil.rmtree(ROOT)
    out = ROOT / 'data/mod.manifest'; out.parent.mkdir(parents=True)
    write(out, ordered, inherited_header=bh)
    _, chk = load(out); cm = {key(a): a for a in chk}
    tk = {key(N[n]) for n in taken}
    untouched = sum(1 for a in dep if key(a) not in tk and key(a) not in rem and all(a[f] == cm[key(a)][f] for f in F + ['instance_hash']))
    assert untouched == len(dep) - len(ch) - len(OVERRIDE) - len(removed), (untouched, len(dep), len(ch), len(OVERRIDE), len(removed))
    assert all(same(cm[key(N[n])], N[n]) for n in taken)
    assert len(chk) == len(dep) - len(removed) + len(NEW) + len(BIN)
    assert all(same(cm[key(a)], a) for a in BIN)
    shutil.copy2(P / 'release-root/data/mod.version', ROOT / 'data/mod.version')
    s = (P / 'release-root/data/mod.str').read_bytes().decode('latin1')
    s2, tlog = apply_text(s)
    (ROOT / 'data/mod.str').write_bytes(s2.encode('latin1'))
    h, n_alias = build_alias(out, ROOT / 'data/mod_l.manifest')
    root_big = B / 'ai-candidates' / (PREV + '.big')
    pinned = json.loads((B.parent / 'inputs/INPUTS.json').read_text())[PREV + '.big']['sha256']
    assert sha(root_big) == pinned, 'the 072 archive is not the pinned input'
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
    rep = dict(build=BUILD, task='B-13', method='incremental merge into the shipped 071 stream (new vs control compile; changed assets and overrides replace their '
               'shipped copy; new assets appended; the aerial Mantis assets removed), strings in data/mod.str, alias regenerated; the touched set equals the author log',
               changed_assets=ch, override_assets=OVERRIDE, new_assets=NEW, binary_kw_assets=sorted(a['name'] for a in BIN), removed_assets=removed, assets_total=len(ordered),
               untouched_assets_byte_identical=untouched, alias_assets=n_alias, reference_type_fixed=ref_fixed,
               text_edits=[{k: v for k, v in t.items() if k in ('key', 'copies')} for t in tlog],
               archive=str(dest), bytes=total, sha256=sha(dest), entries=len(rows), entries_changed=changed,
               other_entries_byte_identical=len(rows) - len(changed), previous_build=PREV, previous_sha256=pinned,
               created_at=datetime.datetime.now().astimezone().isoformat(), passed=True)
    (B / 'reports/build-b13-073.json').write_text(json.dumps(rep, indent=2, ensure_ascii=False))
    (B / 'reports/build-b13-073-text.json').write_text(json.dumps(tlog, indent=1, ensure_ascii=False))
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in rep.items() if k in ('build', 'changed_assets', 'override_assets', 'new_assets', 'removed_assets', 'untouched_assets_byte_identical', 'sha256', 'entries_changed', 'bytes')}, indent=1))


def AUTH_REMOVED():
    return ['%s:%s' % (t, i) for t, i in AUTH['removed']]


if __name__ == '__main__':
    main()
