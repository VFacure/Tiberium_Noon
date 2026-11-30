"""B-42 proof (compile-112-077 against the shipped 076): decompile-and-diff of every changed asset, the stream and the archive.

    python verify_b42_077.py      writes reports/verify-b42-077.json

- each free power template differs from its shipped copy only by the removed Upgrade_FR_CampaignAIBlocked line, and still
  forbids Upgrade_FSC_FreeCrawlerChosen;
- each preview mesh differs only in its TexCoords (and, where it was FXFormation3, the channel-0 texture name, now FXFormation),
  the AABTree (the compiler's picking tree, unused by a ghost, and not read reproducibly by SageRecover) is left out;
  its channel 0 lies in the FXFormation tint swatch and its channel 1 is the planar mask map; vertex count unchanged;
- the stream holds the same assets as 076, every other asset byte-identical; no forward reference;
- the archive differs from 076 only in data/mod.* and data/mod_l.* (text and version unchanged).
"""
import difflib, json, re
from inventory import B
from stream_io import load, key
from addon_io import catalog
from stream_order import forward_refs
from verify_b07_067 import decompile
import author_b42_077 as A

P76, P77 = B / 'compile-112-076/release-root/data/mod.manifest', B / 'compile-112-077/release-root/data/mod.manifest'
F = ['bin', 'imp', 'relo', 'references', 'type_hash', 'instance_hash']
checks, failed = [], []


def chk(name, ok, detail=''):
    checks.append({'check': name, 'passed': bool(ok), 'detail': str(detail)[:3000]})
    if not ok: failed.append(name)
    print('PASS' if ok else 'FAIL', name, '' if ok else str(detail)[:600], flush=True)


def uv_sets(xml):
    return [[tuple(map(float, m)) for m in re.findall(r'<T\s+X="([-\d.eE+]+)"\s+Y="([-\d.eE+]+)"', s)]
            for s in re.findall(r'<TexCoords>(.*?)</TexCoords>', xml, re.S)]


def without_uv(xml):
    """The mesh with its UVs, its formation texture name and its AABTree taken out. The AABTree is the picking tree the compiler
    builds from the triangles (a preview is not pickable); SageRecover reads its last nodes past the asset's data, so they
    differ between two decompiles of the same bytes."""
    xml = re.sub(r'\s*<TexCoords>.*?</TexCoords>', '', xml, flags=re.S)
    xml = re.sub(r'\s*<AABTree>.*?</AABTree>', '', xml, flags=re.S)
    return re.sub(r'(<Texture\s+Name="Texture_0">\s*<Value>)FXFormation3?(</Value>)', r'\1FX\2', xml)


def main():
    _, a76 = load(P76); _, a77 = load(P77)
    m76, m77 = {x['name']: x for x in a76}, {x['name']: x for x in a77}
    changed = sorted(A.files())
    chk('the stream holds the same assets as 076', set(m76) == set(m77), sorted(set(m76) ^ set(m77))[:20])
    others = [n for n in m76 if n not in changed and any(m76[n][f] != m77[n][f] for f in F)]
    chk(f'every asset but the {len(changed)} changed ones is byte-identical to 076', not others, others[:20])
    chk('the stream has no forward reference', not forward_refs(a77))
    for n in changed:
        old, new = decompile(m76[n], P76), decompile(m77[n], P77)
        if n.startswith('SpecialPowerTemplate:'):
            diff = [l for l in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm='', n=0)
                    if l[:1] in '+-' and not l.startswith(('+++', '---'))]
            chk(f'{n}: only the campaign AI blocker is no longer forbidden',
                [l[0] + l[1:].strip() for l in diff] == [f'-<ForbiddenUpgrade>{A.BLOCKER}</ForbiddenUpgrade>'] and
                f'<ForbiddenUpgrade>{A.CHOSEN}</ForbiddenUpgrade>' in new, diff)
            continue
        rest = [l for l in difflib.unified_diff(without_uv(old).splitlines(), without_uv(new).splitlines(), lineterm='', n=0)
                if l[:1] in '+-' and not l.startswith(('+++', '---'))]
        chk(f'{n}: only the UVs (and the formation texture name) changed', not rest, rest[:6])
        t = dict(re.findall(r'<Texture\s+Name="Texture_(\d)">\s*<Value>([^<]*)</Value>', new))
        sets = uv_sets(new)
        verts = [tuple(map(float, m)) for m in re.findall(r'<V\s+X="([-\d.eE+]+)"\s+Y="([-\d.eE+]+)"\s+Z="([-\d.eE+]+)"',
                                                          new[new.index('<Vertices>'):new.index('</Vertices>')])]
        ok0 = len(sets) == 2 and all(A.SWATCH_U[0] - 1e-6 <= u <= A.SWATCH_U[1] + 1e-6 and A.SWATCH_V[0] - 1e-6 <= v <= A.SWATCH_V[1] + 1e-6
                                     for u, v in sets[0])
        ok1 = len(sets) == 2 and len(sets[1]) == len(verts) and all(
            abs(u - (A.PLANAR['au'] * y + A.PLANAR['bu'])) < 1e-5 and abs(v - (A.PLANAR['av'] * z + A.PLANAR['bv'])) < 1e-5
            for (u, v), (_, y, z) in zip(sets[1], verts))
        chk(f'{n}: FXFormation, channel 0 in the tint swatch, channel 1 the planar mask map, {len(verts)} vertices',
            t.get('0') == 'FXFormation' and ok0 and ok1 and len(verts) == len(uv_sets(old)[0]), (t, len(sets), ok0, ok1))
    rows76 = {r['name'].replace(chr(92), '/'): r for r in catalog(B / 'ai-candidates/compile-112-076.big')}
    rows77 = {r['name'].replace(chr(92), '/'): r for r in catalog(B / 'ai-candidates/compile-112-077.big')}
    rep = json.loads((B / 'reports/build-b42-077.json').read_text(encoding='utf-8'))
    allowed = {f'data/mod.{e}' for e in ('manifest', 'bin', 'imp', 'relo')} | {f'data/mod_l.{e}' for e in ('manifest', 'bin', 'imp', 'relo')}
    chk('the archive holds the same entries as 076 and only data/mod.* and data/mod_l.* changed',
        set(rows76) == set(rows77) and set(rep['entries_changed']) <= allowed, rep['entries_changed'])
    out = {'passed': not failed, 'checks': checks}
    (B / 'reports/verify-b42-077.json').write_text(json.dumps(out, indent=2))
    print(f'{len(checks) - len(failed)} of {len(checks)} checks passed')
    return 1 if failed else 0


if __name__ == '__main__':
    raise SystemExit(main())
