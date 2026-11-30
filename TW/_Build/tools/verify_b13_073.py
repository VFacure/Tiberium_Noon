"""Proof for compile-112-073 (B-13, TW 0.1.10): the KW Combat Support Airfield and Air Support Tower are in the TW stream, and nothing else changed.

1. Stream: 073 = 072 (same assets, same order, byte-identical) + the ported assets appended; only the four Support Crawler command sets differ.
2. The four command sets: decompile-and-diff, the only change is the one construct command after the Wall Hub; queue order validator green.
3. Port completeness: every KW-only asset of the airfields' closure is in 073, either recompiled from the KW decompile (W3DMesh, the objects, commands,
   command sets, experience levels, portraits, the GDI select sound) with the TW schema type hash, or as a byte copy of the KW asset whose type hash
   is the TW one (textures, animations, collision boxes, containers, hierarchies, the three portrait atlases under KWAF_ names). The Nod KW-only select
   audio is substituted (NOD_HangarSelect). Every reference of every ported asset resolves in TW stock, the 072 stream or the port.
4. In data the airfields are built, purchasable and functional: the TW decompile of GDIAirSupport / NODAirSupport has the parking/repair behaviour (4 pads),
   the recall command set, the vanilla prerequisite (GDIAirTower / NODHangar), cost 500, a portrait that resolves to a ported atlas; the construct
   commands build them (CONSTRUCTION_YARD_CONSTRUCT); the Support Crawlers (player and AI) offer them; the strings exist.
5. Archive: only data/mod.* and data/mod_l.* differ from 072.
Writes reports/verify-b13-073.json; exit 1 on a failure.
"""
import difflib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from inventory import B
from stream_io import load, key
from addon_io import catalog
import verify_b12_072 as V12
from b12_lib import MERGED

PREV, NEW = B / 'compile-112-072/release-root/data/mod.manifest', B / 'compile-112-073/release-root/data/mod.manifest'
AF = B.parent.parent / '_assets/kw-airfield'
AUTH = json.loads((B / 'reports/author-b13-073.json').read_text(encoding='utf-8'))
BLD = json.loads((B / 'reports/build-b13-073.json').read_text(encoding='utf-8'))
F = ['bin', 'imp', 'relo', 'references', 'type_hash']
SETS = ['FSC_GDISupportCrawler_StructureAircraftCommandSet', 'FR_AI_FSC_GDISupportCrawler_StructureAircraftCommandSet',
        'FSC_NODSupportCrawler_StructureAircraftCommandSet', 'FR_AI_FSC_NODSupportCrawler_StructureAircraftCommandSet']
checks, failed = V12.checks, V12.failed
chk = V12.chk


def main():
    _, old = load(PREV); _, new = load(NEW)
    O = {a['name']: a for a in old}; N = {a['name']: a for a in new}
    chk('072 assets first, same order', [key(a) for a in new[:len(old)]] == [key(a) for a in old], (len(old), len(new)))
    diff = sorted(n for n in O if any(O[n][f] != N[n][f] for f in F))
    chk('only the four Support Crawler command sets changed', diff == sorted('LogicCommandSet:' + s for s in SETS), diff)
    added = [a['name'] for a in new[len(old):]]
    want = sorted(set(BLD['new_assets']) | set(BLD['binary_kw_assets']))
    chk('the appended assets are exactly the port', sorted(added) == want, (len(added), len(want)))
    closure = json.loads((AF / 'closure.json').read_text())
    subst = {'AudioEvent:NOD_AirSupportTower_Select', 'AudioFile:NBAirSu_selecta'}
    expect = (set(closure['recompile']) - subst) | set(closure['binary'])
    have = set(added) | set(N)
    chk('every KW-only asset of the closure is in the stream (the Nod KW select audio substituted)', expect <= have, sorted(expect - have)[:10])
    chk('the three KW portrait atlases are in under their KWAF_ names', all('Texture:KWAF_' + a in N for a in ('PackedImages_028', 'PackedImages_029', 'PackedImages_210')))
    # type hashes: every ported asset carries a type hash the TW stock or the 072 stream already uses for its type
    th = {}
    for a in old: th.setdefault(a['name'].split(':')[0], set()).add(a['type_hash'])
    from port_kw_airfield_073 import tw_manifests, merged, kw_manifests
    tw, _ = merged(tw_manifests())
    for x in tw.values(): th.setdefault(x['name'].split(':')[0], set()).add(x['type_hash'])
    bad = [n for n in added if N[n]['type_hash'] not in th.get(n.split(':')[0], set())]
    chk('every ported asset has the TW schema type hash of its type', not bad, bad[:10])
    # byte copies equal the KW assets
    kw, kwn = merged(kw_manifests())
    _, binm = load(AF / 'bin/kw_airfield.manifest')
    BM = {a['name']: a for a in binm}
    same = [n for n in BLD['binary_kw_assets'] if all(N[n][f] == BM[n][f] for f in ('bin', 'imp', 'relo', 'references', 'type_hash'))]
    chk('the binary KW assets are byte copies', len(same) == len(BLD['binary_kw_assets']), len(same))
    # references
    known = {key(a) for a in new} | set(tw)
    miss = [(n, '%08x:%08x' % tuple(r)) for n in added for r in N[n]['references'] if '%08x:%08x' % tuple(r) not in known]
    chk('every reference of every ported asset resolves', not miss, miss[:10])
    # decompile and diff the command sets; decompile the objects
    names = ['LogicCommandSet:' + s for s in SETS]
    objs = ['GameObject:GDIAirSupport', 'GameObject:NODAirSupport', 'LogicCommand:Command_ConstructGDIAirSupport', 'LogicCommand:Command_ConstructNODAirSupport',
            'LogicCommandSet:GDIAirSupportCommandSet', 'LogicCommandSet:NODAirSupportCommandSet', 'PackedTextureImage:Portrait_AirSupport', 'PackedTextureImage:Portrait_NODAirSupport']
    a_old = V12.bulk(PREV, [O[n] for n in names]); a_new = V12.bulk(NEW, [N[n] for n in names + objs])
    for s in SETS:
        n = 'LogicCommandSet:' + s
        d = V12.changed_lines(a_old[n], a_new[n])
        side = 'GDI' if 'GDI' in s else 'NOD'
        cmd = 'Command_Construct%sAirSupport' % side
        chk(f'{s}: only {cmd} added', [(op, la, lb) for op, la, lb in d] == [('insert', [], ['<Cmd>%s</Cmd>' % cmd])], d)
        c = re.findall(r'<Cmd>([^<]*)</Cmd>', a_new[n])
        wall = 'Command_ConstructGDIWallHub' if side == 'GDI' else 'Command_NOD_BuildWallHub'
        silo = 'Command_ConstructGDITiberiumSilo' if side == 'GDI' else 'Command_NOD_BuildTiberiumSilo'
        chk(f'{s}: silo, wall hub, airfield together', c.index(cmd) == c.index(wall) + 1 and silo in c, c)
    for side, req, pad in (('GDI', 'GDIAirTower', 'GDI'), ('NOD', 'NODHangar', 'NOD')):
        x = a_new[f'GameObject:{side}AirSupport']
        chk(f'{side}AirSupport decompiles from the TW stream with the TW schema', '<GameObject' in x and f'id="{side}AirSupport"' in x)
        chk(f'{side}AirSupport: parking / repair / rearm pads (2 x 2)', '<ParkingPlaceBehavior' in x and 'NumRows="2"' in x and 'NumCols="2"' in x)
        chk(f'{side}AirSupport: the vanilla prerequisite {req}', f'<RequiredObject>{req}</RequiredObject>' in x)
        chk(f'{side}AirSupport: cost 500, command set {side}AirSupportCommandSet', 'BuildCost="500"' in x and f'CommandSet="{side}AirSupportCommandSet"' in x)
        chk(f'{side}AirSupport: recall command', 'RecallAllAircraft' in a_new[f'LogicCommandSet:{side}AirSupportCommandSet'])
        c = a_new[f'LogicCommand:Command_Construct{side}AirSupport']
        chk(f'Command_Construct{side}AirSupport builds {side}AirSupport', 'CONSTRUCTION_YARD_CONSTRUCT' in c and f'<Object>{side}AirSupport</Object>' in c)
    chk('portraits use the ported atlases', 'KWAF_PackedImages_028' in a_new['PackedTextureImage:Portrait_AirSupport'] and 'KWAF_PackedImages_' in a_new['PackedTextureImage:Portrait_NODAirSupport'])
    chk('the Air Support Tower selects with the TW Hangar sound', 'NOD_HangarSelect' in a_new['GameObject:NODAirSupport'] and 'NOD_AirSupportTower_Select' not in a_new['GameObject:NODAirSupport'])
    # strings
    s = (B / 'compile-112-073/release-root/data/mod.str').read_bytes().decode('latin1')
    for k in AUTH['text_add']:
        chk(f'string {k}', re.search(r'(?m)^' + re.escape(k) + r'\r?\n"', s) is not None)
    # queue validator on the whole stream (merged work folder overlaid by the decompile of every command set / command of 073)
    sets = [a for a in new if a['name'].startswith(('LogicCommandSet:', 'LogicCommand:'))]
    dec = V12.bulk(NEW, sets)
    tmp = Path(tempfile.mkdtemp(prefix='b13q_'))
    try:
        for t_ in ('LogicCommandSet', 'LogicCommand'):
            shutil.copytree(MERGED / t_, tmp / t_)
        for n in json.loads((B / 'reports/build-b12-072.json').read_text())['removed_assets']:
            t_, i_ = n.split(':', 1)
            if t_ in ('LogicCommandSet', 'LogicCommand'): (tmp / t_ / (i_ + '.xml')).unlink(missing_ok=True)
        for n, x in dec.items():
            t_, i_ = n.split(':', 1); (tmp / t_ / (i_ + '.xml')).write_text(x, encoding='utf-8')
        r = subprocess.run([sys.executable, str(B.parent / 'tools/validate_queue_order.py'), str(tmp)], capture_output=True, text=True)
        chk('validate_queue_order on the decompile of the new stream', r.returncode == 0, r.stdout[-1500:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    rows_o = catalog(B / 'ai-candidates/compile-112-072.big'); rows_n = catalog(B / 'ai-candidates/compile-112-073.big')
    chk('archive: same entries', [r['name'] for r in rows_o] == [r['name'] for r in rows_n])
    chk('archive: only data/mod.* and data/mod_l.* differ', all(e.startswith(('data/mod.', 'data/mod_l.')) for e in BLD['entries_changed']), BLD['entries_changed'])
    (B / 'reports/verify-b13-073.json').write_text(json.dumps({'checks': checks, 'failed': failed}, indent=1))
    print(f'{len(checks) - len(failed)}/{len(checks)} checks pass')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
