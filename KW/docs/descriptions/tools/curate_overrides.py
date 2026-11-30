#!/usr/bin/env python
"""Build the reviewed description overrides for Nod and Scrin (ALIEN), M-16 / STEP 2.

    python curate_overrides.py            writes overrides/nod.json, overrides/alien.json and overrides/<faction>_stats.json

Method: data-driven draft (gen_descriptions) + hand tables below (type choices, long-line
shortening, free-text decisions, damage overrides).  The JSON written here is the reviewed
artifact; `gen_descriptions.py --overrides` validates it against DESCRIPTION_STANDARD.md.
Text conventions: NBSP is U+00A0, a line break is the two characters backslash + n.
"""
import sys, os, re, json, collections
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_descriptions as g

NL, BULLET = g.NL, g.BULLET
OUT = os.path.join(g.OUT, 'overrides')

# ------------------------------------------------------------------ hand tables
TYPE_BY_ID = {
    # Scrin
    'AlienAssimilator': 'Utility Vehicle', 'AlienConquerorBattleship': 'Superheavy Capital Ship', 'AlienControlCenter': 'Advanced Tech Structure',
    'AlienCultist': 'Special Infantry', 'AlienDevastatorWarship': 'Heavy Artillery Cruiser', 'AlienDronePlatform': 'Production Structure',
    'AlienExplorer': 'Utility Vehicle', 'AlienFoundry': 'Production Structure', 'AlienGateway': 'Production Structure', 'AlienHarvester': 'Utility Vehicle',
    'AlienMCV': 'Construction Aircraft', 'AlienMastermind': 'Commando', 'AlienMechapede': 'Utility Vehicle', 'AlienMiniMCVOutpost': 'Support Structure',
    'AlienMobileWarpBeacon': 'Heavy Utility Walker', 'AlienMoneyCrate': 'Support Structure', 'AlienPhaseGenerator': 'Advanced Base Defense',
    'AlienPlanetaryAnnihilator': 'Superheavy Walker', 'AlienPlanetaryAssaultCarrier': 'Heavy Capital Ship', 'AlienPortal': 'Production Structure',
    'AlienPowerProjector': 'Power Structure', 'AlienReactor': 'Advanced Tech Structure', 'AlienReaver': 'Light Vehicle', 'AlienRiftGenerator': 'Strategic Structure',
    'AlienStatisChamber': 'Advanced Production Structure', 'AlienTiberiumTower': 'Resource Structure', 'AlienWarpBeacon': 'Advanced Production Structure',
    'FSC_AlienDemeterTank': 'Heavy Tank', 'FSC_AlienDominatorRavager': 'Heavy Walker', 'FSC_AlienPhantasm': 'Hovercraft', 'FSC_AlienShardWalker': 'Light Walker',
    # Nod
    'FSC_NODBunkerTruck': 'Bunker Vehicle', 'FSC_NODEnlightened': 'Advanced Cyborg Infantry', 'FSC_NODEnlightenedSquad': 'Advanced Cyborg Infantry',
    'FSC_NODIndra': 'Medium Artillery', 'FSC_NODMetaUnit': 'Superheavy Walker', 'FSC_NODStealthTank_EP1': 'Hit and Run Tank',
    'FSC_NODSupportCrawler_StructureAircraft': 'Armed Production Structure', 'FSC_NODSupportCrawler_StructureVehicle': 'Armed Production Structure',
    'FSC_NODUnderminer': 'Medium Artillery', 'FSC_SupplyAirliftNOD': 'Transport Aircraft', 'NODArmageddonBomber': 'Heavy Aircraft', 'NODAvatar': 'Heavy Walker',
    'NODCarryall': 'Transport Aircraft', 'NODConstructionYard': 'Production Structure', 'NODCrane': 'Support Structure', 'NODCyborgCommando': 'Commando',
    'NODDropZone': 'Production Structure', 'NODEmissary': 'Utility Vehicle', 'NODHandOfNOD': 'Production Structure', 'NODHangar': 'Production Structure',
    'NODHarvester': 'Utility Vehicle', 'NODLeviathan': 'Heavy Artillery Cruiser', 'NODMCV': 'Construction Vehicle', 'NODMiniMCVOutpost': 'Support Structure',
    'NODNukeFacilityPowerPlant': 'Power Structure', 'NODOperationsCenter': 'Advanced Tech Structure', 'NODParkedBeamCannon': 'Utility Vehicle',
    'NODParkedCarryall': 'Transport Aircraft', 'NODPhantom': 'Utility Vehicle', 'NODPowerPlant': 'Power Structure', 'NODPropagandaTower': 'Support Structure',
    'NODReckoner': 'Transport Vehicle', 'NODReckonerDeployed': 'Bunker Vehicle', 'NODRedeemer': 'Superheavy Walker', 'NODRefinery': 'Resource Structure',
    'NODSaboteur': 'Special Infantry', 'NODSecretShrine': 'Advanced Production Structure', 'NODTechAssemblyPlant': 'Advanced Tech Structure',
    'NODTempleOfNOD': 'Strategic Structure', 'NODTiberiumLiquidationFacility': 'Advanced Resource Structure', 'NODTiberiumSilo': 'Resource Structure',
}
TYPE_BY_ID.update({
    'FSC_SupplyDepartureNOD': 'Transport Aircraft', 'NODCarryallInfantry': 'Transport Aircraft', 'NODCarryallInfantry_TemplarDrop': 'Transport Aircraft',
    'NODCarryallVehicle': 'Transport Aircraft', 'NODCarryallVehicle_PhantomStealthTank': 'Transport Aircraft', 'NODMoneyCrate': 'Support Structure',
    'NODParkedFlameTank': 'Medium Tank', 'NODParkedMCV': 'Construction Vehicle', 'NODParkedRaiderBuggy': 'Light Vehicle', 'NODParkedRaiderTank': 'Light Tank',
    'NODParkedStealthTank': 'Hit and Run Tank', 'NODParkedVenom': 'Light Aircraft', 'NODParkedVertigoBomber': 'Stealth Bomber',
    'NODVertigo_AirDispersion': 'Stealth Bomber', 'NODVertigo_DeployMines': 'Stealth Bomber', 'NODVertigo_SeedTiberium': 'Stealth Bomber',
    'NODVertigo_SeedTiberiumBlue': 'Stealth Bomber', 'AlienCultistSquad': 'Special Infantry'})
TYPE_NORM = dict(g.TYPE_NORMALISE)
TYPE_NORM.update({'Hit and Run tank': 'Hit and Run Tank', 'Support structure': 'Support Structure', 'Advanced Base Defence': 'Advanced Base Defense',
                  'Base Defence': 'Base Defense', 'Elite Base Defence': 'Elite Base Defense', 'Heavy Cyborg Infantry': 'Advanced Cyborg Infantry'})

# abilities whose text is too long or is a flavour sentence: one line -> list of short lines (None drops it)
ABIL_MAP = {
    'Ichor Radiation - Damages nearby enemy human Infantry and heals nearby Tiberium-Based Units and Structures':
        ['Ichor Radiation: damages enemy Infantry nearby', 'Ichor Radiation: heals nearby Tiberium-Based allies'],
    'Weapon can heal allied Tiberium-Based Units and Structures': ['Weapon heals Tiberium-Based allies'],
    'Weapon slows down enemy Treaded Vehicles and Walkers': ['Weapon slows enemy Treaded Vehicles, Walkers'],
    'Heals and increases the combat effectiveness of nearby allied Infantry': ['Heals and empowers nearby allied Infantry'],
    'Mind Control: Take Control of any enemy unit': ['Mind Control: takes control of an enemy unit'],
    'Mind Control: Take Control of any enemy unit or structure': ['Mind Control: takes over an enemy unit or Structure'],
    'Fires a constant laser at a specified target causing mechanical units and Structures to become temporarily disabled': ['EMP laser: disables Vehicles and Structures'],
    'Rage Generator - Causes nearby enemies in the Area-of-Effect to attack their own allies': ['Rage Generator: nearby enemies attack their allies'],
    'Spots targets for Behemoth Walkers, Specter Artilleries, and Devastator Warships': ['Spots targets for Scrin artillery'],
    'Explodes on death when killed by certain weapons or when crushed': ['Explodes on death'],
    'Can be charged up by a Shock Trooper Squad or a Stingray': ['Charged by Shock Troopers or Stingrays'],
    'Can be charged up by Beam Cannons (Maximum of 3)': ['Charged by Beam Cannons (up to 3)'],
    'Gathers and deposits Ichor at a nearby Ichor Extractor': ['Gathers Ichor for an Ichor Extractor'],
    'Gathers and deposits Tiberium at a nearby Tiberium Refinery': ['Gathers Tiberium for a Tiberium Refinery'],
    'Stores 30000 units of Tiberium, allowing for a greater maximum reserve': ['Stores 30000 Tiberium'],
    'Only one Phase Generator may be built at a time': ['Limit: one Phase Generator at a time'],
    'Only one Incinerator Tower may be built at a time': ['Limit: one Incinerator Tower at a time'],
    'Only one Mastermind may be trained at a time': ['Limit: one Mastermind at a time'],
    'Destroys incoming missile and plasma disc projectiles': ['Destroys incoming missiles and plasma discs'],
    'Infects Vehicles and damages them over time': ['Infects Vehicles (damage over time)'],
    'Upgrades (For Slaved Buzzers):': ['Upgrades also apply to Slaved Buzzers'],
    'Ichor Plating (Stasis Chamber)': None,                    # upgrade line wrongly parsed as an ability (Buzzer Hive)
    'Launches Web Nets at Infantry units': ['Launches Web Nets at Infantry'],
    'Charge Defenses (Maximum of 3)': ['Charge Defenses (up to 3)'], 'Charge Defenses (Maximum of 1 Squad)': ['Charge Defenses (1 Squad)'],
    'Select Upgrade Modules': ['Select Upgrade Modules'],
    'Can Pack up into an Emissary': None, 'Can Pack up into an Explorer': None,
}
# free-text lines (no standard topic) -> ability lines, [] drops (covered by a field or flavour)
FREE_MAP = {
    'Detects stealth.': ['Detects Stealth'], 'Detects Stealth (100m)': ['Detects Stealth (100m)'],
    'Mobile aircraft and vehicle production platform. / Deploy to produce units, build Tiberium Silos and research upgrades.': ['Deploys to produce units and Tiberium Silos'],
    'Mobile vehicle production platform. / Deploy to produce units, build Tiberium Silos and research upgrades.': ['Deploys to produce units and Tiberium Silos'],
    'Mobile production platform. / Trains infantry and produces specialized vehicles. / Researches Subterranean Operations Uplink (Defensive).':
        ['Deploys to train Infantry and produce Vehicles', 'Researches Subterranean Uplink (Defensive)'],
    'Unlocks high tech units and Structures': [], 'Unlocks advanced units and Structures': [], 'Allows access to advanced technology': [],
    'Infantry Tech Center / Unlocks advanced units': [], 'Infantry Tech Center / Trains Cybernetic Nod Infantry and unlocks advanced units and Structures': [],
    'Provides structure production queues': ['Provides structure production queues'], 'Provides an extra structure production queue': ['Provides an extra structure queue'],
    'Provides additional Ground Control': ['Provides additional Ground Control'], 'Provides 20 Power Points': [], 'Provides 30 Power Points': [],
    'Produces Scrin Vehicles': [], 'Produces Scrin Infantry': [], 'Deploys Scrin Aircraft': [], 'Deploys Nod Vehicles': [], 'Deploys Nod Aircraft': [],
    'Deploys Scrin Aircraft and the Conqueror Battleship': [], 'Deploys Scrin Vehicles, the Eradicator Hexapod, and the Planetary Annihilator': [],
    'Deploys Nod Vehicles, and constructs the Redeemer and the Dark Twilight': [], 'Trains Nod infantry. / Researches Cybernetic Augmentation.': [],
    'Build this crate to provide your allies with resource donations when in need': ['Provides resource donations to allies'],
    'Charges the Overlord\'s Wrath Superweapon': ['Charges the Overlord\'s Wrath Superweapon'],
    'Accelerates Tiberium growth. / Generates $80 per second; $160 with Overlord\'s Blessing.': ['Accelerates Tiberium growth', 'Generates $80 per second ($160 with Blessing)'],
    'Comes with an Ichor Harvester to allow the gathering of resources / Processes and stores Ichor': ['Comes with an Ichor Harvester', 'Processes and stores Ichor'],
    'Comes with a Stealthed Harvester to allow the gathering of resources / Processes Tiberium / Stores 3000 units of Tiberium':
        ['Comes with a Stealthed Harvester', 'Processes Tiberium', 'Stores 3000 Tiberium'],
    'Enables wall construction': ['Enables wall construction'], 'Launches the Nuclear Missile Superweapon': ['Launches the Nuclear Missile Superweapon'],
    'Stores Tiberium. / Generates $40 per second.': ['Stores Tiberium', 'Generates $40 per second'],
    'Heavy hover tank armed with gravity lasers.': [], 'Fast walker armed with Tiberium shard weapons.': [], 'Heavy artillery vehicle armed with lasers and rockets.': [],
    'Laser walker with an infantry garrison.': ['Carries a garrison of Infantry'],
    'Summoned by Montauk. Clears garrisoned structures.': ['Can clear garrisoned Structures', 'Summoned by Montauk'], 'Summoned by Montauk.': ['Summoned by Montauk'],
    'Deploys to disable ground targets with an EMP lasso.': ['Deploys to disable ground targets (EMP lasso)'],
    'Stealth anti-air vehicle. / Switches between sequential and burst fire.': ['Switches between sequential and burst fire'],
    'Heavy flame walker. / Strong vs. infantry and structures. / Boosts nearby allied infantry firing speed and armor.': ['Boosts nearby allied Infantry (speed and armor)'],
}
# objects whose damage comes from spawned drones/scripts the template walk cannot see: (damage list, strong-vs list, note)
DAMAGE_OVR = {
    # armed through laser/stream/linear-damage nuggets the template walk cannot read: damage type from the old text and the weapon names (unverified)
    'NODIncineratorTower': (['BLAST'], None, 'damage type BLAST set by hand: the heat ray is a linear-damage nugget the data walk cannot read (flame weapons are BLAST since round 6)'),
    'FSC_NODOffensiveCrawler': (['LASER', 'BLAST'], None, 'damage types set by hand from the weapon names (BLaser, flame weapon); laser nugget damage not readable'),
    'FSC_NODOffensiveCrawler_Deployed': (['LASER', 'BLAST'], None, 'damage types set by hand from the weapon names (BLaser, flame weapon); laser nugget damage not readable'),
    'FSC_AlienPhantasm': (['LASER'], None, 'damage type LASER set by hand from the weapon name (gravity laser emitter) and the old text; laser nugget damage not readable'),
}

LONG = 52
MISSING = []


def short(name):
    return name


# ------------------------------------------------------------------ drafting
def spawned_weapons(P, o):
    out = []
    for sp in g.iter_t(o, 'SpawnTemplate'):
        t = (sp.text or '').strip()
        s = P.objs.get(t)
        if s is not None:
            b, u = g.object_weapons(s); out += b + u
    return out


def all_weapons(o):
    """Like g.object_weapons but keeps weapons gated by ObjectStatus (deployed crawlers carry only those)."""
    out = []
    for w in g.iter_t(o, 'Weapon'):
        t = w.get('Template')
        if t and not t.endswith(('_Veteran', '_Elite', '_Heroic')): out.append(t)
    return out


def damage_of(P, o):
    base, upg = g.object_weapons(o)
    sp = spawned_weapons(P, o)
    dts = collections.Counter(); anti = set()
    for t in base + upg + sp:
        r, a = g.weapon_damage(P, t); dts.update(r); anti |= a
    if not dts:
        for t in all_weapons(o):
            r, a = g.weapon_damage(P, t); dts.update(r); anti |= a
    top = max(dts.values()) if dts else 0
    names = [k for k, v in dts.most_common() if v >= 0.3 * top][:3]
    strong = g.strong_vs(P, names, anti) if names else []
    return names, strong, bool(sp)


def dedupe(seq):
    seen = set(); out = []
    for x in seq:
        if x and x not in seen:
            seen.add(x); out.append(x)
    return out


def verify_ability(P, o, text):
    """True verified, False contradicted by data, None cannot be checked from data."""
    tags = {g.local(e.tag) for e in o.iter()}
    kind = set(o.get('KindOf', '').split())
    t = text.lower()
    if t.startswith('detects stealth'): return 'StealthDetectorUpdate' in tags
    if t.startswith('stealthed'): return bool({'StealthUpdate', 'StealthUpgrade'} & tags)
    if t == 'enables radar': return bool({'RadarBehavior', 'RadarUpgrade'} & tags)
    if t == 'heals in tiberium': return 'HEALED_BY_TIBERIUM' in kind
    return None


def final_unit_abilities(P, oid, o, d, notes, ver, cur_o=None):
    abil = [(n, w) for n, w in d['abil']]
    cur = P.s((cur_o if cur_o is not None else o).get('Description'))
    topics, _ = g.parse_desc(cur)
    out = []
    for n, w in abil:
        base = re.sub(r' \(.*\)$', '', n)
        if n in ABIL_MAP or base in ABIL_MAP:
            m = ABIL_MAP.get(n, ABIL_MAP.get(base))
            for x in (m or []): out.append((x, w))
        else: out.append((n, w))
    for line in topics.get('(untitled)', []):
        pass
    free = ' / '.join(topics.get('(untitled)', []))
    if free:
        if free in FREE_MAP:
            out += [(x, '') for x in FREE_MAP[free]]
        else:
            notes.append(f'UNMAPPED free text: {free}')
    have = {n for n, _ in out}
    if 'Dig In/Out' in have: out = [(n, w) for n, w in out if n not in ('Dig In', 'Dig Out')]
    elif {'Dig In', 'Dig Out'} <= have:
        out = [(n, w) for n, w in out if n not in ('Dig In', 'Dig Out')] + [('Dig In/Out', '')]
    res = []
    for n, w in dedupe(out):
        if n == 'None' or n.endswith(':'): continue
        v = verify_ability(P, o, n)
        if v is True: ver['verified'].append(n)
        elif v is False: ver['contradicted'].append(n); notes.append(f'ability "{n}" is not backed by the object data (kept from the old text, check live)')
        else: ver['unverifiable'].append(n)
        res.append((n, w))
    return res


def bullets_cap(items, cap):
    if not items: return BULLET + 'None'
    shown = [BULLET + (f'{n} ({w})' if w else n) for n, w in items[:cap]]
    if len(items) > cap: shown.append(BULLET + f'and {len(items) - cap} more')
    return NL.join(shown)


def lst(names, cap=8):
    names = dedupe(names)
    if not names: return BULLET + 'None'
    shown = [BULLET + n for n in names[:cap]]
    if len(names) > cap: shown.append(BULLET + f'and {len(names) - cap} more')
    return NL.join(shown)


def build(P, oid, o):
    notes = []; ver = {'verified': [], 'contradicted': [], 'unverifiable': []}
    kind = 'structure' if g.category(o) == 'structure' else 'unit'
    cur_t = P.s(o.get('TypeDescription'))
    head = g.split_type(cur_t)[0]
    head = TYPE_NORM.get(head, head)
    baseid = re.sub(r'(PVEGameMode)?(Unpacking)?$', '', oid)
    typ = TYPE_BY_ID.get(oid) or TYPE_BY_ID.get(baseid) or (head if head in g.TYPE_LIST else None)
    if typ is None: MISSING.append(oid); typ = 'Basic Infantry'
    if (oid in TYPE_BY_ID or baseid in TYPE_BY_ID) and head != typ and head: notes.append(f'type: was "{head}", set to "{typ}"')
    elif not cur_t: notes.append(f'type: object had no type text, chose "{typ}"')
    ocur = o; data_id, data_o = oid, o
    for hc in g.iter_t(o, 'InitialPayload'):
        pl = P.objs.get(hc.get('Name'))
        if pl is not None and not damage_of(P, o)[0]:
            data_id, data_o = hc.get('Name'), pl; notes.append(f'squad: damage, abilities and upgrades read from its member {data_id}'); break
    o = data_o
    names, strong, via_spawn = damage_of(P, o)
    if via_spawn: notes.append('damage type and strong vs. read from the spawned units')
    if oid in DAMAGE_OVR:
        names, strong, why = DAMAGE_OVR[oid]; notes.append(why)
        if strong is None: strong = g.strong_vs(P, names, {'ANTI_GROUND'})
    d = (g.draft_structure if kind == 'structure' else g.draft_unit)(P, data_id, o)
    # carried abilities, as run() does
    derived = {n for n, _ in d['abil']}
    raw = [b for b in g.parse_desc(P.s(ocur.get('Description')))[0].get('Abilities', []) if b and b != 'None']
    hand = [b for b in raw if re.sub(r' \(.*\)$', '', b) not in derived]
    d['abil'] = d['abil'] + [(b, '') for b in hand]
    abil = final_unit_abilities(P, oid, o, d, notes, ver, ocur)
    def where_short(w):
        if 'Crawler' in w and '(Deployed' in w: return 'Deployed crawler'
        return w.replace('Tiberium Chemical Plant', 'Chemical Plant')
    if kind == 'structure': abil = [(n, w) for n, w in abil if not n.startswith('Researches ')]
    upgs = [(n, where_short(w)) for n, w in d['upgs']]
    t = f"{typ}. Damage Type: {', '.join(names) if names else 'None'}{NL}Strong vs. {', '.join(strong) if strong else 'None'}."
    if kind == 'unit':
        desc = f"Abilities:{NL}{bullets_cap(abil, 99)}{NL}Upgrades:{NL}{bullets_cap(upgs, 99)}"
        ab_n, up_n = len(abil), len(upgs)
        cap_up = 99
        # length rule: at most 16 lines in Type + Desc together
        def lines(a_cap, u_cap):
            return 2 + 1 + (min(len(abil), a_cap) + (1 if len(abil) > a_cap else 0) or 1) + 1 + (min(len(upgs), u_cap) + (1 if len(upgs) > u_cap else 0) or 1)
        a_cap, u_cap = 99, 99
        while lines(a_cap, u_cap) > 16 and (u_cap > 1 or a_cap > 1):
            if u_cap >= a_cap and u_cap > 1: u_cap = max(1, min(len(upgs), u_cap) - 1)
            else: a_cap = max(1, min(len(abil), a_cap) - 1)
        if (a_cap, u_cap) != (99, 99): notes.append(f'list capped for the 16-line limit (abilities {min(len(abil), a_cap)} of {len(abil)}, upgrades {min(len(upgs), u_cap)} of {len(upgs)})')
        desc = f"Abilities:{NL}{bullets_cap(abil, a_cap)}{NL}Upgrades:{NL}{bullets_cap(upgs, u_cap)}"
    else:
        one = lambda items: ', '.join(dedupe(items)) if items else 'None'
        named = lambda xs: [x for x in xs if x and not x.startswith(('FSC_', 'Alien', 'NOD'))]
        unnamed = [x for x in d['unlocks'] + d['produces'] + d['built_at'] + d['requires'] if x.startswith(('FSC_', 'Alien', 'NOD'))]
        if unnamed: notes.append('objects without a display name left out of lists: ' + ', '.join(sorted(set(unnamed))))
        desc = (f"Built at: {one(named(d['built_at']))}{NL}Power: {d['power']}{NL}Requires: {one(named(d['requires']))}{NL}"
                f"Produces:{NL}{lst(named(d['produces']))}{NL}Researches:{NL}{lst(d['researches'])}{NL}Unlocks:{NL}{lst(named(d['unlocks']))}{NL}"
                f"Abilities:{NL}{bullets_cap(abil, 8)}{NL}Upgrades:{NL}{bullets_cap(upgs, 8)}")
    return dict(kind=kind, type=t, desc=desc, notes=notes, ver=ver)


def main():
    TW = g.Port('TW'); KWp = g.Port('KW')
    os.makedirs(OUT, exist_ok=True)
    for fac, fname in (('NOD', 'nod'), ('ALIEN', 'alien')):
        groups = collections.OrderedDict()
        for oid, o in sorted(TW.objs.items()):
            if (o.get('Side') or '').upper() == fac and o.get('TypeDescription'):
                groups.setdefault((o.get('TypeDescription'), o.get('Description') or ''), []).append(oid)
        entries = []; stats = collections.Counter(); allver = collections.defaultdict(collections.Counter); problems = []
        for (tk, dk), ids in groups.items():
            prim = sorted(ids, key=lambda i: (i.endswith('PVEGameMode'), i))[0]
            b = build(TW, prim, TW.objs[prim])
            alts = {}
            for i in ids:
                if i == prim: continue
                bi = build(TW, i, TW.objs[i])
                if (bi['type'], bi['desc']) != (b['type'], b['desc']): alts[i] = bi
            if alts: b['notes'].append('shared label: the text of ' + prim + ' is used for ' + ', '.join(ids) + '; their own drafts differ in: ' + ', '.join(sorted(alts)))
            kw_ids = [i for i in ids if i in KWp.objs]
            kw_keys = sorted({(KWp.objs[i].get('TypeDescription'), KWp.objs[i].get('Description') or '') for i in kw_ids})
            e = dict(faction=fac, ports=['TW'] + (['KW'] if kw_ids else []), primary=prim, ids=ids, kw_ids=kw_ids, type_key=tk, desc_key=dk, kind=b['kind'],
                     type=b['type'], desc=b['desc'], notes=b['notes'], unverified=sorted(set(b['ver']['unverifiable'])), contradicted=sorted(set(b['ver']['contradicted'])))
            if kw_keys != [(tk, dk)] and kw_ids: e['kw_keys'] = [list(k) for k in kw_keys]
            entries.append(e)
            for k, v in b['ver'].items():
                for n in v: allver[k][n] += 1
            stats['groups'] += 1; stats['objects'] += len(ids)
        json.dump(dict(faction=fac, standard='DESCRIPTION_STANDARD.md', entries=entries), open(os.path.join(OUT, fname + '.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        json.dump(dict(stats=stats, **{k: dict(v) for k, v in allver.items()}), open(os.path.join(OUT, fname + '_stats.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print('MISSING TYPES', sorted(set(MISSING))); print(fac, dict(stats), {k: sum(v.values()) for k, v in allver.items()})


if __name__ == '__main__':
    main()
