"""C-40: what each of the 50 skirmish personalities can and will build, per phase, before (KW 0.1.7) and after (0.1.8).

    python tools/dump_ai_build_c40.py      ->  reports/ai-build-c40.json  (summary printed)

Before = the Firestorm reworks as C-39 compiled them (recovered-native 10-14 ..._FS, copied under the vanilla ids).
After  = kw-generated/SubfactionAI.xml as tools/author_subfaction_ai.py writes it now.
Phases: opening (the opening-move orders, per difficulty), early/mid (before 15:00) and late (15:00 on; the epic gate).
For each phase: how the general unit builder chooses on each difficulty (strategy, and in KW 1.2 what that strategy
anchors on: docs/AI_PERSONALITIES.md), the UnitOverride mix (exact pick probabilities; roster units by uplink), which
epic units can be built and by what (builder, team state, opening), and which uplink roster units take part.
The unit pool per family is read from the compiled candidate stream: units with the AI flag
UnitBuilderStandardCombatUnit offered by that family's command sets (reports/ai-roster-c38.json gives the uplinks).
"""
from pathlib import Path
import sys, json, re, copy, xml.etree.ElementTree as E
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; sys.path.insert(0, str(F / 'tools'))
import author_subfaction_ai as A

N = '{uri:ea.com:eala:asset}'
roster = json.loads((F / 'reports/ai-roster-c38.json').read_text())
UPLINK = {r['unit']: r['uplink'].replace('Upgrade_FSC_', '') for r in roster['units']}
EPIC_UNITS = {'GDIMARV', 'GDIMammothMK2', 'GDIKodiak', 'NODRedeemer', 'NODDarkTwilight', 'AlienEradicatorHexapod',
              'AlienPlanetaryAnnihilator', 'AlienConquerorBattleship', 'AlienMothership', 'FSC_GDIArcus', 'FSC_NODMontauk'}
DIFFS = ['EASY', 'MEDIUM', 'HARD', 'BRUTAL']


def states_dir(sid):
    p = B / 'recovered-native/AIStrategicStateDefinition' / (sid + '.xml')
    return next(e for e in E.parse(p).getroot()) if p.exists() else None


def gen_assets():
    out = {}
    for e in E.parse(B / 'source/kw-generated/SubfactionAI.xml').getroot(): out[(e.tag.replace(N, ''), e.get('id'))] = e
    return out


GEN = gen_assets()
MOVES = A.opening_moves()
for (k, i), e in GEN.items():
    if k == 'SkirmishOpeningMove': MOVES[i] = e


def state(sid):
    return GEN.get(('AIStrategicStateDefinition', sid)) or states_dir(sid)


def epic_states(p):
    rows = []
    for s in p.findall(N + 'States'):
        st = state(s.get('State'))
        if st is None: continue
        units = {c.get('UnitName') for c in st.iter(N + 'CreateUnits')} & EPIC_UNITS
        if not units: continue
        h = st.find(N + 'Heuristic'); hs = [c.tag.replace(N, '') for c in h] if h is not None else []
        timer = [c.get('StartTime') for c in h.findall(N + 'TimerHeuristic')] if h is not None else []
        rows.append({'state': s.get('State'), 'units': sorted(units), 'difficulty': s.get('Difficulty'),
                     'gate': ('LateGame and from ' + timer[0]) if timer else ('LateGame' if 'LateGameHeuristic' in hs else 'none')})
    return rows


def strategy(p, d):
    for s in p.findall(N + 'UnitBuilderUnitChoiceStrategy'):
        if d in s.get('Difficulty', '').split():
            shape = s.get('Shape')
            what = {'BEST': 'anchors on the first candidate of the KindOf-sorted list (KW 1.2), not on the best score',
                    'WORST': 'anchors on the last candidate of the KindOf-sorted list (KW 1.2)',
                    'MIDDLE': 'every candidate weighted by its own score (|z| < StandardDeviation), no anchor',
                    'FLAT': 'uniform'}.get(shape, '?')
            return {'kind': 'UnitBuilderUnitChoiceStrategy', 'shape': shape, 'standard_deviation': s.get('StandardDeviation'), 'means': what}
    for s in p.findall(N + 'UnitBuilderUnitChoiceStrategyAdaptive'):
        if d in s.get('Difficulty', '').split():
            return {'kind': 'Adaptive', 'means': 'window between the first and last candidate of the KindOf-sorted list (KW 1.2)',
                    **{k: s.get(k) for k in ('MinStandardDeviation', 'MaxStandardDeviation')}}
    return None


def overrides(p, d, late, family):
    o = {}
    for u in p.findall(N + 'UnitOverride'):
        if d in u.get('Difficulty', '').split(): o[u.get('UnitName')] = float(u.get('Percentage').rstrip('%'))
    if late:  # a state's override is read before the personality's
        for s in p.findall(N + 'States'):
            st = state(s.get('State'))
            if st is None or d not in s.get('Difficulty', '').split(): continue
            h = st.find(N + 'Heuristic')
            if h is not None and h.find(N + 'TimerHeuristic') is not None:
                for u in st.findall(N + 'UnitOverride'):
                    if d in u.get('Difficulty', '').split(): o[u.get('UnitName')] = float(u.get('Percentage').rstrip('%'))
    return o


def opening(p, d):
    rows = []
    for om in p.findall(N + 'OpeningMove'):
        if d not in om.get('Difficulty', '').split(): continue
        m = MOVES.get(om.get('Name'))
        orders = [o.get('Build') for o in m.findall(N + 'Order') if o.get('Build')] if m is not None else ['<missing>']
        rows.append({'move': om.get('Name'), 'weight': om.get('Weight'), 'epic_orders': [x for x in orders if x in EPIC_UNITS],
                     'crawler': any('OpeningCrawlerDispatch' in x for x in orders), 'orders': len(orders)})
    return rows


def describe(p, family):
    out = {}
    builder_epic = A.BUILDER_EPIC.get(family)
    for d in DIFFS:
        row = {'strategy': strategy(p, d), 'opening': opening(p, d)}
        for phase, late in (('early_mid', False), ('late', True)):
            o = overrides(p, d, late, family)
            ep = epic_states(p)
            ep_live = [e for e in ep if d in (e['difficulty'] or '').split() and (late or 'from' not in e['gate'])]
            mix = {u: v for u, v in o.items() if v > 0}
            row[phase] = {
                'override_mix_percent': mix, 'override_mix_total': round(sum(mix.values()), 1),
                'roster_in_mix': {u: {'uplink': UPLINK[u], 'percent': v} for u, v in mix.items() if u in UPLINK},
                'builder_epic': {'unit': builder_epic, 'override': o.get(builder_epic),
                                 'buildable_by_builder': o.get(builder_epic, 0) >= 0} if builder_epic else None,
                'epic_team_states': [{'state': e['state'], 'units': e['units'], 'gate': e['gate']} for e in ep_live]}
        out[d] = row
    return out


def main():
    rep = {'purpose': __doc__.strip().splitlines()[0], 'personalities': []}
    after = {e.get('id'): e for (k, _), e in GEN.items() if k == 'AIPersonalityDefinition'}
    before = {}
    for fam, p, n, arch in A.personalities():
        before['%d%s%s' % (n, fam, arch)] = (fam, p)
        for m in A.FAMILIES.get(fam, []):
            c = copy.deepcopy(p)
            for om in c.findall(N + 'OpeningMove'): om.set('Name', om.get('Name'))  # subfaction clones = same orders
            before['%d%s%s' % (n, m, arch)] = (fam, c)
    for pid in sorted(after):
        fam, b = before[pid]
        if fam == 'Random':
            rep['personalities'].append({'id': pid, 'family': 'Random', 'note': 'picks a per-faction personality; unchanged'}); continue
        rep['personalities'].append({'id': pid, 'family': fam, 'before': describe(b, fam), 'after': describe(after[pid], fam)})
    (F / 'reports/ai-build-c40.json').write_text(json.dumps(rep, indent=1))
    # summary
    for pid in ('1GDIOptimal', '2NODOffensive', '3AlienDefensive', '5BlackHandOverlord'):
        r = next(x for x in rep['personalities'] if x['id'] == pid)
        for when in ('before', 'after'):
            h = r[when]['HARD']
            print(f"{pid:20s} {when:6s} Hard: {h['strategy']['shape']} {h['strategy']['standard_deviation']}; "
                  f"mix {h['early_mid']['override_mix_total']}% ({len(h['early_mid']['roster_in_mix'])} roster); "
                  f"builder epic {h['early_mid']['builder_epic']['override'] if h['early_mid']['builder_epic'] else '-'} -> late {h['late']['builder_epic']['override'] if h['late']['builder_epic'] else '-'}; "
                  f"epic states before 15:00 {len(h['early_mid']['epic_team_states'])}, after {len(h['late']['epic_team_states'])}")
    print('wrote reports/ai-build-c40.json:', len(rep['personalities']), 'personalities')


if __name__ == '__main__':
    main()
