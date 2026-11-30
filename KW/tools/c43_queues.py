"""C-43: shared queue-order model (master order per faction and queue tab) for author_c43.py and validate_queue_order.py.

A build command is a LogicCommand whose referenced GameObject is a buildable unit or structure. Its tab is the object's
ProductionQueueType (INFANTRY, VEHICLE, AIRCRAFT; MAIN_STRUCTURE and OTHER_STRUCTURE share the STRUCTURE tab). The KW
command bar lists each tab's buttons in command-set order, so the order rule is checked per command set and per tab.

Vanilla = the GameObject exists in the stock Kane's Wrath 1.2 static streams (reference/KW/*static*.manifest).
"""
from pathlib import Path
import sys, re, struct, json
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
sys.path.insert(0, str(F / 'tools'))
from manifest import read_manifest
from stream_io import load_selected
from kw_source_resolve import resolve

PROXY = re.compile(r'^FSC_SupportCrawlerOrder_(.+)$')  # C-36 support-crawler order proxies stand for their real unit
STOCK_SETS = B / 'inputs/kw-stock-commandsets/stock.manifest'  # the stock KW 1.2 command sets (321), read-only
# Our objects that are a stock KW 1.2 unit rebuilt by Firestorm under another id (same unit, same name in game):
# our id -> the stock id a stock KW factory builds.
EQUIV = {'GDIWolverine': 'SteelTalonsWolverine', 'GDITitan': 'SteelTalonsTitan', 'GDIMRT': 'SteelTalonsRepairAPC',
         'GDIZoneRaiderSquad': 'ZOCOMZoneRaiderSquad', 'NODCyborgInfantrySquad': 'MOKCyborgInfantrySquad',
         'NODTiberiumTrooperSquad': 'MarkedOfKaneTibTrooperSquad', 'NODReckoner': 'NODBunkerTruck',
         'NODSpecterArtillery': 'NODMobileArtillery', 'NODRedeemer': 'NODMetaUnit', 'AlienMechapede': 'AlienCustomizableVehicle',
         'FSC_AlienShardWalker': 'Reaper17ShardWalker', 'AlienCultistSquad': 'Traveler59CultistSquad'}
SUBFACTIONS = {'SteelTalons': 'GDI', 'ZOCOM': 'GDI', 'BlackHand': 'NOD', 'MarkedOfKane': 'NOD', 'MOK': 'NOD',
               'Reaper17': 'Alien', 'Traveler59': 'Alien'}
_stock = None


def stock_order():
    """The stock KW build lists as [[stock object ids]], main factions first, then the subfactions."""
    global _stock
    if _stock is None:
        ss, _ = stream_tables(STOCK_SETS, with_commands=False)
        cur = stream_tables(B / 'candidate/data/static_mod.manifest')[1] if (B / 'candidate/data/static_mod.manifest').exists() else {}
        def obj(c):
            if c in cur: return cur[c]
            m = re.match(r'Command_(?:Construct_?|NOD_Build)(\w+)$', c); return m.group(1) if m else None
        rank = lambda s: (any(s.startswith(p) for p in SUBFACTIONS), s)
        global _stock_names
        _stock_names = [s for s in sorted(ss, key=rank) if s != 'AllUnitsConstruct_CommandSet']
        _stock = [[o for o in (obj(c) for c in ss[s]) if o] for s in _stock_names]
    return _stock


_stock_names = None


def stock_names():
    stock_order(); return _stock_names


def to_ours(stock_id, ours):
    """The object of our build that stands for a stock object (itself, its Firestorm rebuild, or the main-faction copy)."""
    if stock_id in ours: return stock_id
    for k, v in EQUIV.items():
        if v == stock_id and k in ours: return k
    for p, f in SUBFACTIONS.items():
        if stock_id.startswith(p):
            o = f + stock_id[len(p):]
            if o in ours: return o
    return None


def real(obj):
    m = PROXY.match(obj); o = m.group(1) if m else obj
    return o[:-len('PVEGameMode')] if o.endswith('PVEGameMode') else o  # a PVE copy sorts as its base object


_vanset = None


def is_vanilla(obj):
    global _vanset
    if _vanset is None:
        _vanset = {o for row in stock_order() for o in row} | set(EQUIV)
    o = real(obj)
    return o in _vanset or EQUIV.get(o) in _vanset


# Objects compiled from stock binaries (no XML in the compile input): their tab, from the stock definitions
# (kw-subfaction-recovered/GameObject/ZOCOMAirSupport.xml and its siblings: ProductionQueueType OTHER_STRUCTURE).
STOCK_TABS = {'GDIAirSupport': 'STRUCTURE', 'NODAirSupport': 'STRUCTURE', 'ZOCOMAirSupport': 'STRUCTURE',
              'SteelTalonsAirSupport': 'STRUCTURE', 'MarkedOfKaneAirSupport': 'STRUCTURE'}
_info = {}


def info(obj):
    """(side, tab) of a GameObject, read from the file the build compiles it from."""
    if obj in _info: return _info[obj]
    side = tab = None
    if obj in STOCK_TABS:
        tab = STOCK_TABS[obj]; side = 'NOD' if obj.startswith(('NOD', 'MarkedOfKane')) else 'GDI'
    else:
        p = resolve('GameObject:' + obj)
        if p is None or not p.exists():
            for d in (B / 'source/kw-generated').glob('*.xml'):
                if ('<GameObject id="%s"' % obj) in d.read_text(encoding='utf-8'): p = d; break
        if p is not None and p.exists():
            s = p.read_text(encoding='utf-8'); m = re.search(r'<GameObject id="%s"[^>]*>' % re.escape(obj), s)
            if m:
                tag = m.group(0)
                q = re.search(r'ProductionQueueType="([^"]*)"', tag); sd = re.search(r'\sSide="([^"]*)"', tag)
                tab = q.group(1) if q else None; side = sd.group(1) if sd else None
    if tab in ('MAIN_STRUCTURE', 'OTHER_STRUCTURE'): tab = 'STRUCTURE'
    if side: side = {'ALIEN': 'Alien', 'Alien': 'Alien', 'GDI': 'GDI', 'NOD': 'NOD'}.get(side, side)
    _info[obj] = (side, tab); return _info[obj]


_tables = {}


def stream_tables(manifest, with_commands=True):
    """Compiled command sets {set: [commands]} and build commands {command: object} from a SAGE static stream."""
    key = (str(manifest), with_commands)
    if key in _tables: return _tables[key]
    names = {}
    for p in [*sorted((B / 'reference/KW').glob('*.manifest')), Path(manifest)]:
        for a in read_manifest(p)[1]: names[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
    kinds = ('LogicCommandSet', 'LogicCommand') if with_commands else ('LogicCommandSet',)
    _, aa = load_selected(manifest, lambda a: a['name'].split(':')[0] in kinds)
    sets, cmds = {}, {}
    for a in aa:
        t, n = a['name'].split(':', 1)
        if t == 'LogicCommandSet':
            if len(a['bin']) < 12: continue
            k, p = struct.unpack_from('<II', a['bin'], 4)
            sets[n] = [names[tuple(a['references'][struct.unpack_from('<I', a['bin'], p + 4 * i)[0]])].split(':', 1)[1] for i in range(k)]
        else:
            objs = [names.get(tuple(r), '?') for r in a['references']]
            objs = [o.split(':', 1)[1] for o in objs if o.startswith('GameObject:')]
            if objs: cmds[n] = objs[0]
    _tables[key] = (sets, cmds)
    return sets, cmds


# Sets whose order sets the master order first (the ordinary factories), then everything else alphabetically.
PRIORITY = ['GDIBarracksCommandSet', 'GDIWarFactoryCommandSet', 'GDIAirTowerCommandSet', 'GDIReclamatorHubCommandSet',
            'NODHandOfNODCommandSet', 'NODSecretShrineCommandSet', 'NODDropZoneCommandSet', 'NODHangarCommandSet',
            'NODWarmechFacilityCommandSet', 'AlienPortalCommandSet', 'AlienGatewayCommandSet', 'AlienWarpChasmCommandSet',
            'AlienWarpBeaconCommandSet', 'AlienMobileWarpBeaconCommandSet',
            'FSC_GDIDefensiveCrawler_DeployedCommandSet', 'FSC_GDIOffensiveCrawler_DeployedCommandSet',
            'FSC_GDISupportCrawler_StructureAircraftCommandSet', 'FSC_NODDefensiveCrawler_DeployedCommandSet',
            'FSC_NODOffensiveCrawler_DeployedCommandSet', 'FSC_NODSupportCrawler_StructureAircraftCommandSet',
            'GDIConstructionYardCommandSet', 'NODConstructionYardCommandSet', 'AlienDronePlatformCommandSet']
SKIP = {'AllUnitsConstruct_CommandSet'}
BUILD = re.compile(r'Construct|Regular_|_Build|BuildWallHub')  # build buttons (rally-point commands also name a unit)
UNIT_TABS = ('INFANTRY', 'VEHICLE', 'AIRCRAFT')  # the order rule covers unit queues; structure lists are not reordered
EPIC_LAST = {'GDIMARV', 'NODRedeemer', 'AlienEradicatorHexapod'}  # stock epics close the vanilla part  # WorldBuilder/debug list of every unit of every faction, not a production queue


def build_entries(cmdlist, cmds):
    """[(position, command, object, side, tab)] of the build commands of one command set."""
    out = []
    for i, c in enumerate(cmdlist):
        o = cmds.get(c)
        if not o or not BUILD.search(c): continue
        side, tab = info(real(o))
        if tab in UNIT_TABS and side in ('GDI', 'NOD', 'Alien'):
            out.append((i, c, o, side, tab))
    return out


def _merge(order, rows, keep, append_from=None):
    for n, row in enumerate(rows):
        prev = {}
        for side, tab, r in row:
            if not keep(r): continue
            key = (side, tab); lst = order.setdefault(key, [])
            if r not in lst:
                p = prev.get(key)
                at_end = append_from is not None and n >= append_from
                lst.insert(len(lst) if at_end or p not in lst else lst.index(p) + 1, r)
            prev[key] = r


def master_order(sets, cmds):
    """{(side, tab): [objects]}. Vanilla part: the stock KW 1.2 build lists (main factions, then subfactions) merged in
    their stock order, each stock unit read as the object of our build that stands for it. Then the added units: merged
    first-appearance order over our queues (ordinary factories first, then the rest); a newcomer goes right after its
    predecessor in the queue that introduces it."""
    used = {real(o) for s in sets for _, _, o, _, _ in build_entries(sets[s], cmds)}
    stock_rows = []
    for row in stock_order():
        r = []
        for so in row:
            o = to_ours(so, used)
            if o:
                side, tab = info(o)
                if tab in UNIT_TABS and side in ('GDI', 'NOD', 'Alien'): r.append((side, tab, o))
        stock_rows.append(r)
    main_rows = len([1 for row, sname in zip(stock_order(), stock_names()) if not any(sname.startswith(p) for p in SUBFACTIONS)])
    names = [s for s in PRIORITY if s in sets] + sorted(s for s in sets if s not in PRIORITY and s not in SKIP)
    ours = [[(side, tab, real(o)) for _, _, o, side, tab in build_entries(sets[s], cmds)] for s in names]
    van, add = {}, {}
    # main-faction stock lists in their order; subfaction stock units and vanilla units no stock list has are appended
    _merge(van, stock_rows + ours, is_vanilla, append_from=main_rows)
    van = {k: [o for o in v if o not in EPIC_LAST] + [o for o in v if o in EPIC_LAST] for k, v in van.items()}
    _merge(add, ours, lambda r: not is_vanilla(r))
    return {k: van.get(k, []) + add.get(k, []) for k in set(van) | set(add)}


def check(sets, cmds, master):
    """Every violation of the order rules: (set, tab, message)."""
    bad = []
    for s, lst in sorted(sets.items()):
        if s in SKIP: continue
        by = {}
        for _, c, o, side, tab in build_entries(lst, cmds): by.setdefault(tab, []).append((side, real(o)))
        for tab, row in by.items():
            seen_nonvanilla = None
            for side, o in row:
                if not is_vanilla(o): seen_nonvanilla = seen_nonvanilla or o
                elif seen_nonvanilla: bad.append((s, tab, 'vanilla %s after non-vanilla %s' % (o, seen_nonvanilla)))
            for side in {x for x, _ in row}:
                m = master.get((side, tab), []); idx = [m.index(o) if o in m else -1 for x, o in row if x == side]
                if -1 in idx: bad.append((s, tab, 'not in master order: %s' % [o for x, o in row if x == side and o not in m]))
                elif idx != sorted(idx): bad.append((s, tab, '%s order differs from master: %s' % (side, [o for x, o in row if x == side])))
            if len({o for _, o in row}) != len(row): bad.append((s, tab, 'duplicate unit'))
    return bad
