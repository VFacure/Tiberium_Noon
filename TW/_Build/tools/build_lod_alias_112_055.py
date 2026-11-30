"""compile-112-055: the deployed 053 archive with its low-detail alias (data/mod_l.*) regenerated.

Round 6 (compile-112-053) merged 119 assets into data/mod.* but did not rebuild data/mod_l.*, so the deployed
alias still carried 052 hashes and references for 118 assets, lacked ArmorTemplate:FSC_GenericWalkerArmor_GDIMastodon
and recorded a mod.bin size 2,672 bytes too small. This build changes nothing else: data/mod.* and every other entry
are the 053 bytes. No compiler run is involved.

Method (the build_lod_alias.py recipe, applied to the 053 mod stream):
  1. control: applied to the 052 archive's data/mod.manifest (copy in baseline/lod-alias-control-052), the recipe must reproduce the 052 archive's
     data/mod_l.* byte for byte (052 is the last build whose alias was regenerated);
  2. staging root = every file of release-candidate/ (the deployed 053 root) except data/mod_l.*, hard-linked
     (read-only use; the packager only reads them);
  3. data/mod_l.* written from release-candidate/data/mod.manifest by the recipe.
Output: compile-112-055/release-root/, reports/build-lod-alias-112-055.json.
"""
import json, os, shutil, struct, filecmp, tempfile
from pathlib import Path
from inventory import B, catalog, read_manifest
from stream_io import write

BUILD = 'compile-112-055'
REL = B / 'release-candidate'
ROOT = B / BUILD / 'release-root'
LOD_FILES = [f'data/mod_l.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version')]
LOD_REFS = b'\x02mod.manifest\0\x01global.manifest\0\x01static.manifest\0'


def build_alias(mod_manifest, out_manifest):
    """build_lod_alias.py, parameterised on its input and output paths (same bytes)."""
    h, assets = read_manifest(mod_manifest)
    for a in assets:
        a.update(bin=b'', imp=b'', relo=b'')
    out_manifest = Path(out_manifest)
    write(out_manifest, assets, streamrefs=LOD_REFS)
    b = bytearray(out_manifest.read_bytes())
    struct.pack_into('<4I', b, 16, h['binary_bytes'], h['max_binary'], h['max_relo'], h['max_imp'])
    out_manifest.write_bytes(b)
    out_manifest.with_suffix('.version').write_bytes(b'_L')
    return h, len(assets)


def extract(archive, names, dest):
    rows = {r['name']: r for r in catalog(archive)}
    with archive.open('rb') as f:
        for n in names:
            r = rows[n]; f.seek(r['offset']); d = dest / n; d.parent.mkdir(parents=True, exist_ok=True)
            d.write_bytes(f.read(r['size']))


def main():
    assert not ROOT.exists(), 'fresh staging root expected: ' + str(ROOT)

    # 1. control on 052
    # (the 052 entries were extracted once from ai-candidates/compile-112-052.big into baseline/, ~9 MB, so the
    # control stays reproducible after that archive is deleted under the keep-only-current rule)
    ref = B / 'baseline/lod-alias-control-052'
    if not (ref / 'data/mod.manifest').exists():
        extract(B / 'ai-candidates/compile-112-052.big', ['data/mod.manifest'] + LOD_FILES, ref)
    with tempfile.TemporaryDirectory(dir=B) as t:
        t = Path(t)
        build_alias(ref / 'data/mod.manifest', t / 'out/data/mod_l.manifest')
        control = {f: filecmp.cmp(ref / f, t / 'out' / f, shallow=False) for f in LOD_FILES}
    assert all(control.values()), control

    # 2. staging root
    linked = 0
    for p in REL.rglob('*'):
        if p.is_file():
            rp = p.relative_to(REL).as_posix()
            if rp in LOD_FILES:
                continue
            d = ROOT / rp; d.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(p, d)
            except OSError:
                shutil.copy2(p, d)
            linked += 1

    # 3. regenerated alias
    h, n = build_alias(REL / 'data/mod.manifest', ROOT / 'data/mod_l.manifest')
    rep = {'build': BUILD, 'method': 'build_lod_alias.py recipe applied to the deployed 053 data/mod.manifest; every other file is the 053 root',
           'control_recipe_reproduces_052_mod_l': control, 'files_from_053_root': linked, 'alias_assets': n,
           'alias_header_binary_bytes': h['binary_bytes'], 'passed': True}
    (B / 'reports/build-lod-alias-112-055.json').write_text(json.dumps(rep, indent=2))
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
