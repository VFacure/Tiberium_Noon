"""Boot Tiberium Wars 1.9 with the deployed Tiberium Noon big really loaded (TW copy of the KW edition's launcher).

    python tools/live/launch_tw.py [big ...]  (default: the deployed Mods/Tiberium_Noon/Tiberium_Noon.big)

Writes a full config chain (the mod big first, then every stock add-config with absolute paths) to
_Build/live_test_english_1.9.skudef, starts the game windowed 1280x720 at the top-left corner, prints the pid.
"""
import subprocess, sys
from pathlib import Path

game = Path('D:/SteamLibrary/steamapps/common/Command and Conquer 3 Tiberium Wars')
mods = Path.home() / 'Documents/Command & Conquer 3 Tiberium Wars/Mods/Tiberium_Noon'
bigs = [Path(a) for a in sys.argv[1:]] or [mods / 'Tiberium_Noon.big']
assert all(b.is_file() for b in bigs), bigs
engine = game / 'RetailExe/1.9/cnc3game.dat'
lines = ['add-big ' + str(b.resolve()) for b in bigs] + ['set-exe ' + str(engine)]
for line in (game / 'CNC3_english_1.9.SkuDef').read_text().splitlines():
    if line.startswith('add-config '):
        lines.append('add-config ' + str(game / line.removeprefix('add-config ')))
lines.append('add-search-path big:')
sku = Path(__file__).resolve().parents[2] / '_Build' / 'live_test_english_1.9.skudef'
sku.write_bytes(('\r\n'.join(lines) + '\r\n').encode('ascii'))
p = subprocess.Popen([str(engine), '-config', str(sku), '-win', '-xres', '1280', '-yres', '720', '-xpos', '0', '-ypos', '0'], cwd=game)
print('pid', p.pid, 'bigs', [str(b) for b in bigs])
