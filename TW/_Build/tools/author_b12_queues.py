"""B-12 authoring, part 2: gating and the build queues (see author_b12_072.py)."""
import re
from author_b12_072 import *
import queue_master as QM

UPL_INF_GDI = 'Upgrade_FSC_GDIOrbitalCommandUplink_Infantry'
UPL_INF_NOD = 'Upgrade_FSC_NODSubterraneanOperationsUplink_Infantry'
GATE_RE = re.compile(r'[ \t]*<GameDependency\b[^>]*?(?:/>|>.*?</GameDependency>)[ \t]*\r?\n?', re.S)


def swap_need(t, old_up, new_obj):
    pat = '<NeededUpgrade>%s</NeededUpgrade>' % old_up
    assert t.count(pat) == 1, (old_up, t.count(pat))
    return t.replace(pat, '<RequiredObject>%s</RequiredObject>' % new_obj)


def gating():
    # E: Rhino and Thunderhead (and their veterancy forms): the Advanced Battle Lab instead of the Infantry Uplink
    for o in ('FSC_GDIRhino', 'FSC_GDIRhino_Veteran', 'FSC_GDIRhino_Elite', 'FSC_GDIRhino_Heroic',
              'FSC_GDIThunderhead', 'FSC_GDIThunderhead_Veteran', 'FSC_GDIThunderhead_Elite', 'FSC_GDIThunderhead_Heroic'):
        edit('GameObject', o, lambda t: swap_need(t, UPL_INF_GDI, 'GDIAdvancedLab'))
        doc('BE', f'`{o}`: `GameDependency` NeededUpgrade `{UPL_INF_GDI}` -> RequiredObject `GDIAdvancedLab` (Advanced Battle Lab).')
    # 4: the Zone Defender behind the Barracks: the Space Command Uplink structure (the Zone Commando's own requirement)
    edit('GameObject', 'GDIZoneDefenderSquad', lambda t: swap_need(t, UPL_INF_GDI, 'GDISpaceCommandUplink'))
    doc('B4', f'`GDIZoneDefenderSquad`: `GameDependency` NeededUpgrade `{UPL_INF_GDI}` (a crawler-only research, so the Barracks button was dead) '
              '-> RequiredObject `GDISpaceCommandUplink`, the same requirement as the Zone Commando (`GDICommando`).')
    # A: Mammoth Tank MK.II and the Eiffel: no longer built, the Uplink prerequisite goes (the Uplink techs stay: other units still need them)
    for o in ('FSC_GDIMammothTank_EP1', 'FSC_NODEiffel'):
        def f(t, o=o):
            t2, n = GATE_RE.subn('', t)
            assert n == 1, (o, n)
            return t2
        edit('GameObject', o, f)
        doc('BA', f'`{o}`: `GameDependency` (Uplink tech prerequisite) removed.')

    # B: the ground Mantis behind the Defensive Uplink
    def mantis(t):
        assert '<GameDependency' not in t
        k = t.index('</DisplayName>') + len('</DisplayName>')
        return (t[:k] + '\n\t\t<GameDependency\n\t\t\tRequiredModelConditionsAny=""\n\t\t\tForbiddenModelConditions=""\n\t\t\tRequiredObjectStatusAny="">\n'
                '\t\t\t<NeededUpgrade>%s</NeededUpgrade>\n\t\t</GameDependency>' % UPL_INF_NOD + t[k:])
    edit('GameObject', 'FSC_NODMantis', mantis)
    doc('BB', f'`FSC_NODMantis` (ground Mantis): new `GameDependency` NeededUpgrade `{UPL_INF_NOD}` (the Defensive Uplink).')


DEF = {'GDI': ['FSC_GDIDefensiveCrawler_DeployedCommandSet', 'FR_AI_FSC_GDIDefensiveCrawler_DeployedCommandSet'],
       'NOD': ['FSC_NODDefensiveCrawler_DeployedCommandSet', 'FR_AI_FSC_NODDefensiveCrawler_DeployedCommandSet']}
OFF = {'GDI': ['FSC_GDIOffensiveCrawler_DeployedCommandSet', 'FR_AI_FSC_GDIOffensiveCrawler_DeployedCommandSet'],
       'NOD': ['FSC_NODOffensiveCrawler_DeployedCommandSet', 'FR_AI_FSC_NODOffensiveCrawler_DeployedCommandSet']}
SUP = {'GDI': ['FSC_GDISupportCrawler_StructureAircraftCommandSet', 'FR_AI_FSC_GDISupportCrawler_StructureAircraftCommandSet'],
       'NOD': ['FSC_NODSupportCrawler_StructureAircraftCommandSet', 'FR_AI_FSC_NODSupportCrawler_StructureAircraftCommandSet']}
BAY = {'GDI': 'GDIDropshipBayCommandSet', 'NOD': 'NODDropshipBayCommandSet'}
WALL_CMD = {'GDI': 'Command_ConstructGDIWallHub', 'NOD': 'Command_NOD_BuildWallHub'}
EPICS = {'GDI': ['GDIMARV', 'GDIMammothMK2'], 'NOD': ['NODRedeemer', 'NODDarkTwilight']}
BEFORE = {}


def new_command(cid, obj, typ='UNIT_BUILD'):
    t = ('<?xml version="1.0" encoding="utf-8"?>\n<AssetDeclaration xmlns="uri:ea.com:eala:asset">\n\t<LogicCommand\n\t\tid="%s"\n\t\tType="%s"\n'
         '\t\tOptions="">\n\t\t<Object>%s</Object>\n\t</LogicCommand>\n</AssetDeclaration>' % (cid, typ, obj))
    put('LogicCommand', cid, t, f'(UNIT_BUILD {obj})')
    LC[cid] = dict(type=typ, obj=obj, up=None, sp=None)
    NEWCMDS[cid] = obj


def queues():
    load_queues()
    BEFORE.update({cs: list(Q[cs]) for cs in Q})
    # A: the removed units leave every queue
    for u in ('FSC_GDIMammothTank_EP1', 'FSC_NODEiffel'):
        hit = {k: v for k, v in drop_unit_everywhere(u).items()}
        doc('QA', f'`{u}` removed from: ' + ', '.join(f'`{c}`' for c in hit))
    # B: the aerial Mantis leaves everything; the ground Mantis (FSC_NODMantis) is built from the Nod Defensive Crawler(s)
    hit = drop_unit_everywhere('NODMantis')
    doc('QB', 'aerial `NODMantis` removed from: ' + ', '.join(f'`{c}`' for c in hit))
    new_command('Command_FSC_Construct_NODMantis', 'FSC_NODMantis')
    for cs in DEF['NOD']:
        put_cmd(cs, 'Command_FSC_Construct_NODMantis')
    # the Neutral Dropship Bay carried the aerial Mantis next to the other Nod units: the ground Mantis replaces it there
    put_cmd('NeutralDropshipBayCommandSet', 'Command_FSC_Construct_NODMantis')
    # C: the epic units: the hubs only (the war factories never held them: GDI War Factory, Nod `NODDropZone`)
    for side, cs_list in OFF.items():
        for cs in cs_list:
            for u in EPICS[side]:
                drop_unit(cs, u)
        doc('QC', f'{side}: ' + ', '.join(f'`{u}`' for u in EPICS[side]) + ' removed from ' + ', '.join(f'`{c}`' for c in cs_list)
            + '; they stay in the hub (' + ('`GDIReclamatorHubCommandSet`' if side == 'GDI' else '`NODWarmechFacilityCommandSet`') + ' and its PVE copy).')
    # E: Rhino and Thunderhead only from the Reclamator Hub
    for cs in list(Q):
        for u in ('FSC_GDIRhino', 'FSC_GDIThunderhead'):
            if cs != 'GDIReclamatorHubCommandSet':
                drop_unit(cs, u)
    for c in ('Command_FSC_Regular_GDIRhino', 'Command_FSC_Regular_GDIThunderhead'):
        put_cmd('GDIReclamatorHubCommandSet', c)
    doc('QE', '`FSC_GDIRhino`, `FSC_GDIThunderhead` removed from the GDI Defensive Crawler (+ AI copy) and the GDI Dropship Bay; added to `GDIReclamatorHubCommandSet`.')
    # D: Scrin Mobile Warp Chamber (AlienMobileWarpBeacon) builds the Planetary Assault Carrier and the Devastator Warship
    for cs in ('AlienMobileWarpBeaconCommandSet', 'AlienMobileWarpBeaconPVEGameModeCommandSet'):
        for c in ('Command_ConstructAlienDevastatorWarship', 'Command_ConstructAlienPlanetaryAssaultCarrier'):
            put_cmd(cs, c)
    doc('QD', '`AlienMobileWarpBeaconCommandSet` (+ PVE copy): `AlienDevastatorWarship`, `AlienPlanetaryAssaultCarrier` added (they stay in the Warp Beacon).')
    # 7: the wall hub in every crawler structure queue
    for side in ('GDI', 'NOD'):
        for grp in (DEF, OFF, SUP):
            for cs in grp[side]:
                put_cmd(cs, WALL_CMD[side])
    doc('Q7', 'Wall Hub (`Command_ConstructGDIWallHub` / `Command_NOD_BuildWallHub`) added after the Tiberium Silo in all six GDI and Nod crawler command sets and their AI copies.')
    # sort first, so the Dropship Bay copy is taken from the final Defensive Crawler order
    sort_queues()
    # the crawler queues: all unit buttons first (master order), then the structure / research / pack buttons in their old order
    for grp in (DEF, OFF, SUP):
        for side in grp:
            for cs in grp[side]:
                units = [c for c in Q[cs] if is_unit_cmd(c)]
                Q[cs] = units + [c for c in Q[cs] if not is_unit_cmd(c)]
    for side in ('GDI', 'NOD'):
        crawler_units = [c for c in Q[DEF[side][0]] if is_unit_cmd(c)]
        bay = Q[BAY[side]]
        keep = {i: c for i, c in enumerate(bay) if not is_unit_cmd(c)}
        out, it, i = [], iter(crawler_units), 0
        left = len(crawler_units)
        while left or any(j >= i for j in keep):
            if i in keep:
                out.append(keep[i])
            else:
                if left:
                    out.append(crawler_units[len(crawler_units) - left]); left -= 1
            i += 1
        Q[BAY[side]] = out
        doc('Q2', f'{side} Dropship Bay `{BAY[side]}` before: ' + ', '.join(unit_of(c) for c in BEFORE[BAY[side]] if is_unit_cmd(c))
            + '. After (= the Defensive Crawler list, same order): ' + ', '.join(unit_of(c) for c in out if is_unit_cmd(c)) + '.')
    sort_queues()


def sort_queues():
    """The master order: unit slots keep their positions, the units in them are put in master order."""
    for cs in Q:
        pos = [i for i, c in enumerate(Q[cs]) if is_unit_cmd(c)]
        if len(pos) < 2:
            continue
        units = [Q[cs][i] for i in pos]
        for c in units:
            assert QM.base(unit_of(c)) in QM.RANK, ('unit not in the master order', cs, unit_of(c))
        srt = sorted(units, key=lambda c: QM.rank(unit_of(c)))
        for i, c in zip(pos, srt):
            Q[cs][i] = c


def write_queues():
    n = 0
    for cs in sorted(Q):
        if Q[cs] != ORIG[cs]:
            edit('LogicCommandSet', cs, lambda t, cs=cs: cs_with(t, Q[cs]), note='queue')
            n += 1
    return n
