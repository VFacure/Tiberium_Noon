"""Boot Kane's Wrath 1.2 with the deployed Tiberium Noon big really loaded.

    python tools/live/launch_kw.py [big ...]  (default: the deployed Mods/Tiberium_Noon/Tiberium_Noon.big)

Several bigs are added in the order given (a diagnostic overlay first, then the build).

The plain -modConfig launch can silently drop the mod layer, so this writes a full config chain:
the mod big first, then every stock add-config with absolute paths (same approach as the verified
native launcher). Windowed 1280x720 at the top-left corner. Prints the pid and returns at once.
"""
import subprocess, sys
from pathlib import Path

game = next(Path('D:/SteamLibrary/steamapps/common').glob('*Kane*Wrath'))
mods = Path.home() / "Documents/Command & Conquer 3 Kane's Wrath/Mods/Tiberium_Noon"
bigs = [Path(a) for a in sys.argv[1:]] or [mods / 'Tiberium_Noon.big']
assert all(b.is_file() for b in bigs), bigs
engine = game / 'RetailExe/1.2/cnc3ep1.dat'
lines = ['add-big ' + str(b.resolve()) for b in bigs] + ['set-exe ' + str(engine)]
for line in (game / 'CNC3EP1_english_1.2.SkuDef').read_text().splitlines():
    if line.startswith('add-config '):
        lines.append('add-config ' + str(game / line.removeprefix('add-config ')))
lines.append('add-search-path big:')
sku = Path(__file__).resolve().parents[2] / '_Build' / 'live_test_english_1.2.skudef'
sku.write_bytes(('\r\n'.join(lines) + '\r\n').encode('ascii'))
p = subprocess.Popen([str(engine), '-config', str(sku), '-win', '-xres', '1280', '-yres', '720', '-xpos', '0', '-ypos', '0'], cwd=game)
print('pid', p.pid, 'bigs', [str(b) for b in bigs])
