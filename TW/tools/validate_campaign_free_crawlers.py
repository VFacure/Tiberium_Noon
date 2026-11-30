"""B-42 validator: nothing but the crawler choice itself can disable the free crawler powers in a TW campaign mission.

    python tools/validate_campaign_free_crawlers.py [--archive build/Tiberium_Noon.big]   writes reports/validate-campaign-free-crawlers.json

The free powers are the six crawler deliveries and the Scrin free Mobile Portals (SpecialPower_FSC_Free*), served by one hidden
provider object per human player that every campaign map places on that player's default team (FSC_CampaignFreeChoice_<n>).
The choice token of a picked power grants Upgrade_FSC_FreeCrawlerChosen, which disables the other powers: that is the design.

Checks, on the archive's own data stream and on every campaign map it ships (data/maps/official/map_sp_*):
- each free power template forbids exactly one upgrade, Upgrade_FSC_FreeCrawlerChosen (B-42: they also forbade the campaign AI
  blocker, which a human inherits when a mission hands an AI player or its default team over, as GDI 1-1 and 1-2, Nod 3-2 and
  Nod 4-5 do);
- every map gives each human player exactly one free provider, owned by that player's default team;
- no script action in any map, enabled or not, can disable or revoke those powers: a power availability or countdown action on a
  free power; any upgrade action granting the choice or the provider's retirement upgrade; a named delete, kill or transfer of a
  provider; a delete, kill or transfer of a provider's team; a kill of the human player or a transfer of all of its assets away.
The maps' hand-overs of an AI blocker to the human (now harmless) are listed in the report.
"""
import argparse, json, re, struct, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
sys.path.insert(0, str(HERE / '_Build' / 'tools'))
import bigfile  # noqa: E402
from campaign_maps import unpack_map, players, props, Reader  # noqa: E402
from campaign_script_reader_069 import walk, actions  # noqa: E402
from stream_io import load  # noqa: E402

BIG = HERE / 'build' / 'Tiberium_Noon.big'
REPORT = HERE / 'reports' / 'validate-campaign-free-crawlers.json'
FREE = ['SpecialPower_FSC_Free' + p for p in ('GDIOffensiveCrawler', 'GDIDefensiveCrawler', 'GDISupportCrawler', 'NODOffensiveCrawler',
                                              'NODDefensiveCrawler', 'NODSupportCrawler', 'AlienMobilePortals')]
CHOSEN, RETIRE, BLOCKER = 'Upgrade_FSC_FreeCrawlerChosen', 'Upgrade_FSC_FreeCrawlerRetire', 'Upgrade_FR_CampaignAIBlocked'
PROVIDER, BLOCKER_OBJECT = 'FSC_FreeCrawlerProvider', 'FR_CampaignAIBlocker'
ALL = {'<all players>', '<local player>'}


def stream_templates(big):
    """{free power: [UpgradeTemplate names it references]} from the archive's data/mod stream."""
    cat = {bigfile.norm(e['name']): e for e in bigfile.catalog(big)}
    with tempfile.TemporaryDirectory(prefix='b42v_') as d, Path(big).open('rb') as f:
        for ext in ('manifest', 'bin', 'imp', 'relo'):
            (Path(d) / f'mod.{ext}').write_bytes(bigfile.read_entry(f, cat[f'data/mod.{ext}']))
        _, assets = load(Path(d) / 'mod.manifest')
    # A template names its upgrades by instance id (the name's hash) inside its payload, not in the reference table.
    upgrades = {int(a['instance_id'], 16): a['name'].split(':', 1)[1] for a in assets if a['name'].startswith('UpgradeTemplate:')}
    by = {a['name']: a for a in assets}
    out = {}
    for p in FREE:
        a = by.get('SpecialPowerTemplate:' + p)
        if a is None:
            out[p] = None
            continue
        words = set(struct.unpack('<%dI' % (len(a['bin']) // 4), a['bin'][:len(a['bin']) // 4 * 4]))
        out[p] = sorted(upgrades[w] for w in words if w in upgrades)
    return out


def objects(names, chunks):
    """(type, objectName, originalOwner) of every placed object."""
    c = next(c for c in chunks if c['name'] == 'ObjectsList')
    r, out = Reader(c['data']), []
    while r.pos < len(c['data']):
        idx, ver, size = r.unpack('IHI')
        end = r.pos + size
        if names[idx] == 'Object':
            r.pos += 20
            typ = r.string()
            p = props(r, names)
            out.append((typ, p.get('objectName', (0, ''))[1], p.get('originalOwner', (0, ''))[1]))
        r.pos = end
    return out


def text(a, i):
    return a['args'][i]['text'] if i < len(a['args']) and 'text' in a['args'][i] else ''


def map_problems(raw):
    _, names, _, chunks = unpack_map(raw)
    humans = [p['playerName'] for p in players(names, chunks)
              if p.get('playerIsHuman') and p.get('playerFaction') not in ('FactionNeutral', 'FactionCivilian')]
    objs = objects(names, chunks)
    providers = [(n, owner) for t, n, owner in objs if t.startswith(PROVIDER)]
    blockers = {owner.lower() for t, n, owner in objs if t == BLOCKER_OBJECT}
    problems, handovers = [], []
    for h in humans:
        mine = [n for n, owner in providers if owner.lower() == f'{h}/team{h}'.lower()]
        if len(mine) != 1:
            problems.append(f'human {h} has {len(mine)} free providers on its default team')
    lower = {h.lower() for h in humans}
    human = lambda who: who.lower() in lower or who.lower() in ALL
    provider_names = {n.lower() for n, _ in providers}
    provider_teams = {owner.lower() for _, owner in providers}
    ps = next((c for c in chunks if c['name'] == 'PlayerScriptsList'), None)
    rows = walk(ps['data'], names) if ps else []
    for a in actions(rows):
        act, where = a['action'], '/'.join(a['path'])
        args = [text(a, i) for i in range(len(a['args']))]
        bad = None
        if act in ('PLAYER_SPECIAL_POWER_AVAILABILITY', 'PLAYER_SET_SPECIAL_POWER_COUNTDOWN') and any(x in FREE for x in args):
            bad = 'sets a free power'
        elif act in ('GIVE_PLAYER_UPGRADE', 'TEAM_UPGRADE', 'NAMED_RECEIVE_UPGRADE') and any(x in (CHOSEN, RETIRE) for x in args):
            bad = 'grants the choice or the retirement'
        elif act in ('NAMED_DELETE', 'NAMED_KILL', 'NAMED_TRANSFER_OWNERSHIP_PLAYER') and args and args[0].lower() in provider_names:
            bad = 'removes or moves a free provider'
        elif act in ('TEAM_DELETE', 'TEAM_KILL', 'TEAM_TRANSFER_TO_PLAYER') and args and args[0].lower() in provider_teams:
            bad = 'removes or moves a free provider\'s team'
        elif act == 'PLAYER_KILL' and args and human(args[0]):
            bad = 'kills the human player'
        elif act == 'PLAYER_TRANSFER_OWNERSHIP_PLAYER' and args and human(args[0]):
            bad = 'transfers the human player\'s assets away'
        if bad:
            problems.append(f'{where}: {act} {args} {bad}')
        if act == 'PLAYER_TRANSFER_OWNERSHIP_PLAYER' and len(args) > 1 and human(args[1]) and any(b.startswith(args[0].lower() + '/') for b in blockers):
            handovers.append(f'{where}: {act} {args}')
        elif act == 'TEAM_TRANSFER_TO_PLAYER' and len(args) > 1 and human(args[1]) and args[0].lower() in blockers:
            handovers.append(f'{where}: {act} {args}')
    return humans, len(providers), problems, handovers


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', type=Path, default=BIG)
    ap.add_argument('--report', type=Path, default=REPORT)
    args = ap.parse_args()
    checks, failed = [], []

    def chk(name, ok, detail=''):
        checks.append({'check': name, 'passed': bool(ok), 'detail': detail})
        if not ok: failed.append(name)
        print('PASS' if ok else 'FAIL', name, '' if ok else json.dumps(detail)[:900])
    templates = stream_templates(args.archive)
    chk('each free power template forbids exactly Upgrade_FSC_FreeCrawlerChosen', all(v == [CHOSEN] for v in templates.values()), templates)
    maps = sorted((e for e in bigfile.catalog(args.archive)
                   if re.fullmatch(r'data/maps/official/map_sp_[^/]+/map_sp_[^/]+\.map', bigfile.norm(e['name']))),
                  key=lambda e: bigfile.norm(e['name']))
    per_map, handovers, problems = {}, {}, {}
    with args.archive.open('rb') as f:
        for e in maps:
            name = bigfile.norm(e['name']).rsplit('/', 1)[-1]
            humans, n_prov, prob, hand = map_problems(bigfile.read_entry(f, e))
            per_map[name] = {'humans': humans, 'providers': n_prov}
            if prob: problems[name] = prob
            if hand: handovers[name] = hand
    chk(f'{len(maps)} campaign maps are shipped', len(maps) == 43, len(maps))
    chk('every map gives each human player one free provider on its default team, and no script can disable or revoke the free '
        'powers', not problems, problems)
    report = {'archive': str(args.archive), 'passed': not failed, 'checks': checks, 'templates': templates, 'maps': per_map,
              'blocker_handovers_to_the_human': handovers}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2), encoding='utf-8', newline='\n')
    print(f'{len(checks) - len(failed)} of {len(checks)} checks passed; {sum(len(v) for v in handovers.values())} blocker hand-overs '
          f'in {len(handovers)} maps (harmless now); report {args.report}')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
