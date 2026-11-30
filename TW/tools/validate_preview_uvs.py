"""B-42 validator: no formation ghost the TW archive ships is drawn as a solid sheet.

    python tools/validate_preview_uvs.py [--archive build/Tiberium_Noon.big]   writes reports/validate-preview-uvs.json

A formation ghost is a preview mesh drawn with a formation texture on channel 0 and the interlace mask on channel 1. The
stock FXFormation is an atlas: its tint swatch (bottom left) is nearly transparent, which makes the faint ghost, and the rest
holds opaque bars, a disc and icons. A preview whose channel 0 lands on those opaque texels draws them in solid house colour:
the "huge red sheet" of B-42 (the Wolf, whose mesh carried the skin's UVs). Firestorm's FXFormation3 is one opaque grey with no
alpha, so any ghost drawn with it is solid too.

Every W3DMesh of the archive's data stream named as a preview (`_FP`, `FormationPreview`) is decompiled with SageRecover in one
batch. Checks:
- no preview is drawn with FXFormation3;
- no channel-0 UV of a preview drawn with FXFormation lands on an opaque texel of the stock atlas (alpha 150 or more; the
  sampler wraps). The atlas is read from the shared asset library (clone of the Resonance unpack's stock copy).
Previews drawn with Firestorm's FXFormation_FS (its own atlas) are listed, not checked.
"""
import argparse, json, re, struct, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
sys.path.insert(0, str(HERE / '_Build' / 'tools'))
sys.path.insert(0, str(HERE.parent / '_shared'))
import bigfile  # noqa: E402
from stream_io import load, write  # noqa: E402
from verify_b07_067 import R, REFS  # noqa: E402
from asset_paths import RESONANCE_UNPACK  # noqa: E402

BIG = HERE / 'build' / 'Tiberium_Noon.big'
REPORT = HERE / 'reports' / 'validate-preview-uvs.json'
ATLAS = RESONANCE_UNPACK / 'art' / 'textures' / 'Income__data__static_mod' / 'FXFormation__5de773e0.dds'
OPAQUE = 150


def alpha_map(path):
    """The top mip's alpha of a DXT5 DDS, as rows of bytes."""
    d = Path(path).read_bytes()
    h, w = struct.unpack_from('<II', d, 12)
    assert d[84:88] == b'DXT5', d[84:88]
    rows, p = [bytearray(w) for _ in range(h)], 128
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            a0, a1 = d[p], d[p + 1]
            bits = int.from_bytes(d[p + 2:p + 8], 'little')
            pal = [a0, a1] + ([((6 - k) * a0 + k * a1) // 7 for k in range(1, 7)] if a0 > a1
                              else [((4 - k) * a0 + k * a1) // 5 for k in range(1, 5)] + [0, 255])
            for i in range(16):
                rows[by + i // 4][bx + i % 4] = pal[(bits >> (3 * i)) & 7]
            p += 16
    return rows, w, h


def check(xml, alpha):
    textures = dict(re.findall(r'<Texture\s+Name="Texture_(\d)">\s*<Value>([^<]*)</Value>', xml))
    tex = textures.get('0', '')
    if not tex.startswith('FXFormation'):
        return None
    sets = re.findall(r'<TexCoords>(.*?)</TexCoords>', xml, re.S)
    uv = [tuple(map(float, m)) for m in re.findall(r'<T\s+X="([-\d.eE+]+)"\s+Y="([-\d.eE+]+)"', sets[0])] if sets else []
    out = {'texture': tex, 'uv_sets': len(sets), 'vertices': len(uv), 'problems': []}
    if tex == 'FXFormation3':
        out['problems'].append('drawn with FXFormation3 (opaque): a solid ghost')
    elif tex == 'FXFormation':
        rows, w, h = alpha
        hits = sum(1 for u, v in uv if rows[int((v % 1.0) * h) % h][int((u % 1.0) * w) % w] >= OPAQUE)
        out['opaque_samples'] = hits
        if hits:
            out['problems'].append(f'{hits} of {len(uv)} channel-0 UVs land on opaque FXFormation texels')
    else:
        out['unchecked'] = f'{tex}: not the stock atlas'
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', type=Path, default=BIG)
    ap.add_argument('--report', type=Path, default=REPORT)
    args = ap.parse_args()
    alpha = alpha_map(ATLAS)
    cat = {bigfile.norm(e['name']): e for e in bigfile.catalog(args.archive)}
    with tempfile.TemporaryDirectory(prefix='b42p_') as d:
        d = Path(d)
        (d / 'stream').mkdir(); (d / 'mini').mkdir(); (d / 'xml').mkdir()
        with args.archive.open('rb') as f:
            for ext in ('manifest', 'bin', 'imp', 'relo'):
                (d / 'stream' / f'mod.{ext}').write_bytes(bigfile.read_entry(f, cat[f'data/mod.{ext}']))
        _, assets = load(d / 'stream' / 'mod.manifest')
        meshes = [a for a in assets if a['name'].startswith('W3DMesh:') and re.search(r'_FP|FormationPreview', a['name'])]
        write(d / 'mini' / 'mod.manifest', meshes)
        (d / 'in.tsv').write_text(''.join(a['name'] + '\t' + a['name'].replace(':', '/') + '.xml\n' for a in meshes))
        r = subprocess.run([str(R / 'SageRecover.exe'), str(R / 'Games/Tiberium Wars.xml')]
                           + [str(d / 'mini' / f'mod.{e}') for e in ('manifest', 'bin', 'imp', 'relo')]
                           + [str(d / 'in.tsv'), str(d / 'xml')] + REFS + [str(d / 'stream' / 'mod.manifest')],
                           capture_output=True, text=True, cwd=str(R))
        assert r.returncode == 0, r.stdout[-800:] + r.stderr[-800:]
        results = {}
        with zipfile.ZipFile(d / 'xml.zip') as z:
            for a in meshes:
                res = check(z.read(a['name'].replace(':', '/') + '.xml').decode('utf-8', 'replace'), alpha)
                if res is not None:
                    res['source'] = a['source']
                    results[a['name']] = res
    bad = {n: r for n, r in results.items() if r['problems']}
    unchecked = sorted(n for n, r in results.items() if 'unchecked' in r)
    for n, r in sorted(bad.items()):
        print('FAIL', n, r['source'], '; '.join(r['problems']))
    passed = not bad
    report = {'archive': str(args.archive), 'atlas': str(ATLAS), 'passed': passed, 'checked': len(results) - len(unchecked),
              'unchecked': unchecked, 'decompiled': len(meshes), 'failing': bad, 'meshes': results}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2), encoding='utf-8', newline='\n')
    print(f'{"PASS" if passed else "FAIL"}: {len(results) - len(unchecked) - len(bad)} of {len(results) - len(unchecked)} formation '
          f'previews sample no opaque texel ({len(unchecked)} on FXFormation_FS listed, not checked; {len(meshes)} decompiled); '
          f'report {args.report}')
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())
