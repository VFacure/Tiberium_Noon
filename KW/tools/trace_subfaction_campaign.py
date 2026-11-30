"""Trace what every KW campaign map gives its subfaction players, and whether our stream resolves it.

Reads the stock maps from the installed game (read-only), lists per subfaction player: the objects
placed for it, the unit types of its teams, its build list, and the object names its scripts use;
then checks each object name against a compiled stream manifest.

    python tools/trace_subfaction_campaign.py [stream.manifest] [report.json]
"""
import sys, json, collections
from pathlib import Path

sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
sys.path.insert(0, str(F / 'tools'))
from campaign_maps import read, unpack_map, players, Reader, props
from campaign_script_reader import walk, actions
from manifest import read_manifest

SUB = ['SteelTalons', 'ZOCOM', 'BlackHand', 'MarkedOfKane', 'Reaper17', 'Traveler59']


def teams(names, chunk):
    r = Reader(chunk['data']); out = []
    for _ in range(r.unpack('I')):
        out.append({k: v for k, (t, v) in props(r, names).items()})
    assert r.pos == len(chunk['data'])
    return out


def objects(names, chunk):
    r = Reader(chunk['data']); out = []
    while r.pos < len(chunk['data']):
        i, v, l = r.unpack('IHI'); end = r.pos + l
        assert names[i] == 'Object', names[i]
        x, y, z, angle, flags = r.unpack('ffffI'); typ = r.string()
        p = {k: val for k, (t, val) in props(r, names).items()}
        out.append({'type': typ, 'pos': (x, y), 'props': p}); r.pos = end
    return out


def build_lists(names, chunk):
    """Side build lists: returns {side index: [template names]} (best-effort, strict on known layout)."""
    r = Reader(chunk['data']); out = {}
    try:
        for side in range(r.unpack('I')):
            r.string()  # faction/side name
            n = r.unpack('I'); items = []
            for _ in range(n):
                r.string(); items.append(r.string()); r.pos += 17
                if chunk['version'] >= 1: r.pos += 1
                r.pos += 4; r.string(); r.pos += 7
            out[side] = items
    except Exception as e:  # noqa: BLE001 - layout differs; report it instead of guessing
        out['error'] = repr(e)
    return out


def main():
    stream = Path(sys.argv[1]) if len(sys.argv) > 1 else B / 'candidate/data/static_mod.manifest'
    report_path = Path(sys.argv[2]) if len(sys.argv) > 2 else B / 'reports/subfaction-campaign-trace.json'
    inv = json.loads((B / 'reports/kw-mode-inventory.json').read_text())
    ours = {a['name'] for a in read_manifest(stream)[1] if a['binary_bytes']}
    stock = set()
    for p in (B / 'reference/KW').glob('*.manifest'):
        if any(s in p.name.lower() for s in ['__data_static_common', '__data_static_l_common', '__data_global_common']):
            stock.update(a['name'] for a in read_manifest(p)[1])
    available = ours | stock
    result = []
    for m in inv['maps']:
        if '/cm_' not in m['path']:
            continue
        b, names, start, chunks = unpack_map(read(m['source']))
        ch = {c['name']: c for c in chunks}
        plist = players(names, chunks)
        subs = {p['playerName']: p['playerFaction'] for p in plist
                if any(s in p.get('playerFaction', '') for s in SUB) and not p['playerName'].startswith('Skirmish')}
        if not subs:
            continue
        tms = teams(names, ch['Teams']); objs = objects(names, ch['ObjectsList'])
        team_owner = {t.get('teamName'): t.get('teamOwner') for t in tms}
        per = collections.defaultdict(lambda: {'placed': collections.Counter(), 'team_units': collections.Counter(), 'teams': []})
        for t in tms:
            owner = t.get('teamOwner')
            if owner in subs:
                per[owner]['teams'].append(t.get('teamName'))
                for k, v in t.items():
                    if k.startswith('teamUnitType') and v:
                        per[owner]['team_units'][v] += 1
        for o in objs:
            owner = o['props'].get('originalOwner', '').split('/', 1)[0]
            if owner in subs:
                per[owner]['placed'][o['type']] += 1
        # Script string arguments that name an object template.
        script_refs = collections.Counter()
        known = {n.split(':', 1)[1].lower(): n for n in available if n.startswith('GameObject:')}
        allnames = known | {n.split(':', 1)[1].lower(): n for n in stock if n.startswith('GameObject:')}
        for a in actions(walk(ch['PlayerScriptsList']['data'], names)):
            for arg in a['args']:
                t = arg.get('text', '')
                if t and t.lower() in allnames:
                    script_refs[t] += 1
        def check(name):
            g = 'GameObject:' + name
            return {'ours': g in ours, 'stock_base': g in stock}
        row = {'map': m['path'], 'subfaction_players': subs, 'players': {}}
        for owner, d in per.items():
            refs = set(d['placed']) | set(d['team_units'])
            missing = sorted(n for n in refs if not ('GameObject:' + n) in available)
            row['players'][owner] = {'teams': d['teams'], 'placed': dict(d['placed']), 'team_units': dict(d['team_units']),
                                     'unresolved': missing,
                                     'overridden_by_us': sorted(n for n in refs if ('GameObject:' + n) in ours)}
        row['script_object_refs_unresolved'] = sorted(n for n in script_refs if ('GameObject:' + n) not in available)
        row['build_lists'] = build_lists(names, ch['BuildLists'])
        result.append(row)
    report_path.write_text(json.dumps({'stream': str(stream), 'maps': result}, indent=1, default=list))
    for r in result:
        print(r['map'].split('/')[-1], {p: (len(v['placed']), len(v['team_units']), v['unresolved']) for p, v in r['players'].items()}, 'script-unresolved', r['script_object_refs_unresolved'])


if __name__ == '__main__':
    main()
