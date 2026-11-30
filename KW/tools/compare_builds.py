"""Compare two Tiberium Noon KW builds (.big) entry by entry and, inside the gameplay stream, asset by asset.

    python tools/compare_builds.py <old.big> <new.big> <report.json>

For every BIG entry: equal / changed / added / removed (SHA-256). For the stream `data/static_mod.*`:
every asset's binary payload, imports and relocations, by asset name. Prints a summary; the report lists
every difference so an intended change can be told from an accidental one.
"""
import sys, json, hashlib, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive_utils import catalog
from stream_io import load

STREAM = ['data/static_mod.manifest', 'data/static_mod.bin', 'data/static_mod.imp', 'data/static_mod.relo']


def entries(big):
    rows = {r['name'].replace('\\', '/'): r for r in catalog(big)}
    return rows


def blob(big, row):
    with open(big, 'rb') as f:
        f.seek(row['offset'])
        return f.read(row['size'])


def stream_assets(big, rows, tmp):
    d = Path(tmp) / Path(big).stem
    d.mkdir(parents=True, exist_ok=True)
    for n in STREAM:
        (d / Path(n).name).write_bytes(blob(big, rows[n]))
    h, assets = load(d / 'static_mod.manifest')
    return {a['name']: hashlib.sha256(a['bin'] + b'|' + a['imp'] + b'|' + a['relo']).hexdigest() for a in assets}


def main():
    old, new, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    ro, rn = entries(old), entries(new)
    res = {'old': str(old), 'new': str(new), 'entries': {'equal': 0, 'changed': [], 'added': [], 'removed': []}}
    for n in sorted(set(ro) | set(rn)):
        if n not in rn:
            res['entries']['removed'].append(n)
        elif n not in ro:
            res['entries']['added'].append(n)
        elif ro[n]['size'] == rn[n]['size'] and blob(old, ro[n]) == blob(new, rn[n]):
            res['entries']['equal'] += 1
        else:
            res['entries']['changed'].append(n)
    with tempfile.TemporaryDirectory() as tmp:
        ao, an = stream_assets(old, ro, tmp), stream_assets(new, rn, tmp)
    res['stream'] = {'equal': sum(1 for n in ao if an.get(n) == ao[n]),
                     'changed': sorted(n for n in ao if n in an and an[n] != ao[n]),
                     'added': sorted(set(an) - set(ao)), 'removed': sorted(set(ao) - set(an))}
    out.write_text(json.dumps(res, indent=1))
    e, s = res['entries'], res['stream']
    print(f"BIG entries: {e['equal']} equal, {len(e['changed'])} changed, {len(e['added'])} added, {len(e['removed'])} removed")
    print('  changed entries:', e['changed'][:40])
    print(f"stream assets: {s['equal']} equal, {len(s['changed'])} changed, {len(s['added'])} added, {len(s['removed'])} removed")
    print('  changed assets:', s['changed'][:60])


if __name__ == '__main__':
    main()
