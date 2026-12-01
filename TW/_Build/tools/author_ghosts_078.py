"""TW 1.0.1, data build compile-112-078: formation ghosts drawn with a unit's body model.

A formation ghost (the preview drawn while the player drags a formation move) must be a preview mesh: a small mesh drawn with
the preview shader (DefaultW3D*) and the FXFormation atlas. 0.1.16 fixed preview meshes whose UVs left the atlas's tint swatch;
this item fixes the units whose ghost is not a preview mesh at all. Measured on the shipped 077 stream (every GameObject and
every ghost mesh decompiled, tools/validate_ghost_models.py): these units' FORMATION_PREVIEW state names a body model, or a
mod "_FP" mesh that is a copy of the body drawn with the unit shader (Objects*.fx, the skin, its normal map, house colour),
or the main draw has no FORMATION_PREVIEW state at all and so falls back to the body. The owner saw the Hunter Tank's ghost as
a large red sheet; the others have the same cause.

Each ghost is pointed at the stock preview mesh of the nearest stock unit, by the plain name the stock unit itself uses (no
new art; the silhouette is the stock unit's, the size is right). Rank variants follow their base unit. Units without a state
get one on their main draw. The Underminer's radar draw, which ghosts its body sub-model, ghosts FXINVISBONE instead (the stock
way to hide a secondary draw in the ghost). Everything else in each unit is unchanged.

One-time authoring tool, the decompile-and-recompile recipe of the earlier data builds: it decompiles the shipped copies from the 077 stream into _Build/source/assets (so
the source equals what ships), compiles a CONTROL against the shipped stream (which must equal the shipped bytes), applies the
edits and compiles the NEW build. Log: reports/author-ghosts-078.json.
    python author_ghosts_078.py
"""
import json, re, shutil, subprocess
from inventory import B
from stream_io import load
from verify_b07_067 import decompile

SRC = B / 'source'
PREV = B / 'compile-112-077/release-root/data/mod.manifest'
TWBUILD = B / 'tools/runner/TwBuild.exe'

PRED, MAMM, JUGG = 'GUPREDTANK_FP_FS', 'GUMAMM_FP_FS', 'GUBEHEMOTH_FP'                 # Predator, Mammoth, Juggernaut
ORCA, HAMMER, PITBULL = 'GUORCA_FP_FS', 'GUHAMHEAD_FP', 'GUPITBULL_FP_FS'                # Orca, Hammerhead, Pitbull
GMCV, NMCV = 'GUMCV_FP_FS', 'NBMCV_FP'                                                 # the two MCVs (crawler size)
AVATAR, RAIDER, FLAME = 'NUMECH_FP_FS', 'NURADR_FP_FS', 'NUFLAMETANK_FP'               # Avatar, Raider Tank, Flame Tank
VENOM, VERTIGO = 'NUVENOM_FP_FS', 'NUVERT_FP_FS'                                       # Venom (helicopter), Vertigo (jet)
INVIS = 'FXINVISBONE'
RANKS = ('', '_Veteran', '_Heroic', '_Elite')

# unit -> (the ghost model it ships with, the stock preview it gets): swaps in existing FORMATION_PREVIEW states.
SWAP = {'FSC_GDIHunterTank': ('FSC_GUVEHICLEV_SKN', PRED), 'FSC_GDIPaladinTank': ('FSC_GUPREDTANK2_SKN', PRED),
        'FSC_GDIJuggernaught_EP1': ('FSC_GUL_VEHICLEG_SKN', JUGG), 'FSC_GDIMammothTank_EP1': ('FSC_GUL_VEHICLED_SKN', MAMM),
        'FSC_GDIArcus': ('FSC_GUX_AIRCRAFTS_SKN', ORCA), 'FSC_GDIOrca_EP1': ('FSC_GUM_AIRCRAFTA_FP', ORCA),
        'FSC_GDIPaladin': ('FSC_GUM_AIRCRAFTP_FP', ORCA), 'FSC_GDIHurricane': ('FSC_GUS_AIRCRAFTC_FP', ORCA),
        'FSC_GDIHammerhead_EP1': ('FSC_GUM_AIRCRAFTQ_FP', HAMMER),
        'FSC_GDIDefensiveCrawler': ('FSC_GUX_CRAWLERA_SKN', GMCV), 'FSC_GDIOffensiveCrawler': ('FSC_GUX_CRAWLERB_SKN', GMCV),
        'FSC_GDISupportCrawler': ('FSC_GUX_CRAWLERC_FP', GMCV),
        'FSC_NODDefensiveCrawler': ('FSC_NUX_CRAWLERA_SKN', NMCV), 'FSC_NODOffensiveCrawler': ('FSC_NUX_CRAWLERB_SKN', NMCV),
        'FSC_NODSupportCrawler': ('FSC_NUX_CRAWLERC_FP', NMCV),
        'FSC_NODCenturion': ('FSC_NUVEHICLEV_SKN', AVATAR), 'FSC_NODMontauk': ('FSC_NUMONTAUK_SKN', RAIDER),
        'FSC_NODCobra': ('FSC_NUM_AIRCRAFTD_FP', VENOM), 'FSC_NODHarpy': ('FSC_NUS_AIRCRAFTL_FP', VENOM),
        'FSC_NODSalamander': ('FSC_NUL_AIRCRAFTK_FP', VERTIGO), 'FSC_NODBasilisk': ('FSC_NUL_AIRCRAFTN_FP', VERTIGO),
        # the Underminer's radar draw: hidden in the ghost (its main draw gets a state, below)
        'FSC_NODUnderminer': ('FSC_NUL_VEHICLEY_RADAR_SKN_EP', INVIS)}
for r in RANKS:
    SWAP['FSC_GDIRhino' + r] = ('FSC_GUL_VEHICLEAG_SKN', PRED)
    SWAP['FSC_GDIThunderhead' + r] = ('FSC_GUL_VEHICLEJ_SKN', PRED)
# unit -> the stock preview its main draw gets in a new FORMATION_PREVIEW state (the main draw has none).
ADD = {'FSC_NODUnderminer': RAIDER, 'FSC_NODEiffel': AVATAR, 'FSC_NODFlameTank_EP1': FLAME, 'FSC_NODScorpionTank_EP1': RAIDER,
       'FSC_NODWidow': RAIDER, 'FSC_GDIShockwave': PRED, 'FSC_GDISheppardTank': PRED, 'FSC_GDIBulldog': PITBULL,
       'FSC_GDIMastodon': MAMM,
       # the Support Crawler while it flies to its deploy spot (selectable, movable)
       'FSC_GDISupportCrawler_VehicleToStructureAircraft': GMCV, 'FSC_NODSupportCrawler_VehicleToStructureAircraft': NMCV}
UNITS = sorted(set(SWAP) | set(ADD))
DRAW = re.compile(r'(<(\w+Draw)\b[^>]*>)(.*?)(</\2>)', re.S)
STATE = re.compile(r'<ModelConditionState\b[^>]*>.*?</ModelConditionState>', re.S)


def source_file(unit):
    hits = [f for f in (SRC / 'assets').glob('GameObject_*.xml') if re.search(r'<GameObject\b[^>]*\bid="%s"' % re.escape(unit), f.read_text(encoding='utf-8', errors='replace'))]
    assert len(hits) == 1, (unit, hits)
    assert len(re.findall(r'<GameObject\b', hits[0].read_text(encoding='utf-8', errors='replace'))) == 1, hits[0]
    return hits[0].name


def is_ghost(state):
    head = state[:state.index('>')]
    return 'FORMATION_PREVIEW' in head


def edit(unit, xml):
    log = {}
    if unit in SWAP:
        old, new = SWAP[unit]
        n = 0
        def fix(m):
            nonlocal n
            st = m.group(0)
            if not is_ghost(st): return st
            st2, k = re.subn(r'(<Model\s+Name=")%s(")' % re.escape(old), r'\g<1>%s\g<2>' % new, st)
            n += k
            return st2
        xml = STATE.sub(fix, xml)
        assert n == 1, (unit, 'the ghost model must be named once', old, n)
        log['ghost'] = [old, new]
    if unit in ADD:
        new = ADD[unit]
        def add(m):
            if add.done: return m.group(0)
            body = m.group(3)
            states = STATE.findall(body)
            default = [s for s in states if 'PARSE_DEFAULT' in s[:s.index('>')] and re.search(r'<Model\s+Name="[^"]+"', s)]
            if not default: return m.group(0)
            assert not any(is_ghost(s) for s in states), (unit, 'the main draw already has a ghost state')
            d = default[0]
            open_tag = d[:d.index('>') + 1]
            assert open_tag.count('ParseCondStateType="PARSE_DEFAULT"') == 1, open_tag
            # Written in the decompiler's layout (one attribute per line), so the source reads back exactly as compiled.
            attr = re.search(r'\n([ \t]*)ParseCondStateType="PARSE_DEFAULT"', open_tag)
            attr_ind = attr.group(1) if attr else ' '
            ghost_tag = open_tag.replace('ParseCondStateType="PARSE_DEFAULT"', 'ParseCondStateType="PARSE_NORMAL"\n' + attr_ind + 'ConditionsYes="FORMATION_PREVIEW"')
            ghost_tag = ghost_tag.replace('RetainSubObjects="True"', 'RetainSubObjects="False"')   # as every stock ghost state
            model = re.search(r'<Model\s+Name="[^"]+"[^>]*/>', d).group(0)
            model = re.sub(r'Name="[^"]+"', 'Name="%s"' % new, model)
            indent = re.search(r'\n([ \t]*)' + re.escape(d[:20]), body)
            ind = indent.group(1) if indent else '        '
            block = ghost_tag + '\n' + ind + '\t' + model + '\n' + ind + '</ModelConditionState>'
            add.done = True
            add.main = default[0][:80]
            return m.group(1) + body.replace(d, d + '\n' + ind + block, 1) + m.group(4)
        add.done = False
        xml = DRAW.sub(add, xml, count=0)
        assert add.done, (unit, 'no main draw with a default model')
        log['added_ghost'] = new
    return xml, log


def compile_(tag, out, files):
    mini = SRC / ('mod_ghosts_%s.xml' % tag)
    inc = ''.join('    <Include type="all" source="assets/%s" />\n' % f for f in files)
    mini.write_text('<?xml version="1.0"?>\n<AssetDeclaration xmlns="uri:ea.com:eala:asset">\n  <Includes>\n'
                    '    <Include type="reference" source="global.xml" />\n    <Include type="reference" source="static.xml" />\n'
                    + inc + '  </Includes>\n</AssetDeclaration>\n', encoding='utf-8')
    try:
        if out.exists(): shutil.rmtree(out)
        out.mkdir(parents=True)
        # The shipped stream is the base manifest, so every reference resolves to its real type.
        r = subprocess.run([str(TWBUILD), str(mini), str(out), 'mod.manifest,' + str(PREV)], capture_output=True, text=True, cwd=str(TWBUILD.parent))
        (B / 'reports' / ('author-ghosts-078-%s.log' % tag)).write_text(r.stdout + r.stderr, encoding='utf-8')
        assert r.returncode == 0 and 'RESULT True' in r.stdout, (tag, r.stdout[-1500:], r.stderr[-800:])
    finally:
        mini.unlink(missing_ok=True)
        subprocess.run(['git', 'checkout', '-q', '--', 'tools/runner/stringhashes.xml'], cwd=str(B))


def main():
    _, a = load(PREV)
    O = {x['name']: x for x in a}
    files, orig = {}, {}
    for u in UNITS:
        f = source_file(u)
        t = decompile(O['GameObject:' + u], PREV)
        orig[u] = t
        files[u] = f
        (SRC / 'assets' / f).write_text(t, encoding='utf-8', newline='')
    compile_('control', B / 'compile-112-078-control', files.values())
    log = {}
    for u in UNITS:
        new, info = edit(u, orig[u])
        info['source'] = files[u]
        log[u] = info
        (SRC / 'assets' / files[u]).write_text(new, encoding='utf-8', newline='')
    compile_('new', B / 'compile-112-078', files.values())
    (B / 'reports/author-ghosts-078.json').write_text(json.dumps(log, indent=2))
    print(json.dumps(log, indent=1))
    print(len(UNITS), 'units')
    assert len(UNITS) == 40, len(UNITS)


if __name__ == '__main__':
    main()
