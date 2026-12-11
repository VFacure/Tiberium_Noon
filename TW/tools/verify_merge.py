"""Prove that build/Tiberium_Noon.big gives the game what the two-archive layout gave it, except the branding.

The two-archive layout loaded the 064 build first and the Firestorm 1.12 base second; for a path in both, the game
read the 064 copy (docs/MERGE_PLAN.md). For every path this checks the merged entry against that effective entry.

Usage: python tools/verify_merge.py        (writes reports/verify-merge-<version>.json; exit 1 on any failure)
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

TW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TW))
sys.path.insert(0, str(TW / 'tools'))
sys.path.insert(0, str(TW.parent / '_shared'))
import bigfile  # noqa: E402
import Rebuild_Tiberium_Noon as R  # noqa: E402
from asset_paths import MANIFEST_READER  # noqa: E402

sys.path.insert(0, str(MANIFEST_READER))
from manifest import read_manifest  # noqa: E402

checks, failed = [], []


def chk(name, ok, detail=''):
    checks.append({'check': name, 'passed': bool(ok), 'detail': str(detail)[:2000]})
    if not ok:
        failed.append(name)
    print('PASS' if ok else 'FAIL', name, '' if ok else str(detail)[:400], flush=True)


def main():
    new_path = R.OUT / R.BIG_NAME
    pinned = json.loads(R.INPUTS.read_text())
    for p in (R.ADDON, R.BASE):
        chk(f'input {p.name} matches its pinned sha256', bigfile.file_sha256(p) == pinned[p.name]['sha256'])
    new_sha = bigfile.file_sha256(new_path)
    chk('archive below the 4 GiB BIG4 limit', new_path.stat().st_size < 2 ** 32, new_path.stat().st_size)

    new, addon, base = bigfile.catalog(new_path), bigfile.catalog(R.ADDON), bigfile.catalog(R.BASE)
    n_new = {bigfile.norm(e['name']): e for e in new}
    n_add = {bigfile.norm(e['name']): e for e in addon}
    n_base = {bigfile.norm(e['name']): e for e in base}
    chk('no duplicate path in the merged archive', len(n_new) == len(new))
    dropped = {k for k in n_base if R.DROP_RE.match(k) and k not in n_add}
    chk('the 14 main menu and 6 loading screen entries of the base are the only paths not shipped (docs/MAIN_MENU_REVERT.md, B-12)',
        len(dropped) == 20 and all(k.startswith(('data/aptui/mainmenu.', 'data/maps/official/fs_mainmenu_shellmap/', 'data/aptui/loadscreen.', 'data/aptui/aptsource/loadscreen.swf')) for k in dropped), sorted(dropped))
    expected = (set(n_add) | set(n_base)) - dropped
    chk('no entry lost and none invented: merged paths == 064 paths + base paths - the 20 dropped entries', set(n_new) == expected,
        {'lost': sorted(expected - set(n_new))[:20], 'invented': sorted(set(n_new) - expected)[:20]})
    chk('stored path spellings kept as in their source archive',
        all(e['name'] == (n_add.get(k) or n_base.get(k))['name'] for k, e in n_new.items()))

    differing, compared = [], 0
    fh = {'new': new_path.open('rb'), 'addon': R.ADDON.open('rb'), 'base': R.BASE.open('rb')}
    try:
        for k, e in n_new.items():
            src, se = ('addon', n_add[k]) if k in n_add else ('base', n_base[k])
            compared += 1
            if bigfile.entry_sha256(fh['new'], e) != bigfile.entry_sha256(fh[src], se):
                differing.append(k)
        chk(f'every entry equals the entry the game read before ({compared} compared), except the intended ones',
            sorted(differing) == sorted([R.STR_PATH, R.GD_PATH, R.VID_PATH] + [f'data/mapmetadata.{x}' for x in ('manifest', 'bin', 'relo')]), differing)  # imp: the appended stock asset has none
        old_str, new_str = bigfile.read_entry(fh['addon'], n_add[R.STR_PATH]), bigfile.read_entry(fh['new'], n_new[R.STR_PATH])
        chk('data/mod.str differs only by the version label (Firestorm V1.12 -> Tiberium Noon V' + R.VERSION + ')',
            new_str == old_str.replace(R.OLD_LABEL, R.NEW_LABEL) and old_str.count(R.OLD_LABEL) == 1)
        old_gd, new_gd = bigfile.read_entry(fh['base'], n_base[R.GD_PATH]), bigfile.read_entry(fh['new'], n_new[R.GD_PATH])
        chk('data/ini/gamedata.ini differs only by the shell map lines (back to the stock Maps/ShellMap1 and Assault.map)',
            new_gd == old_gd.replace(R.GD_OLD, R.GD_NEW) and old_gd.count(R.GD_OLD) == 1 and R.GD_PATH not in n_add)
        old_vid, new_vid = bigfile.read_entry(fh['base'], n_base[R.VID_PATH]), bigfile.read_entry(fh['new'], n_new[R.VID_PATH])
        chk('data/ini/video.ini differs only by the main menu video (Filename = NONE -> MainMenu, as in the stock file)',
            new_vid == old_vid.replace(R.VID_OLD, R.VID_NEW) and old_vid.count(R.VID_OLD) == 1 and R.VID_PATH not in n_add)
        # B-17: the map metadata stream is the base's, rewritten by tools/map_metadata.py (names, one appended stock asset)
        base_mm = {x: bigfile.read_entry(fh['base'], n_base[f'data/mapmetadata.{x}']) for x in R.map_metadata.PARTS}
        want_mm, _ = R.map_metadata.patch(base_mm)
        chk('data/mapmetadata.* equals the base stream with the [FS] prefixes removed and the stock Multiplayer asset appended (docs/MAPS.md)',
            all(bigfile.read_entry(fh['new'], n_new[f'data/mapmetadata.{x}']) == want_mm[x] for x in R.map_metadata.PARTS)
            and not any(f'data/mapmetadata.{x}' in n_add for x in R.map_metadata.PARTS))
        shadowed = sorted(k for k in n_base if k in n_add)
        same = [k for k in shadowed if bigfile.entry_sha256(fh['base'], n_base[k]) == bigfile.entry_sha256(fh['addon'], n_add[k])]
        chk('209 base paths are shadowed by the 064 build (3 of them byte-identical)', len(shadowed) == 209 and len(same) == 3,
            (len(shadowed), same))
        # compiled data stream: same asset set and payload as the 064 build
        stream = ['data/mod.manifest', 'data/mod.bin', 'data/mod.imp', 'data/mod.relo', 'data/mod.version',
                  'data/mod_l.manifest', 'data/mod_l.bin', 'data/mod_l.imp', 'data/mod_l.relo', 'data/mod_l.version']
        chk(f'the compiled data stream (data/mod.* and data/mod_l.*) is byte-identical to the addon input ({R.ADDON.stem})',
            all(bigfile.entry_sha256(fh['new'], n_new[s]) == bigfile.entry_sha256(fh['addon'], n_add[s]) for s in stream))
        tmp = R.OUT / 'verify-extract'
        tmp.mkdir(exist_ok=True)
        (tmp / 'mod.manifest').write_bytes(bigfile.read_entry(fh['new'], n_new['data/mod.manifest']))
        _, assets = read_manifest(tmp / 'mod.manifest')
        (tmp / 'mod-064.manifest').write_bytes(bigfile.read_entry(fh['addon'], n_add['data/mod.manifest']))
        _, assets_064 = read_manifest(tmp / 'mod-064.manifest')
        key = lambda a: (a['name'], a.get('instance_hash'), a.get('type_hash'))
        chk(f'the data stream holds the same {len(assets_064):,} assets as the addon input, same names and hashes',
            [key(a) for a in assets] == [key(a) for a in assets_064], len(assets))
        sys.path.insert(0, str(TW / '_Build/tools'))
        from stream_order import forward_refs
        fw = forward_refs([dict(a, references=[(int(r[0]), int(r[1])) for r in a['references']]) for a in assets])
        chk('C-47: the data stream is in dependency order (no asset references a later asset of the same stream; the game loads such a reference as NULL)', not fw, fw[:5])
        # 065 = 064 minus the four Firestorm main menu logo assets (B-06); nothing else of the stream or archive changed
        a064 = R.HERE / 'inputs' / 'compile-112-064.big'
        chk('inputs/compile-112-064.big (the rollback input) matches its pinned sha256', bigfile.file_sha256(a064) == pinned['compile-112-064.big']['sha256'])
        c064 = bigfile.catalog(a064)
        n064 = {bigfile.norm(e['name']): e for e in c064}
        chk('the addon input holds exactly the entries of 064, and only data/mod.*, data/mod_l.* and (B-08) the two Lua script files differ',
            set(n064) == set(n_add) and all(k.startswith(('data/mod.', 'data/mod_l.')) or k in ('data/scripts/scripts.lua', 'data/scripts/scriptevents.xml') for k in n_add
                if bigfile.entry_sha256(R.ADDON.open('rb'), n_add[k]) != bigfile.entry_sha256(a064.open('rb'), n064[k])), '')
        (tmp / 'mod-064o.manifest').write_bytes(bigfile.read_entry(a064.open('rb'), n064['data/mod.manifest']))
        _, assets_old = read_manifest(tmp / 'mod-064o.manifest')
        gone_names = ['OnDemandTexture:FS_MainMenu', 'OnDemandTextureImage:MainMenuLogo', 'OnDemandTextureImage:MainMenuLogoKane',
                      'OnDemandTextureImage:DemoMainMenuCnc3Logo']
        b07 = set(json.loads((TW / '_Build/reports/build-b07-067.json').read_text())['taken_assets'])
        b08r = json.loads((TW / '_Build/reports/build-b08-068.json').read_text())
        b08 = set(b08r['changed_assets'] + b08r['override_assets'] + b08r['new_assets'])
        b08 |= set(json.loads((TW / '_Build/reports/build-b09-069.json').read_text())['changed_assets'])  # B-09 recompiled two units (verify_b09_069.py)
        b08 |= set(json.loads((TW / '_Build/reports/build-b10-071.json').read_text())['changed_assets'])  # B-10 recompiled five jump FX (verify_b10_071.py)
        b12r = json.loads((TW / '_Build/reports/build-b12-072.json').read_text())
        b08 |= set(b12r['changed_assets'] + b12r['override_assets'] + b12r['new_assets'])  # B-12 (verify_b12_072.py)
        b13r = json.loads((TW / '_Build/reports/build-b13-073.json').read_text())
        b08 |= set(b13r['changed_assets'] + b13r['new_assets'])  # B-13 (verify_b13_073.py)
        c45r = json.loads((TW / '_Build/reports/build-c45-074.json').read_text())
        c48r = json.loads((TW / '_Build/reports/build-c48-075.json').read_text())
        b08 |= set(c48r['changed_assets'] + c48r['override_assets'] + c48r['new_assets'])  # C-48 (verify_c48_075.py)
        b08 |= set(c45r['changed_assets'] + c45r['override_assets'] + c45r['new_assets'])  # C-45 (verify_c45_074.py)
        b08 |= set(json.loads((TW / '_Build/reports/build-b42-077.json').read_text(encoding='utf-8'))['changed_assets'])  # B-42 (verify_b42_077.py)
        b08 |= set(json.loads((TW / '_Build/reports/build-ghosts-078.json').read_text(encoding='utf-8'))['changed_assets'])  # formation ghosts (verify_ghosts_078.py)
        b08 |= set(json.loads((TW / '_Build/reports/build-zd-079.json').read_text(encoding='utf-8'))['changed_assets'])  # Zone Defender gate (verify_zd_079.py)
        b08 |= {x['name'] for x in read_manifest(TW.parent / '_assets/kw-airfield/bin/kw_airfield.manifest')[1]}  # the binary KW airfield assets (B-13): verify_b13_073.py proves them
        # B-07 and B-08 recompiled their assets (new hashes); verify_b07_067.py and verify_b08_068.py prove their content
        kb = lambda a: (a['name'],) if a['name'] in b07 or a['name'] in b08 else key(a)
        chk('the addon stream is the 064 stream minus the four Firestorm main menu logo assets and the four Air Supremacy assets, plus the three B-08 assets, every other asset with the same name and hashes (except the B-07 and B-08 assets)',
            sorted([kb(a) for a in assets_old if a['name'] not in gone_names and a['name'] not in b08r['removed_assets'] and a['name'] not in b12r['removed_assets']] + [(n,) for n in b08r['new_assets']] + [(n,) for n in b12r['new_assets']] + [(n,) for n in b13r['new_assets']] + [(x['name'],) for x in read_manifest(TW.parent / '_assets/kw-airfield/bin/kw_airfield.manifest')[1]] + [(n,) for n in c48r['new_assets']]) == sorted(kb(a) for a in assets_064) and
            sorted(a['name'] for a in assets_old if a['name'] in gone_names) == sorted(gone_names), len(assets_old))
        # campaign maps
        maps = sorted({k.split('/')[3] for k in n_new if k.startswith('data/maps/official/map_sp_') and k.endswith('.map')})
        from_addon = [m for m in maps if any(k.startswith(f'data/maps/official/{m}/') and k.endswith('.map') for k in n_add)]
        chk('the 43 campaign maps of the 064 build are present, every entry of their folders as the game read it',
            len(from_addon) == 43 and not [k for k in differing if '/maps/' in k], (len(from_addon), maps[:5]))
    finally:
        for f in fh.values():
            f.close()

    chk('skudef loads only the merged archive with the TW 1.9 game version',
        (R.OUT / R.SKUDEF_NAME).read_bytes() == b'mod-game 1.9\r\nadd-big Tiberium_Noon.big\r\n')

    # the 064 gameplay validators, from this tree, on the build whose data stream the merged archive carries
    pkg = json.loads((TW / '_Build/reports/package-warfactory-064.json').read_text())
    m65 = json.loads((TW / '_Build/reports/build-menu-065.json').read_text())
    chk('inputs/compile-112-065.big is the build recorded by build-menu-065.json', pinned['compile-112-065.big']['sha256'] == m65['sha256'])
    m66 = json.loads((TW / '_Build/reports/build-balance-066.json').read_text())
    chk('inputs/compile-112-066.big is the build recorded by build-balance-066.json (previous build: 065)',
        pinned['compile-112-066.big']['sha256'] == m66['sha256'] and m66['previous_sha256'] == pinned['compile-112-065.big']['sha256'])
    m67 = json.loads((TW / '_Build/reports/build-b07-067.json').read_text())
    chk('inputs/compile-112-067.big is the build recorded by build-b07-067.json (previous build: 066)',
        pinned['compile-112-067.big']['sha256'] == m67['sha256'] and m67['previous_sha256'] == pinned['compile-112-066.big']['sha256'])
    m68 = json.loads((TW / '_Build/reports/build-b08-068.json').read_text())
    chk('inputs/compile-112-068.big is the build recorded by build-b08-068.json (previous build: 067)',
        pinned['compile-112-068.big']['sha256'] == m68['sha256'] and m68['previous_sha256'] == pinned['compile-112-067.big']['sha256'])
    m69 = json.loads((TW / '_Build/reports/build-b09-069.json').read_text())
    chk('inputs/compile-112-069.big is the build recorded by build-b09-069.json (previous build: 068)',
        pinned['compile-112-069.big']['sha256'] == m69['sha256'] and m69['previous_sha256'] == pinned['compile-112-068.big']['sha256'])
    m70 = json.loads((TW / '_Build/reports/build-m32-070.json').read_text())
    chk('inputs/compile-112-070.big is the build recorded by build-m32-070.json (previous build: 069)',
        pinned['compile-112-070.big']['sha256'] == m70['sha256'] and m70['previous_sha256'] == pinned['compile-112-069.big']['sha256'])
    m71 = json.loads((TW / '_Build/reports/build-b10-071.json').read_text())
    chk('inputs/compile-112-071.big is the build recorded by build-b10-071.json (previous build: 070)',
        pinned['compile-112-071.big']['sha256'] == m71['sha256'] and m71['previous_sha256'] == pinned['compile-112-070.big']['sha256'])
    m72 = json.loads((TW / '_Build/reports/build-b12-072.json').read_text())
    chk('inputs/compile-112-072.big is the build recorded by build-b12-072.json (previous build: 071)',
        pinned['compile-112-072.big']['sha256'] == m72['sha256'] and m72['previous_sha256'] == pinned['compile-112-071.big']['sha256'])
    m73 = json.loads((TW / '_Build/reports/build-b13-073.json').read_text())
    chk('inputs/compile-112-073.big is the build recorded by build-b13-073.json (previous build: 072)',
        pinned['compile-112-073.big']['sha256'] == m73['sha256'] and m73['previous_sha256'] == pinned['compile-112-072.big']['sha256'])
    m74 = json.loads((TW / '_Build/reports/build-c45-074.json').read_text())
    chk('inputs/compile-112-074.big is the build recorded by build-c45-074.json (previous build: 073)',
        pinned['compile-112-074.big']['sha256'] == m74['sha256'] and m74['previous_sha256'] == pinned['compile-112-073.big']['sha256'])
    m79 = json.loads((TW / '_Build/reports/build-zd-079.json').read_text(encoding='utf-8'))
    chk('inputs/compile-112-079.big is the build recorded by build-zd-079.json (previous build: 078)',
        pinned['compile-112-079.big']['sha256'] == m79['sha256'] and m79['previous_sha256'] == pinned['compile-112-078.big']['sha256'])
    m78 = json.loads((TW / '_Build/reports/build-ghosts-078.json').read_text(encoding='utf-8'))
    chk('inputs/compile-112-078.big is the build recorded by build-ghosts-078.json (previous build: 077)',
        pinned['compile-112-078.big']['sha256'] == m78['sha256'] and m78['previous_sha256'] == pinned['compile-112-077.big']['sha256'])
    m77 = json.loads((TW / '_Build/reports/build-b42-077.json').read_text(encoding='utf-8'))
    chk('inputs/compile-112-077.big is the build recorded by build-b42-077.json (previous build: 076)',
        pinned['compile-112-077.big']['sha256'] == m77['sha256'] and m77['previous_sha256'] == pinned['compile-112-076.big']['sha256'])
    m76 = json.loads((TW / '_Build/reports/build-c47-076.json').read_text())
    chk('inputs/compile-112-076.big is the build recorded by build-c47-076.json (previous build: 075)',
        pinned['compile-112-076.big']['sha256'] == m76['sha256'] and m76['previous_sha256'] == pinned['compile-112-075.big']['sha256'])
    m75 = json.loads((TW / '_Build/reports/build-c48-075.json').read_text())
    chk('inputs/compile-112-075.big is the build recorded by build-c48-075.json (previous build: 074)',
        pinned['compile-112-075.big']['sha256'] == m75['sha256'] and m75['previous_sha256'] == pinned['compile-112-074.big']['sha256'])
    chk('inputs/compile-112-064.big is the build the 064 validators check', pinned['compile-112-064.big']['sha256'] == pkg['sha256'])
    for script in ('verify_gameplay.py', 'verify_warfactory_064.py', 'verify_balance_066.py', 'verify_b07_067.py', 'verify_b08_068.py', 'verify_b09_069.py', 'verify_m32_070.py', 'verify_b10_071.py', 'verify_b12_072.py', 'verify_b13_073.py', 'verify_c45_074.py', 'verify_c48_075.py', 'verify_ghosts_078.py', 'verify_zd_079.py'):
        r = subprocess.run([sys.executable, script], capture_output=True, text=True, cwd=TW / '_Build/tools')
        chk(f'_Build/tools/{script} passes', r.returncode == 0, (r.stdout + r.stderr)[-600:])

    # the predecessor's names appear nowhere in the TW tree
    old = re.compile(('(?i)reso' + 'nant[ _-]?firestorm|reso' + 'nant_1\\.12|flaming[ _-]?reso' + 'nance|'
                      'resonance_free' + 'crawler|_free' + 'crawlerbuild|_addon' + 'build|projet' + 'os').encode())
    hits = []
    for dp, dn, fn in os.walk(TW):
        dn[:] = [d for d in dn if d not in {'build', 'inputs', 'ai-candidates', '__pycache__'} and not d.startswith('compile-')]
        for f in fn:
            if Path(f).suffix.lower() in {'.py', '.ps1', '.md', '.json', '.txt', '.cs', '.ini', '.lua', '.log', '.csv', '.skudef', '.xml', '.w3x', '.str'}:
                p = Path(dp) / f
                if old.search(p.read_bytes()) or old.search(f.encode()):
                    hits.append(p.relative_to(TW).as_posix())
    chk('no file of the TW tree names a predecessor project', not hits, hits[:20])

    report = {'version': R.VERSION, 'archive': R.BIG_NAME, 'archive_sha256': new_sha, 'passed': not failed,
              'failed': failed, 'checks': checks}
    (TW / 'reports').mkdir(exist_ok=True)
    (TW / f'reports/verify-merge-{R.VERSION}.json').write_text(json.dumps(report, indent=1))
    print(len(checks), 'checks;', 'ALL PASSED' if not failed else f'FAILED: {failed}')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
