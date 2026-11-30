"""C-49: the KW edition leaves the skirmish map list and the map names exactly as stock Kane's Wrath has them (docs/MAPS.md).

    python tools/validate_maps.py [archive]      default build/Tiberium_Noon.big; writes reports/maps-validation.json, exit 1 on any FAIL

  metadata   the archive ships no MapMetaData asset and no map-metadata stream: the official map list is stock KW's (1.0 + 1.1/1.2 patches + bonus maps)
  folders    every map folder the archive ships is a stock KW map folder (an override of a stock map, never a new or renamed one)
  names      every stock MAP: string is in the built cnc3.csf, unchanged; no string of the build carries an [FS] / [TR] style tag
"""
import json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
sys.path[:0] = [str(F / 'tools'), str(F.parent / 'TW/_Build/tools'), str(F.parent / 'TW/tools')]
import bigfile
from manifest import read_manifest
from build_kw_localization import parse_csf

KW = Path(r"D:/SteamLibrary/steamapps/common/Command and Conquer 3 - Kane's Wrath")
big = Path(sys.argv[1]) if len(sys.argv) > 1 else F / 'build/Tiberium_Noon.big'
res = {}


def check(name, ok, **info):
    res[name] = dict(passed=bool(ok), **info); print(('PASS ' if ok else 'FAIL ') + name, json.dumps(info)[:300])


cat = [bigfile.norm(e['name']) for e in bigfile.catalog(big)]
meta = [n for n in cat if 'mapmetadata' in n or 'additionalmaps' in n]
_, assets = read_manifest(B / 'candidate/data/static_mod.manifest')
mm = [a['name'] for a in assets if a['name'].startswith('MapMetaData:')]
check('metadata', not meta and not mm, metadata_files=meta, metadata_assets=mm)

stock = set()
for b in sorted(KW.rglob('*.big')):
    try:
        for e in bigfile.catalog(b):
            n = bigfile.norm(e['name'])
            if n.endswith('.map') and '/maps/' in n: stock.add(n.split('/')[-2])
    except Exception:
        pass
ours = sorted({n.split('/')[-2] for n in cat if n.startswith('data/maps/') and n.endswith('.map')})
check('folders', stock and set(ours) <= stock, stock_maps=len(stock), shipped=ours, not_stock=sorted(set(ours) - stock))

L = lambda p: {k.lower(): v[0][1] for k, v in parse_csf(Path(p).read_bytes())[1]}
st, md = L(B / 'inputs/kw-sidecars/cnc3.csf'), L(B / 'candidate/cnc3.csf')
sm = {k: v for k, v in st.items() if k.startswith('map:')}
changed = sorted(k for k in sm if md.get(k) != sm[k])
tagged = sorted(k for k, v in md.items() if re.search(r'\[(FS|TR|FR|RES|Res|TN)\]', v or ''))
check('names', not changed and not tagged, stock_map_labels=len(sm), changed=changed[:10], tagged=tagged[:10])
(F / 'reports/maps-validation.json').write_text(json.dumps({'archive': str(big), 'results': res}, indent=1))
ok = all(r['passed'] for r in res.values()); print('ALL PASS' if ok else 'FAILED'); sys.exit(0 if ok else 1)
