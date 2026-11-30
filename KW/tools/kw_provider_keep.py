"""Keep each human player's campaign providers (free crawler choice, Emergency Requisitions) with that player (C-109).

The providers are placed in the human's default team (`<player>/team<player>`). A mission that transfers that whole team
to another player (Temple Prime's "Transfer Control of Player to PlyrNod_D") would hand the providers, and with them the
unused free-crawler powers, to an AI for good. Right after every such TEAM_TRANSFER_TO_PLAYER, this inserts one
NAMED_TRANSFER_OWNERSHIP_PLAYER per provider, giving it back to its human owner, as the stock scripts already do for
named objects (the same script hands 'NA1 - Generic Radar Supplier' back the same way).

The raw WorldBuilder script and, when the script is listed there, its compiled GameScriptList binding are patched
together; nothing native is removed or reordered.
"""
import struct
from campaign_maps import unpack_map, players
from campaign_script_reader import walk, actions, arguments, hash_name
from kw_campaign_restrictions import patch_metadata, argument

NAMED_TRANSFER = 'NAMED_TRANSFER_OWNERSHIP_PLAYER'
NAMED_TRANSFER_TYPE = 88          # the action's ordinal in the stock KW scripts
OBJECT_NAME_ARG, PLAYER_ARG = 14, 11  # its two argument types in the stock KW scripts


def default_team(name):
    return {'team' + name.lower(), name.lower() + '/team' + name.lower()}


def keep_providers(raw, assets, effective, labels):
    """labels: {human player name: [provider object names]}. Returns (raw, assets, report)."""
    _, names, _, chunks = unpack_map(raw)
    ps = next(c for c in chunks if c['name'] == 'PlayerScriptsList')
    rows = walk(ps['data'], names)
    people = players(names, chunks)
    teams = {t: h for h in labels for t in default_team(h)}
    plan = {}  # (owner list, path, start) of the transfer -> human
    for a in actions(rows):
        if not a['enabled'] or a['action'] != 'TEAM_TRANSFER_TO_PLAYER':
            continue
        team, target = a['args'][0]['text'].lower(), a['args'][1]['text'].lower()
        human = teams.get(team)
        if human and target != human.lower():
            plan[(a['owner'], a['path'], a['start'])] = human
    if not plan:
        return raw, assets, {'transfers_away': 0, 'returns_inserted': 0, 'changed_assets': []}
    index = {n: i for i, n in names.items()}

    def key(name):
        if name not in index:
            index[name] = max(names) + 1
            names[index[name]] = name
        return index[name]

    def chunk(name, version, body):
        return struct.pack('<IHI', key(name), version, len(body)) + body

    def give_back(label, human, kind):
        args = [argument(OBJECT_NAME_ARG, label), argument(PLAYER_ARG, human)]
        return chunk(kind, 3, struct.pack('<III', NAMED_TRANSFER_TYPE, (key(NAMED_TRANSFER) << 8) | 3, len(args)) + b''.join(args) + struct.pack('<I', 1))

    metadata = {}  # script owner list -> {script identity: plan}
    inserted = 0

    def rebuild(rows):
        nonlocal inserted
        out = []
        for r in rows:
            body = r['body']
            if 'children' in r:
                body = body[:r['children_offset']] + rebuild(r['children'])
                if r['kind'] == 'Script':
                    position, edits = 0, {}
                    for a in r['children']:
                        if a['kind'] not in ('ScriptAction', 'ScriptActionFalse'):
                            continue
                        human = plan.get((a['owner'], a['path'], a['start']))
                        if human:
                            edits[position] = [hash_name(NAMED_TRANSFER)] * len(labels[human])
                        position += 1
                    if edits:
                        metadata.setdefault(r['owner'], {})[hash_name(r['label'].lower())] = {
                            'edits': edits,
                            'before': [hash_name(a['action'].upper()) for a in r['children'] if a['kind'] in ('ScriptAction', 'ScriptActionFalse')]}
            out.append(chunk(r['kind'], r['version'], body))
            human = plan.get((r['owner'], r['path'], r['start'])) if r['kind'] in ('ScriptAction', 'ScriptActionFalse') else None
            if human:
                for label in labels[human]:
                    out.append(give_back(label, human, r['kind']))
                    inserted += 1
        return b''.join(out)

    new_scripts = rebuild(rows)
    for a in actions(walk(new_scripts, names)):  # every serialized action must parse again
        arguments(a['body'], a['version'], names)
    header = b'CkMp' + struct.pack('<I', len(names)) + b''.join(bytes([len(s)]) + s.encode('ascii') + struct.pack('<I', i) for i, s in names.items())
    new_raw = header + b''.join(struct.pack('<IHI', c['index'], c['version'], len(new_scripts if c['name'] == 'PlayerScriptsList' else c['data']))
                                + (new_scripts if c['name'] == 'PlayerScriptsList' else c['data']) for c in chunks)
    checked = unpack_map(new_raw)
    assert players(checked[1], checked[3]) == people
    for x, y in zip(chunks, checked[3]):
        if x['name'] != 'PlayerScriptsList':
            assert x['data'] == y['data']
    result, changed, unlisted = list(assets), [], []
    for owner, plans in metadata.items():
        name = people[owner]['playerName'] or '_neutral_'
        key_name = 'GameScriptList:' + name
        source = next((a for a in result if a['name'].lower() == key_name.lower() and a['bin']), None)
        if source is None:
            source = next((a for k, a in effective.items() if k.lower() == key_name.lower()), None)
        listed = {k: v for k, v in plans.items() if source is not None and script_listed(source, k)}
        unlisted += [k for k in plans if k not in listed]
        if not listed:
            continue
        patched = patch_metadata(source, listed, [])
        i = next((i for i, a in enumerate(result) if a['name'] == source['name']), None)
        if i is None:
            result.append(patched)
        else:
            result[i] = patched
        changed.append(source['name'])
    return new_raw, result, {'transfers_away': len(plan), 'returns_inserted': inserted, 'changed_assets': changed,
                             'scripts_without_compiled_binding': len(unlisted),
                             'transfers': sorted({(' > '.join(x for x in p if x), h) for (o, p, s), h in plan.items()})}


def script_listed(asset, identity):
    """True when the compiled GameScriptList holds a script with this identity."""
    b = asset.get('bin') or b''
    if len(b) < 8:
        return False
    U = lambda p: struct.unpack_from('<I', b, p)[0]

    def visit(group):
        count, table = struct.unpack_from('<II', b, group + 4)
        if any(U(table + 12 * j) == identity for j in range(count)):
            return True
        n, p = struct.unpack_from('<II', b, group + 12)
        return any(visit(p + 20 * i) for i in range(n))
    return visit(U(4))
