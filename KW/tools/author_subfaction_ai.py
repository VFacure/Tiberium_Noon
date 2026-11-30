"""Give the six subfaction sides the skirmish AI of their main family.

Kane's Wrath lists one skirmish faction per PlayerTemplate *Side* (live-proven in C-34: with the
subfactions on their family's side the Side dropdown showed only Random, GDI, Nod, Scrin). The
subfactions therefore keep their native Side (SteelTalons, ZOCOM, BlackHand, MarkedOfKane, Reaper17,
Traveler59), exactly as stock KW does.

Everything a skirmish AI takes from its Side in this build is the personality and the opening moves
that personality names. The Firestorm AI start chain (crawler dispatch, controllers, starting funds) is
object-based: it rides on the MCV/deployment pod the template starts with, which is the family's.
So for each subfaction side this writes a copy of every family skirmish personality and of every
opening move those personalities name, with only the id (suffixed `_<Subfaction>`), PersonalityType
(stock convention: equal to the id) and Side changed. The main family assets are not touched.

    python tools/author_subfaction_ai.py      ->  _Build/source/kw-generated/SubfactionAI.xml

C-39 (docs/AI_PERSONALITIES.md): only the five vanilla skirmish personalities remain, under their stock ids
(1 Optimal / Balanced, 2 Offensive / Rusher, 3 Defensive / Turtle, 4 Guerilla, 5 Overlord / Steamroller). Each one
carries the content of Firestorm's rework of that archetype (10-14 ..._FS: crawler openings, roster budgets), so the
stock asset of the same id is overridden; every side, main and subfaction, gets the five. Firestorm's own
personalities (10-21 ..._FS: the five reworks under new ids, Nightmare and the six PVE copies) are no longer compiled
(compile_core.py skips them).

C-40 (KW 0.1.8, docs/AI_PERSONALITIES.md "Why the AI preferred epic units"): KW 1.2's unit builder sorts its candidate
list by the low 32 bits of each unit's KindOf mask (descending) before the Shape pick; TW 1.9 does not sort. The Shape
pick (the same code in both games) anchors BEST on the list's first entry, so in KW Firestorm's Hard/Brutal "BEST,
StandardDeviation 0.25" kept building whatever sorts first by KindOf bits (PRELOAD, SIEGE_WEAPON, TRANSPORT,
HUGE_VEHICLE, AIRCRAFT: the heavy, siege and epic units), not the best unit. tune() below, applied to every family
personality (main and subfaction):
  * Hard/Brutal strategy BEST 0.25 -> MIDDLE 2 (the MIDDLE branch weighs every candidate by its own score, no anchor);
  * a UnitOverride mix per family (exact pick probabilities, walked before the Shape pick; order-independent while the
    sum stays <= 100%), including the uplink roster units; Medium/Hard/Brutal (Easy keeps its adaptive choice);
  * the family's builder-picked epic (Arcus, Montauk, Conqueror) at -1% (excluded), re-allowed at 6% after 15 minutes
    by the state TN_<family>LateEpic (a state's override is read before the personality's);
  * Firestorm's epic team states (MARV, Mammoth Mk II, Kodiak, Redeemer, Dark Twilight, Hexapod, Annihilator,
    Conqueror) are replaced by _TN copies gated by TimerHeuristic StartTime 900s;
  * the Brutal "superweapon and mega unit rush" opening loses its two epic orders (_TN copy).
"""
from pathlib import Path
import sys, json, copy, re, xml.etree.ElementTree as E

sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
N = 'uri:ea.com:eala:asset'; E.register_namespace('', N); t = lambda x: '{' + N + '}' + x
FAMILIES = {'GDI': ['SteelTalons', 'ZOCOM'], 'NOD': ['BlackHand', 'MarkedOfKane'], 'Alien': ['Reaper17', 'Traveler59']}
VANILLA = {'Optimal': 1, 'Offensive': 2, 'Defensive': 3, 'Guerilla': 4, 'Overlord': 5}  # stock KW skirmish ids <n><Side><name>
FS_REWORK = re.compile(r'^1[0-4](GDI|NOD|Alien|Random)(Optimal|Offensive|Defensive|Guerilla|Overlord)_FS$')
FS_CUSTOM = re.compile(r'^(1[0-9]|2[01])(GDI|NOD|Alien|Random)\w*_FS$')  # every Firestorm skirmish personality

# ---------------------------------------------------------------- C-40 tuning
EPIC_GATE = '900s'  # epic units from 15 minutes on
EPIC_STATES = ['GDIMARV_FS', 'GDIMammothMK2_FS', 'GDIKodiak_FS', 'NODRedeemer_FS', 'NODDarkTwilight_FS',
               'AlienEradicatorHexapod_FS', 'AlienPlanetaryAnnihilator_FS', 'AlienConquerorBattleship_FS']
EPIC_OPENING_ORDERS = {'GDIMARV', 'GDIMammothMK2', 'NODRedeemer', 'NODDarkTwilight',
                       'AlienEradicatorHexapod', 'AlienPlanetaryAnnihilator', 'AlienMothership', 'AlienConquerorBattleship'}
MEGA_RUSH = re.compile(r'^(GDI|NOD|Alien)SuperweaponAndMegaUnitRush_FS$')
BUILDER_EPIC = {'GDI': 'FSC_GDIArcus', 'NOD': 'FSC_NODMontauk', 'Alien': 'AlienConquerorBattleship'}  # MaxSimultaneousOfType 1, AI flag set
LATE_EPIC_PCT = '6%'
MIX_DIFFICULTY = 'MEDIUM HARD BRUTAL'
# Exact pick probabilities (percent). Only units the AI can build at that moment take part, so the roster entries
# count only once their uplink is owned; every family list sums to <= 100 even with all three uplinks.
MIX = {
    'GDI': {  # core
        'GDIPredator': 10, 'GDIRifleSoldierSquad': 4, 'GDIMissileSoldierSquad': 4, 'GDIZoneTrooperSquad': 6,
        'GDIMammoth': 4, 'GDISonicTank': 3, 'GDIWolverine': 3, 'GDIOrca': 4, 'GDIFireHawk': 2,
        # uplink roster: Vehicle (Offensive crawler)
        'FSC_GDIHunterTank': 5, 'FSC_GDIWolf': 3, 'FSC_GDIShockwave': 3,  # C-43 A: Mammoth Tank MK.II only by support power
        'FSC_GDISheppardTank': 2, 'FSC_GDIBulldog': 2,
        # Aircraft (Support crawler)
        'FSC_GDIOrca_EP1': 3, 'FSC_GDIHurricane': 3, 'FSC_GDIPaladin': 2, 'FSC_GDIHammerhead_EP1': 2,
        # Infantry (Defensive crawler)
        'GDITitan': 3, 'GDIDisruptor': 2, 'FSC_GDIThunderhead': 2, 'FSC_GDIRhino': 2, 'FSC_GDIZoneLancerSquad': 2,
        'FSC_GDIZoneEnforcerSquad': 2, 'GDIZoneDefenderSquad': 2, 'GDIJetpackTrooper': 2},
    'NOD': {
        'NODMilitantSquad': 4, 'NODMilitantRocketSquad': 4, 'NODRaiderTank': 6, 'NODScorpionBuggy': 4, 'NODAttackBike': 3,
        'NODFlameTank': 4, 'NODStealthTank': 4, 'NODAvatar': 3, 'NODVenom': 2, 'NODVertigo': 3, 'NODBlackHandSquad': 3,
        'NODSpecterArtillery': 2, 'NODBeamCannon': 3, 'NODShadowSquad': 2,
        # Vehicle (Offensive crawler)
        'FSC_NODScorpionTank_EP1': 4, 'FSC_NODWidow': 3, 'FSC_NODFlameTank_EP1': 3, 'FSC_NODStealthTank_EP1': 3,
        'FSC_NODCenturion': 2,  # C-43 A: Eiffel only by support power
        # Aircraft (Support crawler)
        'FSC_NODSalamander': 3, 'FSC_NODViper': 3, 'FSC_NODCobra': 3, 'FSC_NODHarpy': 2, 'FSC_NODSiren': 2, 'FSC_NODBasilisk': 2,
        # Infantry (Defensive crawler)
        'NODAvengerTank': 3, 'NODToxinTank': 2, 'NODSpiderDrone': 2, 'FSC_NODMantis': 2,  # C-43 B: the ground Mantis (Defensive crawler); the aerial one is deleted
        'NODObliterator': 2,
        'NODDecimatorSquad': 2, 'FSC_NODTemplarSquad': 2, 'FSC_NODIndra': 1, 'FSC_NODUnderminer': 1, 'NODTerrorDrone': 1},
    'Alien': {  # Scrin has no uplinks
        'AlienBuzzers': 2, 'AlienShockTrooperSquad': 6, 'AlienRavagerSquad': 3, 'AlienDevourerTank': 8, 'AlienCorrupter': 4,
        'AlienAnnihilatorTripod': 6, 'AlienGuardianTank': 3, 'AlienRazorback': 3, 'AlienStingray': 4, 'AlienStormrider': 6,
        'AlienDevastatorWarship': 4, 'AlienPlanetaryAssaultCarrier': 3, 'AlienWraith': 3, 'AlienScourgeGunship': 2,
        'FSC_AlienShardWalker': 3, 'FSC_AlienPhantasm': 2, 'AlienHunterSquad': 2, 'AlienHiveStalkerSquad': 2},
}
assert all(sum(m.values()) <= 100 for m in MIX.values()), {f: sum(m.values()) for f, m in MIX.items()}


def el(tag, **a):
    e = E.Element(t(tag))
    for k, v in a.items(): e.set(k, v)
    return e


def tn_assets(states_dir, moves):
    """The _TN epic team states (timer-gated), the late-epic override states, the _TN mega-rush openings."""
    out, rows = [], []
    for sid in EPIC_STATES:
        s = copy.deepcopy(next(e for e in E.parse(states_dir / (sid + '.xml')).getroot() if e.tag == t('AIStrategicStateDefinition')))
        h = s.find(t('Heuristic')); assert h is not None and h.find(t('LateGameHeuristic')) is not None, sid
        h.append(el('TimerHeuristic', StartTime=EPIC_GATE, EndTime='-1s'))
        s.set('id', sid[:-3] + '_TN'); out.append(s); rows.append({'state': s.get('id'), 'copy_of': sid, 'added': 'TimerHeuristic ' + EPIC_GATE})
    for fam, unit in BUILDER_EPIC.items():
        s = el('AIStrategicStateDefinition', id='TN_%sLateEpic' % fam, UnitUpgradeMultiplier='0')
        h = el('Heuristic'); h.append(el('ConstantHeuristic', Weight='999')); h.append(el('LateGameHeuristic'))
        h.append(el('TimerHeuristic', StartTime=EPIC_GATE, EndTime='-1s')); s.append(h)
        s.append(el('UnitOverride', UnitName=unit, Percentage=LATE_EPIC_PCT, Difficulty='EASY MEDIUM HARD BRUTAL'))
        out.append(s); rows.append({'state': s.get('id'), 'unit': unit, 'percentage': LATE_EPIC_PCT, 'from': EPIC_GATE})
    for mid in sorted(m for m in moves if MEGA_RUSH.match(m)):
        m = copy.deepcopy(moves[mid]); gone = [o.get('Build') for o in m.findall(t('Order')) if o.get('Build') in EPIC_OPENING_ORDERS]
        for o in list(m.findall(t('Order'))):
            if o.get('Build') in EPIC_OPENING_ORDERS: m.remove(o)
        m.set('id', mid[:-3] + '_TN'); moves[m.get('id')] = m; out.append(m)
        rows.append({'opening': m.get('id'), 'copy_of': mid, 'removed_orders': gone})
    return out, rows


def tune(p, family):
    """C-40 changes on one family personality (main or subfaction copy). Returns what changed."""
    ch = {'strategy': [], 'states': [], 'openings': [], 'overrides': 0}
    for s in p.findall(t('UnitBuilderUnitChoiceStrategy')):
        if s.get('Shape') == 'BEST' and set(s.get('Difficulty', '').split()) & {'HARD', 'BRUTAL'}:
            ch['strategy'].append('%s: BEST %s -> MIDDLE 2' % (s.get('Difficulty'), s.get('StandardDeviation')))
            s.set('Shape', 'MIDDLE'); s.set('StandardDeviation', '2')
    kids = list(p)
    for s in p.findall(t('States')):
        if s.get('State') in EPIC_STATES: ch['states'].append(s.get('State')); s.set('State', s.get('State')[:-3] + '_TN')
    for om in p.findall(t('OpeningMove')):
        if MEGA_RUSH.match(om.get('Name') or ''): ch['openings'].append(om.get('Name')); om.set('Name', om.get('Name')[:-3] + '_TN')
    last_state = max(i for i, e in enumerate(kids) if e.tag == t('States'))
    p.insert(last_state + 1, el('States', State='TN_%sLateEpic' % family, Difficulty='EASY MEDIUM HARD BRUTAL'))
    p.append(el('UnitOverride', UnitName=BUILDER_EPIC[family], Percentage='-1%', Difficulty='EASY MEDIUM HARD BRUTAL'))
    for unit, pct in MIX[family].items():
        p.append(el('UnitOverride', UnitName=unit, Percentage='%d%%' % pct, Difficulty=MIX_DIFFICULTY))
    ch['overrides'] = 1 + len(MIX[family])
    return ch


def personalities():
    out = []
    for p in sorted((B / 'recovered-native/AIPersonalityDefinition').glob('*.xml')):
        for e in E.parse(p).getroot():
            if e.tag == t('AIPersonalityDefinition') and e.get('SkirmishPersonality') == 'True':
                sides = [s.text for s in e.findall(t('Side'))]
                assert len(sides) == 1, (e.get('id'), sides)
                m = FS_REWORK.match(e.get('id') or '')
                if m: out.append((m.group(1), e, VANILLA[m.group(2)], m.group(2)))  # Random's Side is Null; its stock ids say Random
    assert len(out) == 20, len(out)  # 5 archetypes x GDI, NOD, Alien, Random
    return out


def opening_moves():
    """Effective definitions, as compile_core.py resolves them: the overlay replaces the native file."""
    moves = {}
    for p in sorted((B / 'recovered-native/SkirmishOpeningMove').glob('*.xml')):
        for e in E.parse(p).getroot():
            if e.tag == t('SkirmishOpeningMove'): moves[e.get('id')] = e
    overlay = B / 'source/kw-generated/OpeningPlans.xml'
    if overlay.exists():
        for e in E.parse(overlay).getroot():
            if e.tag == t('SkirmishOpeningMove'): moves[e.get('id')] = e
    return moves


def main():
    moves = opening_moves(); root = E.Element(t('AssetDeclaration')); rows = []; cloned_moves = set()
    tn, tn_rows = tn_assets(B / 'recovered-native/AIStrategicStateDefinition', moves)  # C-40
    for a in tn: root.append(a)
    for family, p, n, arch in personalities():
        # the main side's own vanilla id, with the rework's content (overrides the stock asset of that id)
        v = copy.deepcopy(p); vid = '%d%s%s' % (n, family, arch); v.set('id', vid); v.set('PersonalityType', vid)
        for e in v.iter():  # Random points at the per-faction personalities: point it at their vanilla ids too
            r = FS_REWORK.match(e.get('Personality') or '')
            if r: e.set('Personality', '%d%s%s' % (VANILLA[r.group(2)], r.group(1), r.group(2)))
        c40 = tune(v, family) if family in MIX else None
        root.append(v)
        rows.append({'personality': vid, 'copy_of': p.get('id'), 'family': family, 'side': family,
                     'opening_moves': [om.get('Name') for om in v.findall(t('OpeningMove'))], 'c40': c40})
        for member in FAMILIES.get(family, []):
            c = copy.deepcopy(p); new = '%d%s%s' % (n, member, arch)
            c.set('id', new); c.set('PersonalityType', new)
            c40 = tune(c, family)
            for s in c.findall(t('Side')): s.text = member
            names = []
            for om in c.findall(t('OpeningMove')):
                name = om.get('Name'); assert name in moves, (p.get('id'), name)
                assert (moves[name].get('Side') or family).lower() == family.lower(), (name, moves[name].get('Side'))
                om.set('Name', name + '_' + member); names.append(name)
                if (name, member) not in cloned_moves:
                    m = copy.deepcopy(moves[name]); m.set('id', name + '_' + member); m.set('Side', member)
                    root.append(m); cloned_moves.add((name, member))
            root.append(c)
            rows.append({'personality': new, 'copy_of': p.get('id'), 'family': family, 'side': member, 'opening_moves': names, 'c40': c40})
    per_side = {m: sum(r['side'] == m for r in rows) for m in [*FAMILIES, 'Random', *[x for ms in FAMILIES.values() for x in ms]]}
    assert all(v == 5 for v in per_side.values()), per_side
    for e in root.iter():
        if e.text is not None and not e.text.strip(): e.text = None
        e.tail = None
    E.indent(root, space='  ')
    out = B / 'source/kw-generated/SubfactionAI.xml'
    # The native declaration form (the game's own loader rejected ElementTree's single-quoted one once).
    out.write_bytes(b'<?xml version="1.0"?>\n' + E.tostring(root, encoding='utf-8'))
    report = {'file': str(out.relative_to(B)), 'personalities': rows, 'per_side': per_side,
              'opening_moves': sorted(m + '_' + s for m, s in cloned_moves), 'main_family_assets_changed': False,
              'c40_assets': tn_rows, 'c40_mix': MIX, 'c40_builder_epic': BUILDER_EPIC}
    (B / 'reports/subfaction-ai-authoring.json').write_text(json.dumps(report, indent=2))
    print('Authored', len(rows), 'vanilla skirmish personalities (5 per side) and', len(cloned_moves), 'opening moves', per_side)


if __name__ == '__main__':
    main()
