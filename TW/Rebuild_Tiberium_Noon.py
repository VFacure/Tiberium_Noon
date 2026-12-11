"""Build Tiberium Noon (TW): one standalone Tiberium_Noon.big and its "Tiberium Noon_<version>.skudef".

Inputs (read-only, in inputs/):
  compile-112-064.big  the final stable addon build (v1.12-r11 of the predecessor project)
  Firestorm_1.12.big   the Firestorm 1.12 base archive

Merge rule (docs/MERGE_PLAN.md): the old launcher loaded the addon archive first and the base second, and for a path
present in both the game reads the addon's copy. The merged archive therefore holds every addon entry, in addon
order, followed by every base entry whose path the addon does not have, in base order. The only intended byte change
is the version label in data/mod.str (the in-game mod name).

Usage:  python Rebuild_Tiberium_Noon.py            build into build/ and verify the round trip
        python Rebuild_Tiberium_Noon.py --plan     print the merge plan only
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'tools'))
import bigfile  # noqa: E402
import map_metadata  # noqa: E402

VERSION = '1.0.2'
ADDON = HERE / 'inputs' / 'compile-112-079.big'
BASE = HERE / 'inputs' / 'Firestorm_1.12.big'
INPUTS = HERE / 'inputs' / 'INPUTS.json'
OUT = HERE / 'build'
BIG_NAME = 'Tiberium_Noon.big'
# The launcher reads the skudef file name as <mod name>_<mod version>, so the name holds no underscore.
SKUDEF_NAME = f'Tiberium Noon_{VERSION}.skudef'
SKUDEF = f'mod-game 1.9\r\nadd-big {BIG_NAME}\r\n'.encode('ascii')

STR_PATH = 'data/mod.str'
OLD_LABEL = b'Version:Format2\r\n" Firestorm V1.12"\r\nEnd'
NEW_LABEL = f'Version:Format2\r\n" Tiberium Noon V{VERSION}"\r\nEnd'.encode('ascii')


# Main menu revert (docs/MAIN_MENU_REVERT.md): the base archive's custom main menu screen and its background map are not
# shipped, so the stock game files take over; gamedata.ini points back at the stock shell map.
# Loading screen revert (B-12, 0.1.9): the base's skirmish battle loading screen with the custom backdrop (data/aptui/loadscreen.*,
# its .version and the SWF source) is not shipped either, so the stock loadscreen (1.0 Apt.big, patch5 loadscreen_5) takes over.
DROP_RE = re.compile(r'^data/(aptui/mainmenu\.[a-z]+|maps/official/fs_mainmenu_shellmap/.+|aptui/loadscreen\.[a-z]+|aptui/aptsource/loadscreen\.swf)$')
GD_PATH = 'data/ini/gamedata.ini'
GD_OLD = (b'  ShellMapName = Data\\maps\\official\\FS_MainMenu_Shellmap\\FS_MainMenu_Shellmap.map\r\n'
          b'  MapName = FS_MainMenu_Shellmap.map\r\n')
GD_NEW = (b'  ShellMapName = Maps\\ShellMap1\\ShellMap1.map\r\n'
          b'  MapName = Assault.map\r\n')


# The base's video.ini switches the main menu background video off (Filename = NONE); the stock file plays MainMenu.
VID_PATH = 'data/ini/video.ini'
VID_OLD = b'Video MainMenu\r\n\tFilename = NONE\r\n'
VID_NEW = b'Video MainMenu\r\n\tFilename = MainMenu\r\n'


def restore_menu_video(data):
    if data.count(VID_OLD) != 1:
        raise SystemExit(f'{VID_PATH}: expected exactly one Video MainMenu block with Filename = NONE')
    return data.replace(VID_OLD, VID_NEW)


def restore_shellmap(data):
    if data.count(GD_OLD) != 1:
        raise SystemExit(f'{GD_PATH}: expected exactly one shell map block')
    return data.replace(GD_OLD, GD_NEW)


def brand(data):
    """The one intended change: the version label shown in game names Tiberium Noon."""
    if data.count(OLD_LABEL) != 1:
        raise SystemExit(f'{STR_PATH}: expected exactly one version label {OLD_LABEL!r}')
    return data.replace(OLD_LABEL, NEW_LABEL)


def check_inputs():
    pinned = json.loads(INPUTS.read_text())
    for p in (ADDON, BASE):
        rec = pinned[p.name]
        if p.stat().st_size != rec['bytes']:
            raise SystemExit(f'{p.name}: size {p.stat().st_size} != pinned {rec["bytes"]}')
        got = bigfile.file_sha256(p)
        if got != rec['sha256']:
            raise SystemExit(f'{p.name}: sha256 {got} != pinned {rec["sha256"]}')
        print(f'input ok  {p.name}  {got}')


DROPPED = []


def plan():
    addon, base = bigfile.catalog(ADDON), bigfile.catalog(BASE)
    seen = {bigfile.norm(e['name']) for e in addon}
    if len(seen) != len(addon):
        raise SystemExit('addon archive has duplicate paths')
    rows = [{'name': e['name'], 'from': 'addon', 'entry': e} for e in addon]
    shadowed = []
    for e in base:
        if DROP_RE.match(bigfile.norm(e['name'])):
            DROPPED.append(e['name'])
            continue
        if bigfile.norm(e['name']) in seen:
            shadowed.append(e['name'])
        else:
            rows.append({'name': e['name'], 'from': 'base', 'entry': e})
    return rows, shadowed, addon, base


def main():
    rows, shadowed, addon, base = plan()
    print(f'addon entries {len(addon)}, base entries {len(base)}, base entries shadowed by the addon {len(shadowed)}')
    print(f'merged entries {len(rows)} = {len(addon)} addon + {len(rows) - len(addon)} base-only')
    if '--plan' in sys.argv:
        return
    check_inputs()
    src = {'addon': ADDON, 'base': BASE}
    with ADDON.open('rb') as f:
        mod_str = next(r for r in rows if bigfile.norm(r['name']) == STR_PATH and r['from'] == 'addon')
        branded = brand(bigfile.read_entry(f, mod_str['entry']))
    gd = next(r for r in rows if bigfile.norm(r['name']) == GD_PATH)
    assert gd['from'] == 'base'
    with BASE.open('rb') as f:
        gd_new = restore_shellmap(bigfile.read_entry(f, gd['entry']))
    vid = next(r for r in rows if bigfile.norm(r['name']) == VID_PATH)
    assert vid['from'] == 'base'
    with BASE.open('rb') as f:
        vid_new = restore_menu_video(bigfile.read_entry(f, vid['entry']))
    patched = {id(mod_str): branded, id(gd): gd_new, id(vid): vid_new}
    # B-17 (0.1.14): the skirmish map list. The base's data/mapmetadata.* hides the stock maps and prefixes its names with [FS].
    mm = {p: next(r for r in rows if bigfile.norm(r['name']) == f'data/mapmetadata.{p}') for p in map_metadata.PARTS}
    assert all(r['from'] == 'base' for r in mm.values())
    with BASE.open('rb') as f:
        mm_new, mm_report = map_metadata.patch({p: bigfile.read_entry(f, r['entry']) for p, r in mm.items()})
    for p, r in mm.items():
        patched[id(r)] = mm_new[p]
    spec = []
    for r in rows:
        e = r['entry']
        spec.append((r['name'], patched[id(r)] if id(r) in patched else (str(src[r['from']]), e['offset'], e['size'])))
    OUT.mkdir(exist_ok=True)
    dest = OUT / BIG_NAME
    print(f'writing {dest} ...')
    bigfile.write(dest, spec)
    (OUT / SKUDEF_NAME).write_bytes(SKUDEF)

    # Round trip: every entry of the written archive equals its source entry (or the branded mod.str).
    print('verifying the round trip ...')
    written = bigfile.catalog(dest)
    assert [w['name'] for w in written] == [r['name'] for r in rows]
    handles = {k: p.open('rb') for k, p in src.items()}
    entries = []
    try:
        with dest.open('rb') as out:
            for w, r in zip(written, rows):
                got = bigfile.entry_sha256(out, w)
                if id(r) in patched:
                    import hashlib
                    want = hashlib.sha256(patched[id(r)]).hexdigest()
                else:
                    want = bigfile.entry_sha256(handles[r['from']], r['entry'])
                if got != want:
                    raise SystemExit(f"round trip failed for {w['name']}")
                entries.append({'name': w['name'], 'from': r['from'], 'size': w['size'], 'sha256': got,
                                'changed': id(r) in patched})
    finally:
        for h in handles.values():
            h.close()
    big_sha = bigfile.file_sha256(dest)
    sku_sha = bigfile.file_sha256(OUT / SKUDEF_NAME)
    report = {'version': VERSION, 'archive': BIG_NAME, 'bytes': dest.stat().st_size, 'sha256': big_sha,
              'skudef': SKUDEF_NAME, 'skudef_sha256': sku_sha, 'entries': len(entries),
              'from_addon': sum(e['from'] == 'addon' for e in entries),
              'from_base': sum(e['from'] == 'base' for e in entries),
              'base_shadowed': sorted(shadowed), 'base_dropped': sorted(DROPPED), 'changed_entries': [e['name'] for e in entries if e['changed']],
              'map_metadata': mm_report, 'round_trip_verified': True, 'inputs': json.loads(INPUTS.read_text()), 'entry_hashes': entries}
    (OUT / 'build-report.json').write_text(json.dumps(report, indent=1))
    (OUT / 'SHA256SUMS').write_text(f'{big_sha}  {BIG_NAME}\n{sku_sha}  {SKUDEF_NAME}\n', newline='\n')
    print(f'{BIG_NAME}  {dest.stat().st_size} bytes  sha256 {big_sha}')
    print(f'{SKUDEF_NAME}  sha256 {sku_sha}')
    print('round trip verified for all', len(entries), 'entries')


if __name__ == '__main__':
    main()
