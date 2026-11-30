"""B-42 (TW 0.1.16, data build compile-112-077): two owner reports, fixed at their cause.

1. Campaign free crawlers disabled after the first objective. The seven free-choice powers (the six crawler deliveries and the
   Scrin free Mobile Portals) listed Upgrade_FR_CampaignAIBlocked as a ForbiddenUpgrade. Every campaign map places one
   FR_CampaignAIBlocker per AI player, and that upgrade has no DO_NOT_TRANSFER, so when a mission hands an AI player or its
   default team to the human (GDI 1-1 Pentagon and 1-2 Langley at the end of Act I, Nod 3-2 Sarajevo, Nod 4-5 Ayers Rock's
   "_Objective 1 - Transfer"), the human inherits the blocker and every unused free power turns off for good. The blocker is
   only meant for the AI's crawler machinery, which keeps it. The free powers now forbid only Upgrade_FSC_FreeCrawlerChosen,
   which the choice token grants when one crawler is picked: picking one disables the others, as designed, and nothing else.

2. Formation ghosts drawn as a large coloured sheet (the Wolf, and five more). A stock formation-preview mesh samples the
   FXFormation atlas only inside its tint swatch (channel 0, U 0.036-0.261, V 0.801-0.973, in all ten stock tank previews
   measured) and maps the interlace mask planarly (channel 1, U = a*y + b, V = c*z + d, exact). Six mod-authored preview meshes
   carry the unit skin's UVs instead (both channels the same, or one channel only), so the ghost samples the whole atlas and
   wraps past it, painting the atlas's opaque bars and disc in house colour. Their UVs are regenerated to the stock convention:
   channel 0 is the mesh's own UV layout scaled into the swatch, channel 1 the stock planar map. The same scan of every shipped
   preview found three more that sample opaque texels (the Enlightened squad, a Purifier part, Firestorm's Terror Drone): same fix.
   The three drawn with Firestorm's opaque FXFormation3 (Colossus, Devil's Tongue, Terror Drone) get the stock FXFormation, as
   every stock ghost has. Geometry, shader and every other field are unchanged.

One-time authoring tool, the B-10 recipe: it decompiles the fourteen shipped copies from the 076 stream into
_Build/source/assets (unedited, so the source equals what ships), compiles a CONTROL, applies the edits and compiles the NEW
build. Two one-line upgrade stubs resolve the templates' references in the mini compile; they are not taken into the stream.
Log: reports/author-b42-077.json.
    python author_b42_077.py
"""
import json, re, shutil, subprocess
from inventory import B
from stream_io import load
from verify_b07_067 import decompile

SRC = B / 'source'
PREV = B / 'compile-112-076/release-root/data/mod.manifest'
TWBUILD = B / 'tools/runner/TwBuild.exe'
BASELINE = B / 'baseline/data/mod.manifest'
BLOCKER = 'Upgrade_FR_CampaignAIBlocked'
CHOSEN = 'Upgrade_FSC_FreeCrawlerChosen'
POWERS = ['SpecialPower_FSC_Free' + p for p in ('GDIOffensiveCrawler', 'GDIDefensiveCrawler', 'GDISupportCrawler', 'NODOffensiveCrawler',
                                                'NODDefensiveCrawler', 'NODSupportCrawler', 'AlienMobilePortals')]
# Preview meshes (asset id -> source file) and the unit each one ghosts.
MESHES = {
    'FSC_Wolf_FormationPreview': ('W3DMesh_FSC_Wolf_FormationPreview.xml', 'FSC_GDIWolf'),
    'FSC_Fix069_NUM_VEHICLEE_FP.NUM_VEHICLEE': ('W3DMesh_FSC_Fix069_NUM_VEHICLEE_FP.NUM_VEHICLEE.xml', 'FSC_NODStealthTank_EP1'),
    'FSC_Fix069_NUM_VEHICLEE_FP.TREADSSTOP': ('W3DMesh_FSC_Fix069_NUM_VEHICLEE_FP.TREADSSTOP.xml', 'FSC_NODStealthTank_EP1'),
    'FSC_NUARTY_FP': ('W3DMesh_FSC_NUARTY_FP.xml', 'FSC_NODIndra'),
    'FSC_NUSCORPTANK_FP': ('W3DMesh_NUSCORPTANK_FP.xml', 'FSC_NODRaiderTank_EP1'),
    'FSC_GUTITAN_FP.GUTITAN': ('W3DMesh_FSC_GUTITAN_FP.GUTITAN.xml', 'FSC_GDIColossus'),
    'FSC_NUDEVIL_FP.NUDEVIL_FP': ('W3DMesh_NUDEVIL_FP.NUDEVIL_FP.xml', 'FSC_NODDevilsTongue'),
    'FXIMPCYBORG_FP': ('Stock_W3DMesh_FXIMPCYBORG_FP.xml', 'FSC_NODEnlightenedSquad'),
    'NUPURIFIER_FP.S_GENERATOR': ('Stock_W3DMesh_NUPURIFIER_FP.S_GENERATOR.xml', 'FSC_NODPurifier'),
    'NUTERRORDRONE_FP.NUTERRORDRONE_FP': ('W3DMesh_NUTERRORDRONE_FP.NUTERRORDRONE_FP.xml', 'NODTerrorDrone'),
}
# Shipped from Firestorm's compiled art, with no source file: written as an override and included in mod.xml (the B-10 way).
NEW_SOURCES = ['W3DMesh_NUTERRORDRONE_FP.NUTERRORDRONE_FP.xml']
INCLUDE_ANCHOR = '    <Include type="all" source="assets/W3DMesh_FSC_Wolf_FormationPreview.xml" />\n'
# Firestorm's FXFormation3 is one opaque grey (DXT1, no alpha): a ghost drawn with it is a solid shape. Stock ghosts use FXFormation.
OPAQUE_TEXTURE, GHOST_TEXTURE = 'FXFormation3', 'FXFormation'
# The stock convention (measured on GUWOLVERINE, GUPALADINTANK, GUPREDTANK, GUMAMM, NUAVENGER, GUDISRUPTOR, GUTITAN,
# GUMAMMOTHMK4, NUDEVIL and NUVENOM previews): channel 0 inside the swatch, channel 1 planar with the commonest constants.
SWATCH_U, SWATCH_V = (0.040, 0.256), (0.806, 0.968)
PLANAR = dict(au=0.00898, bu=0.51, av=0.00898, bv=0.002)


def files():
    out = {'SpecialPowerTemplate:' + p: 'SpecialPowerTemplate_' + p + '.xml' for p in POWERS}
    out.update({'W3DMesh:' + m: f for m, (f, _) in MESHES.items()})
    return out


def edit_power(xml):
    new, n = re.subn(r'\s*<ForbiddenUpgrade>\s*' + BLOCKER + r'\s*</ForbiddenUpgrade>', '', xml)
    assert n == 1 and CHOSEN in new, 'the template must forbid the blocker once and keep the choice'
    return new


def edit_mesh(xml):
    vb = xml[xml.index('<Vertices>'):xml.index('</Vertices>')]
    verts = [tuple(map(float, m)) for m in re.findall(r'<V\s+X="([-\d.eE+]+)"\s+Y="([-\d.eE+]+)"\s+Z="([-\d.eE+]+)"', vb)]
    blocks = list(re.finditer(r'(\s*)<TexCoords>(.*?)</TexCoords>', xml, re.S))
    assert 1 <= len(blocks) <= 2, len(blocks)
    uv = [tuple(map(float, m)) for m in re.findall(r'<T\s+X="([-\d.eE+]+)"\s+Y="([-\d.eE+]+)"', blocks[0].group(2))]
    assert len(uv) == len(verts) > 0, (len(uv), len(verts))
    us, vs = [u for u, _ in uv], [v for _, v in uv]
    lo_u, hi_u, lo_v, hi_v = min(us), max(us), min(vs), max(vs)
    span = lambda lo, hi: hi - lo if hi > lo else 1.0
    c0 = [(SWATCH_U[0] + (SWATCH_U[1] - SWATCH_U[0]) * (u - lo_u) / span(lo_u, hi_u),
           SWATCH_V[0] + (SWATCH_V[1] - SWATCH_V[0]) * (v - lo_v) / span(lo_v, hi_v)) for u, v in uv]
    c1 = [(PLANAR['au'] * y + PLANAR['bu'], PLANAR['av'] * z + PLANAR['bv']) for _, y, z in verts]
    indent = blocks[0].group(1)
    inner = indent + '  '

    def block(points):
        return (indent + '<TexCoords>' + ''.join(f'{inner}<T X="{u:.6f}" Y="{v:.6f}" />' for u, v in points)
                + indent + '</TexCoords>')
    head, tail = xml[:blocks[0].start()], xml[blocks[-1].end():]
    new = head + block(c0) + block(c1) + tail
    texture = re.search(r'(<Texture\s+Name="Texture_0">\s*<Value>)([^<]*)(</Value>)', new)
    before = texture.group(2)
    assert before in (OPAQUE_TEXTURE, GHOST_TEXTURE), before
    if before == OPAQUE_TEXTURE:
        new = new[:texture.start(2)] + GHOST_TEXTURE + new[texture.end(2):]
    return new, dict(vertices=len(verts), uv_sets_before=len(blocks), texture=[before, GHOST_TEXTURE],
                     channel0_before=[round(lo_u, 4), round(hi_u, 4), round(lo_v, 4), round(hi_v, 4)])


STUBS = ('<UpgradeTemplate id="%s" Type="PLAYER" BuildCost="0" BuildTime="0s" />' % BLOCKER,
         '<UpgradeTemplate id="%s" Type="PLAYER" BuildCost="0" BuildTime="0s" />' % CHOSEN)


def compile_(tag, out):
    stub = SRC / 'mod_b42_stub_upgrades.xml'
    stub.write_text('<?xml version="1.0"?>\n<AssetDeclaration xmlns="uri:ea.com:eala:asset">\n  ' + '\n  '.join(STUBS) + '\n</AssetDeclaration>\n',
                    encoding='utf-8')
    mini = SRC / ('mod_b42_%s.xml' % tag)
    inc = '    <Include type="all" source="mod_b42_stub_upgrades.xml" />\n' + ''.join(
        '    <Include type="all" source="assets/%s" />\n' % f for f in files().values())
    mini.write_text('<?xml version="1.0"?>\n<AssetDeclaration xmlns="uri:ea.com:eala:asset">\n  <Includes>\n'
                    '    <Include type="reference" source="global.xml" />\n    <Include type="reference" source="static.xml" />\n'
                    + inc + '  </Includes>\n</AssetDeclaration>\n', encoding='utf-8')
    try:
        if out.exists(): shutil.rmtree(out)
        out.mkdir(parents=True)
        r = subprocess.run([str(TWBUILD), str(mini), str(out), 'mod.manifest,' + str(BASELINE)], capture_output=True, text=True, cwd=str(TWBUILD.parent))
        (B / 'reports' / ('author-b42-077-%s.log' % tag)).write_text(r.stdout + r.stderr, encoding='utf-8')
        assert r.returncode == 0, (tag, r.stdout[-1500:], r.stderr[-800:])
    finally:
        mini.unlink(missing_ok=True)
        stub.unlink(missing_ok=True)


def main():
    _, a = load(PREV)
    O = {x['name']: x for x in a}
    orig = {}
    for name, f in files().items():
        t = decompile(O[name], PREV)
        orig[name] = t
        (SRC / 'assets' / f).write_text(t, encoding='utf-8', newline='')
    mod = SRC / 'mod.xml'
    mt = mod.read_text(encoding='utf-8')
    assert mt.count(INCLUDE_ANCHOR) == 1
    missing = [f for f in NEW_SOURCES if f'assets/{f}"' not in mt]
    if missing:
        mod.write_text(mt.replace(INCLUDE_ANCHOR, INCLUDE_ANCHOR + ''.join(f'    <Include type="all" source="assets/{f}" />\n' for f in missing)),
                       encoding='utf-8', newline='')
    compile_('control', B / 'compile-112-077-control')
    log = {'powers': {}, 'meshes': {}}
    for name, f in files().items():
        if name.startswith('SpecialPowerTemplate:'):
            new = edit_power(orig[name])
            log['powers'][name] = {'forbidden_before': re.findall(r'<ForbiddenUpgrade>\s*(\S+?)\s*</ForbiddenUpgrade>', orig[name]),
                                   'forbidden_after': re.findall(r'<ForbiddenUpgrade>\s*(\S+?)\s*</ForbiddenUpgrade>', new)}
        else:
            new, info = edit_mesh(orig[name])
            info['unit'] = MESHES[name.split(':', 1)[1]][1]
            log['meshes'][name] = info
        (SRC / 'assets' / f).write_text(new, encoding='utf-8', newline='')
    compile_('new', B / 'compile-112-077')
    (B / 'reports/author-b42-077.json').write_text(json.dumps(log, indent=2))
    print(json.dumps(log, indent=1))


if __name__ == '__main__':
    main()
