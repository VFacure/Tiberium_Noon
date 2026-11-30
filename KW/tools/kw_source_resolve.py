"""Where does the KW build compile an asset from?  python tools/kw_source_resolve.py GameObject:GDIOrca [...]

Applies the same rule as compile_core.py: the golden index names the file, reports/source-conversion-map.json may
redirect it (to kw-converted or source/assets); assets outside the index come from recovered-native or an explicit include.
"""
from pathlib import Path
import json, sys
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
BS = chr(92)
INDEX = json.loads((B / 'inputs/tw-golden-index.json').read_text())
CONV = {k.replace('/', BS): v for k, v in json.loads((B / 'reports/source-conversion-map.json').read_text()).items()}


def resolve(key):
    if key in INDEX:
        rel = INDEX[key]['file'].replace('/', BS)
        return B / CONV.get(rel, rel)
    kind, ident = key.split(':', 1)
    p = B / 'recovered-native' / kind / (ident + '.xml')
    if p.exists():
        rel = str(p.relative_to(B))
        return B / CONV.get(rel, rel)
    return None


if __name__ == '__main__':
    for k in sys.argv[1:]:
        print(k, '->', resolve(k))
