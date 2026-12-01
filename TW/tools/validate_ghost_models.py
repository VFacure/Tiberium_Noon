"""Every mod unit's formation ghost is a preview mesh, never its body model.

    python tools/validate_ghost_models.py [--archive build/Tiberium_Noon.big]   writes reports/validate-ghost-models.json

A formation ghost is drawn from each draw module's FORMATION_PREVIEW model state; a draw without one falls back to its default
model. A preview mesh is drawn with the preview shader (DefaultW3D*) and the FXFormation atlas. A body model is drawn with a
unit shader (Objects*.fx: the skin, its normal map, house colour) and shows as a large coloured sheet in the ghost (the Hunter
Tank). Stock preview meshes carry tangent data too, so the shader is the test, not the vertex format.

Every GameObject and every mesh any FORMATION_PREVIEW state names are decompiled from the archive's data stream with
SageRecover. For every mod unit (an FSC_ GameObject):
- each model its FORMATION_PREVIEW states name is FXINVISBONE* (hidden), empty, or a model whose every mesh in the stream is
  drawn with a non-Objects shader;
- a movable one (VEHICLE, AIRCRAFT or HUGE_VEHICLE, selectable, with a locomotor) has a FORMATION_PREVIEW state on its main
  draw (the first draw whose default state names a model).
Stock units and stock models are listed, not failed (EA's own ghosts, the radar and crystal attachments, stay as made). The
UV check of the preview meshes themselves is tools/validate_preview_uvs.py.
"""
import argparse, json, re, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
sys.path.insert(0, str(HERE / '_Build' / 'tools'))
import bigfile  # noqa: E402
from stream_io import load, write  # noqa: E402
from verify_b07_067 import R, REFS  # noqa: E402

BIG = HERE / 'build' / 'Tiberium_Noon.big'
REPORT = HERE / 'reports' / 'validate-ghost-models.json'
STATE = re.compile(r'<ModelConditionState\b([^>]*)>(.*?)</ModelConditionState>', re.S)
DRAW = re.compile(r'<(\w+Draw)\b[^>]*>(.*?)</\1>', re.S)
MODEL = re.compile(r'<Model\s+Name="([^"]*)"')


def decompile(d, stream, assets, tag):
    """XML text of each asset (name -> text); assets SageRecover cannot decompile are returned in the second value."""
    (d / tag).mkdir()
    write(d / tag / 'mod.manifest', assets)
    (d / f'{tag}.tsv').write_text(''.join(a['name'] + '\t' + a['name'].replace(':', '/') + '.xml\n' for a in assets))
    r = subprocess.run([str(R / 'SageRecover.exe'), str(R / 'Games/Tiberium Wars.xml')]
                       + [str(d / tag / f'mod.{e}') for e in ('manifest', 'bin', 'imp', 'relo')]
                       + [str(d / f'{tag}.tsv'), str(d / f'{tag}x')] + REFS + [str(stream)], capture_output=True, text=True, cwd=str(R))
    assert (d / f'{tag}x.zip').exists(), r.stdout[-800:] + r.stderr[-800:]
    out, failed = {}, []
    with zipfile.ZipFile(d / f'{tag}x.zip') as z:
        names = set(z.namelist())
        for a in assets:
            p = a['name'].replace(':', '/') + '.xml'
            if p in names: out[a['name']] = z.read(p).decode('utf-8', 'replace')
            else: failed.append(a['name'])
    return out, failed


def ghost_states(xml):
    """(main draw has a ghost state, [models named by any FORMATION_PREVIEW state])"""
    models, main_has = [], None
    for _, body in DRAW.findall(xml):
        states = STATE.findall(body)
        has_default_model = any('PARSE_DEFAULT' in a and MODEL.search(b) and MODEL.search(b).group(1) for a, b in states)
        ghost = [b for a, b in states if 'FORMATION_PREVIEW' in a]
        for b in ghost: models += MODEL.findall(b)
        if main_has is None and has_default_model:
            main_has = bool(ghost)
    return bool(main_has), models


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', type=Path, default=BIG)
    ap.add_argument('--report', type=Path, default=REPORT)
    args = ap.parse_args()
    cat = {bigfile.norm(e['name']): e for e in bigfile.catalog(args.archive)}
    with tempfile.TemporaryDirectory(prefix='ghost_') as d:
        d = Path(d); (d / 'stream').mkdir()
        with args.archive.open('rb') as f:
            for ext in ('manifest', 'bin', 'imp', 'relo'):
                (d / 'stream' / f'mod.{ext}').write_bytes(bigfile.read_entry(f, cat[f'data/mod.{ext}']))
        stream = d / 'stream' / 'mod.manifest'
        _, assets = load(stream)
        by = {a['name']: a for a in assets}
        gos = [a for a in assets if a['name'].startswith('GameObject:')]
        gx, go_failed = decompile(d, stream, gos, 'go')
        units = {}
        for n, x in gx.items():
            u = n.split(':', 1)[1]
            main_has, models = ghost_states(x)
            kind = (re.findall(r'KindOf="([^"]*)"', x) or [''])[0].split()
            movable = 'SELECTABLE' in kind and bool({'VEHICLE', 'AIRCRAFT', 'HUGE_VEHICLE'} & set(kind)) and 'STRUCTURE' not in kind \
                and bool(re.search(r'<Locomotor|Locomotor="', x))
            units[u] = dict(models=sorted(set(models)), main_has_ghost=main_has, movable=movable)
        names = sorted({m for v in units.values() for m in v['models'] if m and not m.split(':')[-1].upper().startswith('FXINVISBONE')})
        meshes = {}
        for m in names:
            base = m.split(':')[-1]
            meshes[m] = [k for k in by if k.startswith('W3DMesh:') and (k[8:] == base or k[8:].startswith(base + '.'))]
        mx, mesh_failed = decompile(d, stream, [by[k] for k in sorted({k for v in meshes.values() for k in v})], 'me')
    shader = {k: (re.search(r'ShaderName="([^"]+)"', x) or [None, '?'])[1] for k, x in mx.items()}
    body_models = {m: sorted(k for k in ks if k in shader and shader[k].lower().startswith('objects')) for m, ks in meshes.items()}
    body_models = {m: v for m, v in body_models.items() if v}
    fail, listed = [], []
    for u, v in sorted(units.items()):
        mod = u.startswith('FSC_')
        for m in v['models']:
            if m in body_models:
                (fail if mod or m.split(':')[-1].startswith('FSC_') else listed).append(
                    dict(unit=u, model=m, problem='ghost is a body model', body_meshes=body_models[m]))
        if mod and v['movable'] and not v['main_has_ghost']:
            fail.append(dict(unit=u, problem='movable unit whose main draw has no FORMATION_PREVIEW state (the ghost is its body)'))
    for x in fail:
        print('FAIL', x['unit'], x.get('model', ''), x['problem'])
    passed = not fail
    mod_units = [u for u in units if u.startswith('FSC_')]
    report = dict(archive=str(args.archive), passed=passed, game_objects=len(units), mod_units=len(mod_units),
                  ghost_models=len(names), failing=fail, stock_listed=listed, not_decompiled=dict(game_objects=go_failed, meshes=mesh_failed),
                  units={u: v for u, v in units.items() if u.startswith('FSC_')})
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=1), encoding='utf-8', newline='\n')
    print(f'{"PASS" if passed else "FAIL"}: {len(mod_units)} mod units, {len(names)} ghost models checked, {len(fail)} failing; '
          f'{len(listed)} stock ghosts with unit-shader attachments listed; {len(go_failed)} objects and {len(mesh_failed)} meshes '
          f'could not be decompiled ({", ".join(go_failed + mesh_failed)[:200]}); report {args.report}')
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())
