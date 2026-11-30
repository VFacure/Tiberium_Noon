"""Read-only: compare KW candidate HUD atlases with the TW (Firestorm) donor atlases, tile by tile.
Run: python -I _shared/tools/ui_palette_compare.py   (writes _shared/docs/ui_palette_compare.json, prints a summary)"""
import sys, json, colorsys
from pathlib import Path
sys.dont_write_bytecode = True
R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'KW/tools'))
from stream_io import load
T = 32
def tex(path):
    h, assets = load(path)
    for a in assets:
        if a['name'].startswith('Texture:'):
            raw = a['bin']; assert raw[12:16] == b'DDS '
            hh, ww = int.from_bytes(raw[24:28], 'little'), int.from_bytes(raw[28:32], 'little')
            bits = int.from_bytes(raw[100:104], 'little')
            if bits == 32 and len(raw) == 140 + hh * ww * 4: return a['name'], ww, hh, raw[140:]
    return None
def tile_stats(px, w, h, tx, ty):
    s = [0, 0, 0, 0]
    for y in range(ty * T, min(h, ty * T + T), 4):
        row = (y * w + tx * T) * 4
        for x in range(0, min(T, w - tx * T), 4):
            b, g, r, a = px[row + x * 4: row + x * 4 + 4]
            if a > 40: s[0] += r; s[1] += g; s[2] += b; s[3] += 1
    n = s[3]
    return None if n < 8 else (s[0] // n, s[1] // n, s[2] // n, n)
def silver(c):
    if c is None: return False
    hh, ss, vv = colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)
    return ss < 0.18 and vv > 0.35
def main():
    kw_dir = R / 'KW/_Build/candidate/data/aptui'; tw_dir = R / 'KW/_Build/ui-followup/TW'
    out = {}
    for m in sorted(kw_dir.glob('*.manifest')):
        d = tw_dir / m.name
        if not d.exists(): out[m.stem] = 'no TW counterpart'; continue
        a, b = tex(m), tex(d)
        if not a or not b: out[m.stem] = 'no 32-bit texture'; continue
        if a[1:3] != b[1:3]: out[m.stem] = f'size differs KW {a[1]}x{a[2]} TW {b[1]}x{b[2]}'; continue
        _, w, h, kp = a; tp = b[3]
        diff = []; same = 0
        for ty in range((h + T - 1) // T):
            for tx in range((w + T - 1) // T):
                k = tile_stats(kp, w, h, tx, ty); t = tile_stats(tp, w, h, tx, ty)
                if k is None and t is None: continue
                if k is None or t is None or max(abs(k[i] - t[i]) for i in range(3)) > 10:
                    diff.append(dict(x=tx * T, y=ty * T, kw=k and k[:3], tw=t and t[:3], kw_silver=silver(k), tw_silver=silver(t)))
                else: same += 1
        out[m.stem] = dict(size=f'{w}x{h}', tiles_same=same, tiles_differ=len(diff), kw_silver_where_tw_not=sum(1 for d in diff if d['kw_silver'] and not d['tw_silver']), differing=diff)
    (R / '_shared/docs/ui_palette_compare.json').write_text(json.dumps(out, indent=1, default=list), encoding='utf-8')
    for k, v in out.items():
        print(k, v if isinstance(v, str) else {x: v[x] for x in ('size', 'tiles_same', 'tiles_differ', 'kw_silver_where_tw_not')})
main()
