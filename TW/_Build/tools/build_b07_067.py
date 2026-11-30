"""compile-112-067: B-07 (TW 0.1.4). Crawler queues, tech icon/text audit fixes, two silos with the AI opening crawler.

Assets (incremental merge into the shipped 066 stream, the 058 rule: new compile vs control compile of the unchanged source,
and the control copy of every taken asset must equal the shipped 066 copy, so nothing but the edit travels):
  compile-112-067/mod_crawler.manifest          new compile of _Build/source (B-07 edits)
  compile-112-067-control/mod_crawler.manifest  control compile of the same source before the edits
Taken (exactly these nine):
  6 LogicCommandSets  Defensive Crawler queues get the War Factory vehicle pool first (GDI, Nod, player and AI copies);
                      the GDI Support Crawler pool is put in War Factory order (player and AI copies).
  2 ObjectCreationLists FR_OCL_SelectInitialCrawlerGDI/NOD: two faction silos before the crawler nugget, same gates.
  1 GameObject        FSC_NODCenturion: the second DisplayUpgrade is Electromagnetic Plating, not a second Charged Particle Beams.
Text (data/mod.str): the asserted edits in TEXT below (docs/TECH_AUDIT.md says why each one is right).
Archive: compile-112-066.big with data/mod.* and data/mod_l.* replaced; every other entry byte-identical.
Writes reports/build-b07-067.json.
"""
import datetime, hashlib, json, re, shutil, struct
from inventory import B, R, read_manifest
from stream_io import load, write, key
from build_lod_alias_112_055 import build_alias
from addon_io import catalog, sha

BUILD = 'compile-112-067'
PREV = 'compile-112-066'
D = B / BUILD
P = B / PREV
ROOT = D / 'release-root'
WANT = sorted(['LogicCommandSet:FSC_GDIDefensiveCrawler_DeployedCommandSet', 'LogicCommandSet:FR_AI_FSC_GDIDefensiveCrawler_DeployedCommandSet',
               'LogicCommandSet:FSC_NODDefensiveCrawler_DeployedCommandSet', 'LogicCommandSet:FR_AI_FSC_NODDefensiveCrawler_DeployedCommandSet',
               'LogicCommandSet:FSC_GDISupportCrawler_StructureAircraftCommandSet', 'LogicCommandSet:FR_AI_FSC_GDISupportCrawler_StructureAircraftCommandSet',
               'ObjectCreationList:FR_OCL_SelectInitialCrawlerGDI', 'ObjectCreationList:FR_OCL_SelectInitialCrawlerNOD',
               'GameObject:FSC_NODCenturion'])
F = ['bin', 'imp', 'relo', 'references', 'type_hash']
same = lambda a, b: all(a[f] == b[f] for f in F)

BUL = '\\n' + '\xa0' * 5 + '\xbb '
# (key, kind, payload). kind 'swap': replace text once; 'swapall': replace every occurrence (count asserted);
# 'up': add an Upgrades line (before `before` if given, else at the end of the Upgrades list); 'res': add a Researches line (alphabetical).
TEXT = []
for k in ('Desc:FSC_Unit_GDIMammothTank_EP1', 'Desc:FSC_Unit_GDISheppardTank', 'Desc:GDIColossus', 'Desc:GDIGolumCannon', 'Desc:GDIMammothTank',
          'Desc:GDIPaladinTank', 'Desc:GDIPredatorTank', 'Desc:GDITitan'):
    TEXT.append((k, 'up', ('Rail Guns (Tech Center)', 'Rail Accelerators (')))
for k in ('Desc:NODBlackHand', 'Desc:NODCommando', 'Desc:NODConfessorSquad', 'Desc:NODFanatic', 'Desc:NODMilitantRocket', 'Desc:NODMilitantRifle',
          'Desc:NODSaboteur', 'Desc:NODShadow', 'Desc:NODTiberiumTrooper'):
    TEXT.append((k, 'up', ('Tiberium Infusion (Secret Shrine)', None)))
for k in ('Desc:NODConfessorSquad', 'Desc:NODMilitantRifle', 'Desc:NODMilitantRocket'):
    TEXT.append((k, 'up', ('Black Templars (Secret Shrine)', None)))
for k in ('Desc:NODScorpionTank', 'Desc:NODReckoner'):
    TEXT.append((k, 'up', ('Dozer Blade (Operations Center)', None)))
TEXT.append(('Desc:GDIMRT', 'up', ('HE Ammo (Tank Armory)', None)))
TEXT.append(('Desc:GDIOrcaRig', 'up', ('Thermobaric Missiles (Tech Center)', None)))
TEXT.append(('Desc:GDITechCenter', 'res', 'Rail Guns'))
TEXT.append(('Desc:GDIAirfield', 'res', 'Stratofighter Booster'))
TEXT.append(('Desc:NODOperationsCenter', 'res', 'Dozer Blade'))
TEXT.append(('Desc:NODOperationsCenter', 'res', 'EMP Retrofitting'))
TEXT.append(('Desc:NODSecretShrine', 'res', 'Tiberium Infusion'))
# The Tech Center (object GDIArmory) researches these three; the Tank Armory (object GDIMedicalBay) does not.
TANK_TO_TECH = ['Thermobaric Missiles (Tank Armory)', 'Ceramic Plating (Tank Armory)', 'Sonic Repulsion Field (Tank Armory)']


def entry(s, k):
    m = re.search(r'(?m)^' + re.escape(k) + r'\r?\n"((?:[^"]|"")*)"', s)
    assert m, k
    return m


NL = '\\n'  # mod.str stores a line break as the two characters backslash and n


def edit_body(body, k, kind, pl):
    if kind == 'up':
        line, before = pl
        assert NL + 'Upgrades:' in body, k
        assert (BUL + line) not in body, (k, 'already there')
        head, ups = body.split(NL + 'Upgrades:', 1)
        if ups == BUL + 'None':
            ups = BUL + line
        elif before and (BUL + before) in ups:
            assert ups.count(BUL + before) == 1, k
            ups = ups.replace(BUL + before, BUL + line + BUL + before)
        else:
            assert NL not in ups.replace(BUL, ''), (k, 'Upgrades is not the last section')
            ups = ups + BUL + line
        return head + NL + 'Upgrades:' + ups
    assert NL + 'Researches:' in body, k
    head, rest = body.split(NL + 'Researches:', 1)
    lst, after = rest.split(NL + 'Unlocks:', 1)  # the list runs until the next section header
    names = [x for x in lst.split(BUL) if x]
    assert pl not in names, (k, pl)
    names = sorted([n for n in names if n != 'None'] + [pl], key=str.lower)
    return head + NL + 'Researches:' + ''.join(BUL + n for n in names) + NL + 'Unlocks:' + after


def apply_text(s):
    log = []
    for k, kind, pl in TEXT:
        ms = list(re.finditer(r'(?m)^' + re.escape(k) + r'\r?\n"((?:[^"]|"")*)"', s))
        assert ms, k
        for m in reversed(ms):  # a key can be defined more than once (Desc:GDITitan); every copy gets the same edit
            body = m.group(1)
            nb = edit_body(body, k, kind, pl)
            s = s[:m.start(1)] + nb + s[m.end(1):]
            log.append({'key': k, 'kind': kind, 'added': pl if isinstance(pl, str) else pl[0], 'copies': len(ms), 'before': body, 'after': nb})
    swaps = {}
    for old in TANK_TO_TECH:
        n = s.count(BUL + old)
        assert n > 0, old
        s = s.replace(BUL + old, BUL + old.replace('(Tank Armory)', '(Tech Center)'))
        swaps[old] = n
    return s, log, swaps


def main():
    bh, base = load(B / 'baseline/data/mod.manifest')
    _, dep = load(P / 'release-root/data/mod.manifest')
    dm = {key(a): a for a in dep}
    _, new = load(D / 'mod_crawler.manifest'); _, ctl = load(B / 'compile-112-067-control/mod_crawler.manifest')
    N = {a['name']: a for a in new if a['bin']}; C = {a['name']: a for a in ctl if a['bin']}
    assert set(N) == set(C), set(N) ^ set(C)
    ch = sorted(n for n in N if not same(N[n], C[n]))
    assert ch == WANT, ch
    for n in ch:
        assert key(C[n]) == key(N[n]) and key(C[n]) in dm, n
        assert same(C[n], dm[key(C[n])]), ('drift: shipped 066 differs from the control compile', n)
    result = {key(a): a for a in dep}
    for n in ch: result[key(N[n])] = N[n]
    known = set(result)
    for mp in (R / 'references/TW').glob('*.manifest'): known.update(key(a) for a in read_manifest(mp)[1])
    known.update(key(a) for a in base)
    missing = [(n, f'{t:08x}:{i:08x}') for n in ch for t, i in N[n]['references'] if f'{t:08x}:{i:08x}' not in known]
    assert not missing, missing
    ordered = [result[key(a)] for a in dep]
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
    assert all(same(cm[key(N[n])], N[n]) for n in ch)
    shutil.copy2(P / 'release-root/data/mod.version', ROOT / 'data/mod.version')
    s = (P / 'release-root/data/mod.str').read_bytes().decode('latin1')
    s2, tlog, swaps = apply_text(s)
    (ROOT / 'data/mod.str').write_bytes(s2.encode('latin1'))
    h, n_alias = build_alias(out, ROOT / 'data/mod_l.manifest')
    # archive: the 066 candidate with data/mod.* and data/mod_l.* replaced
    root_big = B / 'ai-candidates' / (PREV + '.big')
    pinned = json.loads((B.parent / 'inputs/INPUTS.json').read_text())[PREV + '.big']['sha256']
    assert sha(root_big) == pinned, 'the 066 archive is not the pinned input'
    REPL = [f'data/mod.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version', 'str')] + [f'data/mod_l.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version')]
    new_data = {n: (ROOT / n).read_bytes() for n in REPL}
    dest = B / 'ai-candidates' / (BUILD + '.big'); pending = dest.with_suffix('.big.pending')
    if dest.exists(): dest.unlink()
    rows = catalog(root_big); names = [r['name'] for r in rows]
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
            ha = hashlib.sha256(); hb = hashlib.sha256(); a.seek(ro['offset']); b.seek(rn['offset']); left = ro['size']
            while left:
                x = a.read(min(left, 8 << 20)); y = b.read(len(x)); ha.update(x); hb.update(y); left -= len(x)
            assert ha.digest() == hb.digest(), ro['name']
    pending.replace(dest)
    rep = dict(build=BUILD, task='B-07', method='incremental merge into the shipped 066 stream (new vs control compile, control equal to shipped), strings in data/mod.str, alias regenerated',
               taken_assets=WANT, assets_total=len(ordered), untouched_assets_byte_identical=untouched, alias_assets=n_alias,
               text_edits=[{k: v for k, v in t.items() if k in ('key', 'kind', 'added')} for t in tlog], tank_armory_to_tech_center=swaps,
               archive=str(dest), bytes=total, sha256=sha(dest), entries=len(rows), entries_changed=changed,
               other_entries_byte_identical=len(rows) - len(changed), previous_build=PREV, previous_sha256=pinned,
               created_at=datetime.datetime.now().astimezone().isoformat(), passed=True)
    (B / 'reports/build-b07-067.json').write_text(json.dumps(rep, indent=2))
    (B / 'reports/build-b07-067-text.json').write_text(json.dumps(tlog, indent=1, ensure_ascii=False))
    print(json.dumps({k: rep[k] for k in ('build', 'taken_assets', 'untouched_assets_byte_identical', 'tank_armory_to_tech_center', 'sha256', 'entries_changed')}, indent=1))


if __name__ == '__main__':
    main()
