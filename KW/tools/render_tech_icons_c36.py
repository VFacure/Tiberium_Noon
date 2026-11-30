"""Render every researchable tech's icon exactly as KW resolves it (C-36 icon audit).

    python tools/render_tech_icons_c36.py [out.png]      (default reports/tech-icons-c36.png)

An image record from the mod wins over KW's stock record of the same name; its atlas is the mod's own texture when the
mod ships a payload for it, otherwise KW's stock texture of that name (the cross-game trap behind the Rail Gun fault).
KW's stock records and atlases are read from the installed game (Core/1.0/StaticStream.big, RefPack-decoded once and
cached under _Build/temp/kw-stock-static). Reads reports/tech-audit-c36.json.
"""
from pathlib import Path
import sys, json, struct, io, glob
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; sys.path.insert(0, str(F / 'tools'))
from archive_utils import catalog
from manifest import read_manifest
from stream_io import load_selected
from refpack import prefix
from PIL import Image, ImageDraw
out = Path(sys.argv[1]) if len(sys.argv) > 1 else F / 'reports/tech-icons-c36.png'
cache = B / 'temp/kw-stock-static'; cache.mkdir(parents=True, exist_ok=True)
game = Path(glob.glob('D:/SteamLibrary/steamapps/common/*Kane*Wrath')[0])
man = B / 'reference/KW/1.0_StaticStream__data_static_common.manifest'
raw_path = cache / 'static_common.bin'
if not raw_path.exists():
    big = game / 'Core/1.0/StaticStream.big'
    e = next(x for x in catalog(big) if x['name'] == 'data/static_common.bin')
    with big.open('rb') as f: f.seek(e['offset']); comp = f.read(e['size'])
    raw_path.write_bytes(prefix(comp, int.from_bytes(comp[2:6], 'big')))
raw = raw_path.read_bytes()
names = {}
for p in sorted((B / 'reference/KW').glob('*.manifest')):
    for a in read_manifest(p)[1]: names[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
stock, stock_tex = {}, {}
for a in read_manifest(man)[1]:
    d = raw[a['binary_offset']:a['binary_offset'] + a['binary_bytes']]
    if a['name'].startswith('PackedTextureImage:') and len(d) >= 36:
        v = struct.unpack_from('<9I', d)
        stock[a['name'][19:]] = {'texture': (names.get(tuple(a['references'][0]), '') or '').split(':')[-1], 'x': v[4], 'y': v[5], 'w': v[2], 'h': v[3]}
    elif a['name'].startswith('Texture:PackedImages') and d.find(b'DDS ') >= 0:
        stock_tex[a['name'][8:]] = d[d.find(b'DDS '):]
mnames = {}
for a in read_manifest(B / 'candidate/data/static_mod.manifest')[1]: mnames[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
_, aa = load_selected(B / 'candidate/data/static_mod.manifest', lambda a: a['name'].startswith(('PackedTextureImage:', 'Texture:')))
mod, mod_tex = {}, {}
for a in aa:
    n = a['name'].split(':', 1)[1]
    if a['name'].startswith('Texture:'):
        i = a['bin'].find(b'DDS ')
        if i >= 0: mod_tex[n] = a['bin'][i:]
    elif len(a['bin']) >= 36:
        v = struct.unpack_from('<9I', a['bin'])
        mod[n] = {'texture': mnames.get(tuple(a['references'][0]), '').split(':')[-1] if a['references'] else '', 'x': v[4], 'y': v[5], 'w': v[2], 'h': v[3]}
def icon(img):
    rec, src = (mod[img], 'mod record') if img in mod else (stock.get(img), 'KW record')
    if not rec: return None, 'no record'
    data, where = (mod_tex[rec['texture']], 'mod atlas') if rec['texture'] in mod_tex else (stock_tex.get(rec['texture']), 'KW stock atlas')
    if not data: return None, f'{src}, atlas {rec["texture"]} missing'
    im = Image.open(io.BytesIO(data)).convert('RGBA')
    return im.crop((rec['x'], rec['y'], rec['x'] + rec['w'], rec['y'] + rec['h'])), f'{src} -> {where} {rec["texture"]}'
rows = json.loads((F / 'reports/tech-audit-c36.json').read_text(encoding='utf-8'))['techs']
cols, cw, ch = 6, 210, 120
W = Image.new('RGB', (cols * cw, ((len(rows) + cols - 1) // cols) * ch), (30, 30, 30)); d = ImageDraw.Draw(W)
for i, r in enumerate(rows):
    im, src = icon(r['icon']) if r['icon'] else (None, 'no icon'); x, y = (i % cols) * cw, (i // cols) * ch
    if im: W.paste(im.resize((64, 64)), (x + 4, y + 4), im.resize((64, 64)))
    d.text((x + 72, y + 4), (r['name'] or '')[:20], fill=(255, 255, 255)); d.text((x + 72, y + 18), r['tech'][8:30], fill=(180, 180, 180))
    d.text((x + 72, y + 32), (r['icon'] or '-')[:24], fill=(160, 200, 255)); d.text((x + 4, y + 72), src[:34], fill=(200, 200, 120))
W.save(out); print('saved', out, len(rows), 'icons')
