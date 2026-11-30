"""B-17 validator: the skirmish map list of the built TW archive (build/Tiberium_Noon.big).

    python tools/validate_maps.py            checks, prints the list, writes reports/validate-maps.json

Checks: no `[FS]` anywhere in the map metadata stream; the stream parses and its checksum prefixes agree; every
stock skirmish map (all `data/maps/official/map_mp_*` folders of the game's MP and Kane archives) is listed, either in
Noon's own stream or in the stock Kane stream the game still loads; every listed stock map has its map file in the game
folder; no two skirmish display names are equal (case-insensitively); no ` (FS)` suffix; no listed stock map has a
Firestorm counterpart (the 13 recorded in map_metadata.STOCK_REVAMPED are absent, and no other stock map has start
positions and size matching a Firestorm map: see revamp_score); Firestorm's rewritten names differ from the base's
only in the five freed bytes; every Firestorm map folder of the archive is listed.
"""
import json
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
import bigfile  # noqa: E402
import map_metadata as M  # noqa: E402

BIG = HERE / 'build' / 'Tiberium_Noon.big'
BASE = HERE / 'inputs' / 'Firestorm_1.12.big'
REPORT = HERE / 'reports' / 'validate-maps.json'


def stream(big, prefix='data/mapmetadata'):
    cat = {bigfile.norm(e['name']): e for e in bigfile.catalog(big)}
    out = {}
    with Path(big).open('rb') as f:
        for p in M.PARTS:
            out[p] = bigfile.read_entry(f, cat[f'{prefix}.{p}'])
    return out


def folders(big):
    return {bigfile.norm(e['name']).split('/')[3] for e in bigfile.catalog(big)
            if bigfile.norm(e['name']).startswith('data/maps/official/') and bigfile.norm(e['name']).count('/') > 3}


def stock_labels():
    """Stock English display names of the skirmish maps: {map id lower: name}, later archives win."""
    labels = {}
    for big in sorted((M.GAME / 'Lang-english').glob('*/*.big')):
        for e in bigfile.catalog(big):
            if not e['name'].lower().endswith('.csf'):
                continue
            with big.open('rb') as f:
                d = M.unpack(bigfile.read_entry(f, e))
            p = 24
            while p < len(d):
                cnt, ln = struct.unpack_from('<II', d, p + 4)
                name = d[p + 12:p + 12 + ln].decode('latin1'); p += 12 + ln
                val = None
                for _ in range(cnt):
                    tag = d[p:p + 4]; n = struct.unpack_from('<I', d, p + 4)[0]; p += 8
                    val = bytes(b ^ 0xFF for b in d[p:p + 2 * n]).decode('utf-16le'); p += 2 * n
                    if tag == b' WRT':
                        p += 4 + struct.unpack_from('<I', d, p)[0]
                if name.lower().startswith('map:map_mp_'):
                    labels[name[4:].lower()] = val
    return labels


def asset(files, m, names, nm):
    i = names.index(nm); o = m.offsets()[i]; e = m.entries[i]
    return (files['bin'][4 + o[0]:4 + o[0] + e[8]], files['relo'][4 + o[1]:4 + o[1] + e[9]], files['imp'])


def cstr(b, p):
    return b[p:b.index(bytes([0]), p)].decode('latin1')


def starts(b, ptr, n):
    return [struct.unpack_from('<2f', b, ptr + 20 * k + 8) for k in range(n)][1:]


def stock_records(ab):
    count = struct.unpack_from('<I', ab, 4)[0]
    out = []
    for i in range(count):
        w = struct.unpack_from('<15I', ab, 12 + i * M.STOCK_REC)
        out.append({'id': cstr(ab, w[4]), 'np': w[5], 'w': w[9], 'h': w[10], 'st': starts(ab, w[13], w[12])})
    return out


def fs_records(fb, fr):
    sites = struct.unpack('<%dI' % (len(fr) // 4), fr)
    out = []
    for s in sites:
        if s > len(fb) - 8:
            continue
        v = struct.unpack_from('<I', fb, s)[0]
        if 0 < v < len(fb) - 4 and fb[v:v + 7] == b'Map:FS_':
            w = struct.unpack_from('<16I', fb, s - 8)
            fid = cstr(fb, v).split(':')[1].split('/')[0]
            if fid.lower() == 'fs_mainmenu_shellmap':
                continue
            out.append({'id': fid, 'name': cstr(fb, w[4]), 'np': w[5], 'w': w[9], 'h': w[10], 'st': starts(fb, w[13], w[12])})
    return out


def revamp_score(s, f):
    """A stock map is taken for a Firestorm revamp when the player count is equal and the start positions match
    (mean nearest distance <= 1% of the larger side, in world units 10 per cell) or nearly match (<= 6%) on a similar size
    (width and height within 10% in total)."""
    import math
    if s['np'] != f['np'] or len(s['st']) != len(f['st']) or not s['st']:
        return None
    d = sum(min(math.dist(p, q) for q in f['st']) for p in s['st']) / len(s['st']) / (max(s['w'], s['h']) * 10)
    dim = abs(f['w'] - s['w']) / s['w'] + abs(f['h'] - s['h']) / s['h']
    return (round(d, 3), round(dim, 2)) if d <= 0.01 or (d <= 0.06 and dim <= 0.1) else None


def main():
    problems = []

    def check(ok, msg):
        if not ok:
            problems.append(msg)

    built = stream(BIG)
    m = M.Manifest(built['manifest'])
    names = [m.name(e) for e in m.entries]
    check(M.STOCK_ASSET in names and M.FS_ASSET in names, 'both map assets must be in the stream')
    check(len(m.entries) == 234, f'asset count {len(m.entries)} != 234 (233 + the stock Multiplayer asset)')
    for p in ('bin', 'imp', 'relo'):
        check(built[p][:4] == struct.pack('<I', m.checksum), f'{p} checksum prefix differs from the manifest')
    check(len(built['bin']) == 4 + sum(e[8] for e in m.entries), 'bin size disagrees with the manifest')
    check(len(built['relo']) == 4 + sum(e[9] for e in m.entries), 'relo size disagrees with the manifest')
    check(len(built['imp']) == 4 + sum(e[10] for e in m.entries), 'imp size disagrees with the manifest')
    check(b'[FS]' not in built['bin'], 'a [FS] prefix is still in the stream')

    # the base's stream: only the name regions may differ, apart from the appended asset
    base = stream(BASE)
    bm = M.Manifest(base['manifest'])
    n0 = len(base['bin'])
    diff = [i for i in range(n0) if base['bin'][i] != built['bin'][i]]
    regions = [(h.start(), h.end()) for h in M.FS_NAME.finditer(base['bin'])]
    check(all(any(a <= i < b for a, b in regions) for i in diff), 'bin differs from the base outside the renamed names')
    check(built['bin'][:n0 - 0].__len__() == n0 and len(built['relo']) > len(base['relo']), 'relo not extended')
    check(base['relo'][4:] == built['relo'][4:len(base['relo'])] and base['imp'][4:] == built['imp'][4:len(base['imp'])],
          'relo/imp of the base assets changed')
    check(len(bm.entries) == 233, 'base asset count is not 233')

    ab, ar, _ = asset(built, m, names, M.STOCK_ASSET)
    fb, fr, _ = asset(built, m, names, M.FS_ASSET)
    srecs = stock_records(ab)
    frecs = fs_records(fb, fr)
    listing = [(r['id'], r['name']) for r in frecs] + [(r['id'], None) for r in srecs]
    check(len(srecs) == 25 - len(M.STOCK_REVAMPED), f'stock record count {len(srecs)}')
    ids = [i.lower() for i, _ in listing]
    check(len(ids) == len(set(ids)), 'a map id is listed twice')

    # stock skirmish maps
    stock_dirs = set()
    for big in sorted(M.GAME.glob('MP/*/*.big')) + sorted(M.GAME.glob('Kane/*/*.big')):
        stock_dirs |= {d for d in folders(big) if d.startswith('map_mp_')}
    kane_dirs = set()
    for big in sorted(M.GAME.glob('Kane/*/*.big')):
        kane_dirs |= {d for d in folders(big) if d.startswith('map_mp_')}
    labels = stock_labels()
    stock_listed = {r['id'].lower() for r in srecs}
    check(not (stock_listed - stock_dirs), f'listed stock maps without a map file: {sorted(stock_listed - stock_dirs)}')
    check(not any(k.lower() in stock_listed for k in M.STOCK_REVAMPED), 'a revamped stock map is still listed')
    missing = sorted(stock_dirs - stock_listed - kane_dirs - {k.lower() for k in M.STOCK_REVAMPED})
    check(not missing, f'stock maps not listed: {missing}')
    fs_dirs = {d for d in folders(BIG) if d.startswith('fs_') and d != 'fs_mainmenu_shellmap'}
    fs_listed = {r['id'].lower() for r in frecs}
    check(fs_dirs == fs_listed, f'Firestorm folders vs list differ: {sorted(fs_dirs ^ fs_listed)}')

    # display names of every skirmish map: Firestorm's (from the stream) and the stock ones (from the game's text)
    rows = [{'id': r['id'], 'name': r['name'], 'source': 'Firestorm'} for r in frecs]
    rows += [{'id': r['id'], 'name': labels.get(r['id'].lower()), 'source': 'stock'} for r in srecs]
    rows += [{'id': i, 'name': labels.get(i.lower()), 'source': 'stock (Kane stream)'} for i in sorted(kane_dirs)]
    for r in srecs:
        for f in frecs:
            sc = revamp_score(r, f)
            check(not sc, f"stock {r['id']} looks like a Firestorm revamp of {f['id']}: {sc}")
    for r in rows:
        check(r['name'] and '[FS]' not in r['name'], f"bad name for {r['id']}")
    seen = {}
    for r in rows:
        seen.setdefault((r['name'] or '').casefold(), []).append(r['id'])
    dup = {k: v for k, v in seen.items() if len(v) > 1}
    check(not dup, f'duplicate skirmish names: {dup}')
    suffixed = sorted(r['name'] for r in rows if r['name'] and '(FS)' in r['name'])
    check(not suffixed, f'names with an (FS) suffix: {suffixed}')

    report = {'ok': not problems, 'problems': problems, 'fs_maps': sum(r['source'] == 'Firestorm' for r in rows),
              'stock_maps': sum(r['source'].startswith('stock') for r in rows), 'stock_maps_dropped_as_revamped': M.STOCK_REVAMPED, 'suffixed': suffixed, 'maps': rows,
              'stock_maps_in_kane_stream': sorted(kane_dirs)}
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=1), encoding='utf-8')
    print(f"{'PASS' if not problems else 'FAIL'}: {report['fs_maps']} Firestorm + {report['stock_maps']} stock skirmish maps, "
          f"no [FS], no (FS), {len(M.STOCK_REVAMPED)} stock maps left out as Firestorm revamps")
    for p in problems:
        print('  PROBLEM', p)
    return 0 if not problems else 1


if __name__ == '__main__':
    sys.exit(main())
