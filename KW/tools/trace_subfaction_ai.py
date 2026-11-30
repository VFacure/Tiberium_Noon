"""Which objects do the stock KW subfaction AI opening moves and personalities name, and can our build make them?

Reads the stock KW 1.2 static stream from the installed game (read-only). AI assets name objects by
32-bit instance id (weak references), so every aligned uint32 of an AI payload is matched against the
instance ids of all stock GameObjects. Then, for each named object, reports whether our stream
overrides it and, if it does, whether the overriding object is the Firestorm alias of a main-faction object.

    python tools/trace_subfaction_ai.py [our stream.manifest] [report.json]
"""
import sys, json, struct, collections
from pathlib import Path

sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
sys.path.insert(0, str(F / 'tools'))
from manifest import read_manifest
from campaign_maps import archives
from archive_utils import catalog

SUB = ['SteelTalons', 'ZOCOM', 'BlackHand', 'MarkedOfKane', 'Reaper17', 'Traveler59']
KINDS = ('SkirmishOpeningMove:', 'AIPersonalityDefinition:', 'AIStrategicStateDefinition:', 'AIBudgetStateDefinition:')


def stock_payloads(config):
    """Latest binary payload of every asset across the stock KW stream patch chain."""
    entries = {}
    for arc in archives(config):
        if not arc.exists():
            continue
        for row in catalog(arc):
            entries.setdefault(row['name'].lower().replace('\\', '/'), dict(row, archive=str(arc)))
    out = {}
    for p in sorted((B / 'reference/KW').glob('*.manifest')):
        if not any(s in p.name for s in ['__data_static_common', '__data_static_l_common']):
            continue
        binname = 'data/' + p.name.split('__data_', 1)[1].replace('.manifest', '.bin')
        row = entries.get(binname)
        if not row:
            continue
        for a in read_manifest(p)[1]:
            if a['binary_bytes'] and a['name'].startswith(KINDS):
                out[a['name']] = (row, a['binary_offset'], a['binary_bytes'], p.name)
    return out


_cache = {}


def read_slice(row, offset, size):
    """A payload slice of a (possibly RefPack-compressed) stream .bin, decompressed once per file."""
    from campaign_maps import read
    key = (row['archive'], row['name'])
    if key not in _cache:
        _cache[key] = read(row)
    return _cache[key][offset:offset + size]


def main():
    stream = Path(sys.argv[1]) if len(sys.argv) > 1 else B / 'candidate/data/static_mod.manifest'
    report = Path(sys.argv[2]) if len(sys.argv) > 2 else B / 'reports/subfaction-ai-trace.json'
    inv = json.loads((B / 'reports/kw-mode-inventory.json').read_text())
    objs = {}
    for p in (B / 'reference/KW').glob('*.manifest'):
        for a in read_manifest(p)[1]:
            if a['name'].startswith('GameObject:'):
                objs[int(a['instance_id'], 16)] = a['name'].split(':', 1)[1]
    ours = {a['name'] for a in read_manifest(stream)[1] if a['binary_bytes']}
    payloads = stock_payloads(Path(inv['configuration']))
    rows = {}
    for name, (row, off, size, src) in sorted(payloads.items()):
        if not any(s.lower() in name.lower() for s in SUB):
            continue
        b = read_slice(row, off, size)
        named = []
        for i in range(0, len(b) - 3, 4):
            v = struct.unpack_from('<I', b, i)[0]
            if v in objs:
                named.append(objs[v])
        if named:
            rows[name] = {'objects': sorted(set(named)), 'overridden_by_us': sorted({n for n in named if 'GameObject:' + n in ours}),
                          'source_manifest': src, 'overrides_ai_asset': name in ours}
    summary = collections.Counter()
    for r in rows.values():
        for n in r['overridden_by_us']:
            summary[n] += 1
    report.write_text(json.dumps({'stream': str(stream), 'ai_assets': rows, 'objects_named_and_overridden': summary.most_common()}, indent=1))
    print(len(rows), 'subfaction AI assets name stock objects;', len(summary), 'of those objects are overridden by our stream')
    for n, c in summary.most_common(60):
        print(' ', n, c)


if __name__ == '__main__':
    main()
