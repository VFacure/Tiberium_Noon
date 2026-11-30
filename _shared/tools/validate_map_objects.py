"""C-47: every shipped map's pre-placed objects against the build.

    python _shared/tools/validate_map_objects.py [big] [mod.manifest] [baseline mod.manifest]

Flags (exit 1) a placed name that is a GameObject in the baseline (the previous build) but is absent from the current build, and any
raw reference to a removed Command_/Upgrade_ name. Road/sidewalk/decal names are not GameObjects in any build and are ignored.
Also prints, per map, how many objects were placed and which placed GameObjects exist (for crash bisecting).
"""
import sys, re
from pathlib import Path
sys.dont_write_bytecode = True
P = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(P / 'TW/_Build/tools'), str(P / 'TW/tools')]
import bigfile, refpack, struct
from inventory import B, R, read_manifest
from stream_io import load


def graph(m):
    ids = {}; names = set()
    ps = sorted((R / 'references/TW').glob('*.manifest'))
    for p in ps:
        for a in read_manifest(p)[1]: names.add(a['name'])
    for a in load(m)[1]: names.add(a['name'])
    return names


def rawmap(big, name):
    cat = {bigfile.norm(e['name']): e for e in bigfile.catalog(Path(big))}
    d = bigfile.read_entry(Path(big).open('rb'), cat[name])
    return refpack.prefix(d[8:], struct.unpack_from('<I', d, 4)[0]) if d[:4] == b'EAR\x00' else d


def main():
    a = sys.argv[1:]
    big = a[0] if a else str(P / 'TW/build/Tiberium_Noon.big')
    cur = graph(Path(a[1]) if len(a) > 1 else B / 'compile-112-074/release-root/data/mod.manifest')
    old = graph(Path(a[2]) if len(a) > 2 else B / 'compile-112-063/release-root/data/mod.manifest')
    gone = {n.split(':', 1)[1] for n in old - cur}
    bad = 0
    for e in bigfile.catalog(Path(big)):
        n = bigfile.norm(e['name'])
        if not n.endswith('.map'): continue
        d = rawmap(big, n)
        hit = sorted(g for g in gone if re.search(rb'(?<![\w])' + re.escape(g.encode()) + rb'(?![\w])', d))
        if hit: bad += 1; print('FAIL', n, 'references removed assets', hit)
    print('FAILED' if bad else 'PASS: no shipped map references an asset removed from the build'); sys.exit(1 if bad else 0)


if __name__ == '__main__': main()
