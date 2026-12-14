"""Clone the external files either edition reads into the shared asset library (true byte copies, no links).

Layout: <ASSETS_ROOT>/<slug>/<path relative to the source folder>; one manifest per source,
<ASSETS_ROOT>/MANIFEST/<slug>.json.gz: slug, source_root, files, bytes, entries [path, size, sha256, source].
The source folders are read only; nothing is ever written to them. Refuses when less than 40 GB would stay free.

    python _shared/clone_assets.py <slug> [<slug> ...]     clone (slugs: see CLONES)
    python _shared/clone_assets.py --verify [<slug> ...]   re-hash the clone against its manifest and the source
    python _shared/clone_assets.py --dedupe                write MANIFEST/dedupe.json (identical files across slugs)

Dedupe never removes a file: tools read the library by path (some by directory glob), so a duplicate is recorded
in dedupe.json (duplicate path -> canonical path, first slug in CLONES order wins) and stays in place.
"""
import gzip, hashlib, json, os, shutil, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asset_paths import ASSETS_ROOT, MANIFESTS, PROJECTS  # noqa: E402

CLONES = {
    # slug: (source folder, [relative paths: files or directories], editions that read it)
    'resonance-unpacked': (PROJECTS / 'CNC3-TW_Misc' / 'Tiberium Resonance Unpacked',
                           ['Unpack/references/TW', 'Unpack/tools/manifest.py',
                            # the stock FXFormation atlas: TW/tools/validate_preview_uvs.py reads its alpha (B-42)
                            'Unpack/art/textures/Income__data__static_mod/FXFormation__5de773e0.dds'], ['KW', 'TW']),
    'firestorm-unpacked': (PROJECTS / 'CNC3-TW_Misc' / 'Firestorm Unpacked', ['source/streams/StableGameplay'], ['TW']),
    'kw-modsdk-2020': (Path.home() / 'Documents/Codex/2026-09-13/hi-early-today-we-worked-on/work/KanesWrath-MODSDK-2020',
                       ['_CnC3_SDK/CnC3Xml/GlobalData/LogicCommand.xml',
                        '_CnC3_SDK/CnC3Xml/NOD/Structures/NODDisruptionTower.xml'], ['TW']),
}
MIN_FREE = 40 * 2 ** 30


def long(p):
    s = str(Path(p).resolve())
    return s if s.startswith('\\\\?\\') else '\\\\?\\' + s


def files_under(src, rel):
    top = Path(long(src / rel))
    if top.is_file():
        yield rel
        return
    for dp, dn, fn in os.walk(top):
        dn[:] = [d for d in dn if d != '.git']
        for f in sorted(fn):
            yield rel + '/' + (Path(dp) / f).relative_to(top).as_posix()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for block in iter(lambda: f.read(8 << 20), b''):
            h.update(block)
    return h.hexdigest()


def manifest(slug):
    with gzip.open(MANIFESTS / f'{slug}.json.gz', 'rt', encoding='utf-8') as g:
        return json.load(g)


def clone(slug):
    src_root, rels, _ = CLONES[slug]
    todo = [f for rel in rels for f in files_under(src_root, rel)]
    need = sum(os.stat(long(src_root / f)).st_size for f in todo)
    if shutil.disk_usage(str(ASSETS_ROOT.parent)).free - need < MIN_FREE:
        raise SystemExit('less than 40 GB would stay free; stop and ask before cloning')
    rows = []
    for f in todo:
        s, d = long(src_root / f), long(ASSETS_ROOT / slug / f)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        digest = sha_file(s)
        if not os.path.exists(d) or sha_file(d) != digest:
            shutil.copyfile(s, d)
        if sha_file(d) != digest or os.stat(d).st_nlink != 1:
            raise SystemExit(f'copy check failed: {f}')
        rows.append({'path': f, 'size': os.stat(d).st_size, 'sha256': digest, 'source': str(src_root / f)})
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    out = {'slug': slug, 'source_root': str(src_root), 'files': len(rows), 'bytes': sum(r['size'] for r in rows),
           'entries': sorted(rows, key=lambda r: r['path'])}
    with gzip.open(MANIFESTS / f'{slug}.json.gz', 'wt', encoding='utf-8') as g:
        json.dump(out, g, indent=0)
    print(slug, out['files'], 'files', out['bytes'], 'bytes cloned and verified')


def verify(slug):
    m = manifest(slug); src_root = Path(m['source_root'])
    for r in m['entries']:
        d = long(ASSETS_ROOT / slug / r['path'])
        assert sha_file(d) == r['sha256'], r['path']
        s = long(src_root / r['path'])
        if os.path.exists(s):
            assert sha_file(s) == r['sha256'], ('source changed', r['path'])
    print(slug, m['files'], 'files verified')


def dedupe():
    seen, dupes, nbytes = {}, {}, 0
    for slug in CLONES:
        if not (MANIFESTS / f'{slug}.json.gz').exists():
            continue
        for r in manifest(slug)['entries']:
            here = f"{slug}/{r['path']}"
            if r['sha256'] in seen:
                dupes[here] = seen[r['sha256']]; nbytes += r['size']
            else:
                seen[r['sha256']] = here
    (MANIFESTS / 'dedupe.json').write_text(json.dumps({'policy': 'record only; no file removed (tools read by path)',
                                                        'duplicates': dupes, 'duplicate_bytes': nbytes}, indent=1))
    print('unique files', len(seen), 'duplicates', len(dupes), 'duplicate bytes', nbytes)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['--dedupe']:
        dedupe()
    elif args[:1] == ['--verify']:
        for s in args[1:] or [s for s in CLONES if (MANIFESTS / f'{s}.json.gz').exists()]:
            verify(s)
    else:
        for s in args or list(CLONES):
            clone(s)
