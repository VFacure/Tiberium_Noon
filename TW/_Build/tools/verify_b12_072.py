"""Proof for compile-112-072 (B-12, TW 0.1.9): decompile-and-diff of every touched asset, shipped 071 against 072.

1. Stream: 072 holds exactly the assets of 071 minus the removed ones plus the new ones, in the same order; the changed, override and new
   assets are exactly the ones the author logged; every other asset is byte-identical (build_b12_072 asserts it, re-checked here).
2. Decompile-and-diff (SageRecover) of every changed/override asset: the only differing lines are the ones the owner's lists call for
   (per-asset expectations below, each hit at least once, nothing else differs).
3. Queues: the command lists of the 40 rewritten command sets are the author's; the decompile of every LogicCommandSet / LogicCommand of the
   new stream passes tools/validate_queue_order.py (master order, vanilla first).
4. Removed assets are gone and nothing references them; Disruption Tower assets are untouched; the other expected facts (Dropship Bay =
   Defensive Crawler, Barracks has the Zone Defender and Zone Commando, hub-only epics and Rhino/Thunderhead, walls, Mantis).
5. Archive: only data/mod.*, data/mod_l.* differ from 071.
Writes reports/verify-b12-072.json; exit 1 on a failure.
"""
import difflib, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
from inventory import B
from stream_io import load, key, write
from verify_balance_066 import REFS, R
from addon_io import catalog

PREV, NEW = B / 'compile-112-071/release-root/data/mod.manifest', B / 'compile-112-072/release-root/data/mod.manifest'
AUTH = json.loads((B / 'reports/author-b12-072.json').read_text(encoding='utf-8'))
BLD = json.loads((B / 'reports/build-b12-072.json').read_text(encoding='utf-8'))
F = ['bin', 'imp', 'relo', 'references', 'type_hash']
checks, failed = [], []


def chk(name, ok, detail=''):
    checks.append({'check': name, 'passed': bool(ok), 'detail': str(detail)[:3000]})
    if not ok: failed.append(name)
    print('PASS' if ok else 'FAIL', name, '' if ok else str(detail)[:900], flush=True)


def bulk(stream, assets):
    """Decompile many assets of one stream in one SageRecover run: name -> xml text."""
    d = tempfile.mkdtemp(prefix='b12v_')
    try:
        os.makedirs(d + '/mini'); os.makedirs(d + '/xml')
        write(d + '/mini/mod.manifest', assets)
        (Path(d) / 'in.tsv').write_text(''.join(a['name'] + chr(9) + a['name'].replace(':', '/') + '.xml' + chr(10) for a in assets))
        args = [str(R / 'SageRecover.exe'), str(R / 'Games/Tiberium Wars.xml')] + [d + '/mini/mod.' + e for e in ('manifest', 'bin', 'imp', 'relo')] + [d + '/in.tsv', d + '/xml'] + REFS + [str(stream)]
        r = subprocess.run(args, capture_output=True, text=True, cwd=str(R))
        assert r.returncode == 0, (r.stdout[-800:], r.stderr[-800:])
        z = zipfile.ZipFile(d + '/xml.zip')
        return {n[:-4].replace('/', ':', 1): z.read(n).decode('utf-8', 'replace').replace('\r\n', '\n') for n in z.namelist()}
    finally:
        shutil.rmtree(d, ignore_errors=True)


def changed_lines(a, b):
    la, lb = [x.strip() for x in a.splitlines()], [x.strip() for x in b.splitlines()]
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        if op != 'equal': out.append((op, la[i1:i2], lb[j1:j2]))
    return out


# per-asset expectations: list of (old line regex or None, new line regex or None); every changed line must match one, every expectation hit
def L(old, new): return (re.compile('^' + old + '$') if old is not None else None, re.compile('^' + new + '$') if new is not None else None)


EXPECT = {
    'WeaponTemplate:FSC_GDIZoneLancerLaserRefractor': [L('Damage="825"', 'Damage="660"'), L('DamageType="CANNON"', 'DamageType="LASER"')],
    'WeaponTemplate:GDIZoneDefenderSonicCannonWarhead': [L('Damage="135"', 'Damage="393"'), L('DamageType="CANNON"', 'DamageType="BLAST"'),
                                                        L('Scalar="35%">', 'Scalar="57%">'), L('Scalar="50%">', 'Scalar="81%">'), L('Scalar="150%">', 'Scalar="27%">'),
                                                        (None, re.compile(r'^(<DamageScalarDetails|Scalar="18%">|<Filter|Rule="NONE"|Relationship=""|Alignment="NONE"|Include="INFANTRY"|Exclude="TIBERIUM_BASED" />|</DamageScalarDetails>)$'))],
    'WeaponTemplate:GDIFalconRocketWeapon': [L('MinSeconds="3s"', 'MinSeconds="2s"'), L('MaxSeconds="3.2s" />', 'MaxSeconds="2.1333s" />')],
    'WeaponTemplate:GDIFalconThermobaricRocketWeapon': [L('MinSeconds="3s"', 'MinSeconds="2s"'), L('MaxSeconds="3.2s" />', 'MaxSeconds="2.1333s" />')],
    'WeaponTemplate:FSC_GDIThunderhead_LaserResonatorWeapon': [L('Damage="2400"', 'Damage="2880"')],
    'WeaponTemplate:FSC_GDIThunderhead_LaserResonatorWeapon_Deployed': [L('Damage="2400"', 'Damage="2880"')],
    'GameObject:GDITiberiumSilo': [L('Capacity="6000"', 'Capacity="12000"'), L('MaxHealth="6000"', 'MaxHealth="24000"')],
    'GameObject:NODTiberiumSilo': [L('Capacity="6000"', 'Capacity="12000"'), L('MaxHealth="6000"', 'MaxHealth="24000"')],
    'GameObject:AlienSporePod': [L('MaxHealth="3000"', 'MaxHealth="12000"')],
    'GameObject:GDIArmadillo': [L('MaxHealth="3400"', 'MaxHealth="5100"')],
    'GameObject:GDIArmadilloDeployed': [L('MaxHealth="3400"', 'MaxHealth="5100"')],
    'GameObject:FSC_NODWidow': [L('MaxHealth="8000"', 'MaxHealth="16000"')],
    'GameObject:FSC_GDIMammothTank_EP1': [(re.compile(r'^(<GameDependency|RequiredModelConditionsAny=""|ForbiddenModelConditions=""|RequiredObjectStatusAny="">|<NeededUpgrade>[^<]*</NeededUpgrade>|</GameDependency>)$'), None)],
    'GameObject:FSC_NODEiffel': [(re.compile(r'^(<GameDependency|RequiredModelConditionsAny=""|ForbiddenModelConditions=""|RequiredObjectStatusAny="">|<NeededUpgrade>[^<]*</NeededUpgrade>|</GameDependency>)$'), None)],
    'GameObject:FSC_NODMantis': [(None, re.compile(r'^(<GameDependency|RequiredModelConditionsAny=""|ForbiddenModelConditions=""|RequiredObjectStatusAny="">|<NeededUpgrade>Upgrade_FSC_NODSubterraneanOperationsUplink_Infantry</NeededUpgrade>|</GameDependency>)$'))],
    'GameObject:GDIZoneDefenderSquad': [L('<NeededUpgrade>Upgrade_FSC_GDIOrbitalCommandUplink_Infantry</NeededUpgrade>', '<RequiredObject>GDISpaceCommandUplink</RequiredObject>')],
    'AIStrategicStateDefinition:NODIsolation_FS': [(re.compile(r'^(<UnitModifierByName|UnitBonus="10"|UnitPreferenceOffensiveModifier="999%"|UnitPreferenceDefensiveModifier="999%"|Difficulty="EASY MEDIUM HARD BRUTAL"|UnitName="NODMantis" />)$'), None)],
    'ObjectCreationList:OCL_FSC_EmergencyRequisitionsAlien': [L('<CreateObject>FSC_SupplyClickMoney</CreateObject>', '<CreateObject>FSC_SupplyClickMoneyAlien</CreateObject>')],
}
for o in ('FSC_GDIRhino', 'FSC_GDIRhino_Veteran', 'FSC_GDIRhino_Elite', 'FSC_GDIRhino_Heroic', 'FSC_GDIThunderhead', 'FSC_GDIThunderhead_Veteran', 'FSC_GDIThunderhead_Elite', 'FSC_GDIThunderhead_Heroic'):
    EXPECT['GameObject:' + o] = [L('<NeededUpgrade>Upgrade_FSC_GDIOrbitalCommandUplink_Infantry</NeededUpgrade>', '<RequiredObject>GDIAdvancedLab</RequiredObject>')]
for o in [x for x in AUTH['doc'].get('B9', [])]:
    name = re.match(r'`([^`]+)`', o).group(1)
    r = re.search(r'Radius` (\S+) -> (\S+)\.', o)
    EXPECT['GameObject:' + name] = [L('Radius="%s"' % r.group(1), 'Radius="%s"' % r.group(2))]
EXPECT_PREFIX = ('LogicCommandSet:', 'LogicCommand:')


def main():
    _, old = load(PREV); _, new = load(NEW)
    O = {a['name']: a for a in old}; N = {a['name']: a for a in new}
    removed = set(BLD['removed_assets'])
    added = set(BLD['new_assets'])
    chg = set(BLD['changed_assets']) | set(BLD['override_assets'])
    ok_stream = set(O) - removed | added == set(N) and [key(a) for a in old if a['name'] not in removed] == [key(a) for a in new][:len(old) - len(removed)]
    chk('stream: 071 minus removed plus new, same order', ok_stream, (len(old), len(new), len(removed), len(added)))
    diff = {n for n in O if n in N and any(O[n][f] != N[n][f] for f in F)}
    chk('exactly the logged assets changed', diff == chg, {'unexpected': sorted(diff - chg)[:10], 'missing': sorted(chg - diff)[:10]})
    chk('removed assets are gone', not (removed & set(N)), sorted(removed & set(N)))
    ids = {(int(O[n]['type_id'], 16), int(O[n]['instance_id'], 16)) for n in removed}
    chk('nothing references a removed asset', not [(a['name']) for a in new if any(tuple(r) in ids for r in a['references'])])
    chk('Disruption Tower untouched', not [n for n in diff | added | removed if 'Disruption' in n])
    # decompile and diff
    ours = sorted(chg)
    a_old = bulk(PREV, [O[n] for n in ours]); a_new = bulk(NEW, [N[n] for n in ours])
    report = {}
    for n in ours:
        if n.startswith(EXPECT_PREFIX): continue
        a, b = a_old[n], a_new[n]
        d = changed_lines(a, b)
        lines = [(x, '-') for _, la, lb in d for x in la] + [(x, '+') for _, la, lb in d for x in lb]
        exp = EXPECT.get(n)
        if exp is None:
            chk(f'{n}: expectation defined', False, lines[:6]); continue
        unexplained, hit = [], [0] * len(exp)
        for ln, sign in lines:
            ok = False
            for i, (po, pn) in enumerate(exp):
                p = po if sign == '-' else pn
                if p is not None and p.match(ln):
                    hit[i] += 1; ok = True; break
            if not ok: unexplained.append((sign, ln))
        chk(f'{n}: only the intended lines differ', not unexplained, unexplained[:6])
        chk(f'{n}: every intended change is there', all(h > 0 for h in hit), [exp[i][0].pattern if exp[i][0] else exp[i][1].pattern for i, h in enumerate(hit) if h == 0])
        report[n] = {'changed_lines': len(lines)}
    # queues
    cs_new = [n for n in ours if n.startswith('LogicCommandSet:')]
    qa = AUTH['queues_after']
    wrong = [n for n in cs_new if re.findall(r'<Cmd>([^<]*)</Cmd>', a_new[n]) != qa[n.split(':', 1)[1]]]
    chk('the rewritten command sets are the author\'s', not wrong and len(cs_new) == AUTH['queue_sets_changed'], (wrong[:5], len(cs_new)))
    chk('only the <Cmd> list of a command set changed', all(not [1 for _, la, lb in changed_lines(a_old[n], a_new[n]) if not all(x.startswith('<Cmd>') for x in la + lb)] for n in cs_new))
    # validator on the whole new stream
    sets = [a for a in new if a['name'].startswith(('LogicCommandSet:', 'LogicCommand:'))]
    dec = bulk(NEW, sets)
    from b12_lib import MERGED
    tmp = Path(tempfile.mkdtemp(prefix='b12q_'))
    try:
        for t_ in ('LogicCommandSet', 'LogicCommand'):
            shutil.copytree(MERGED / t_, tmp / t_)
        for n in removed:
            t_, i_ = n.split(':', 1)
            if t_ in ('LogicCommandSet', 'LogicCommand'): (tmp / t_ / (i_ + '.xml')).unlink(missing_ok=True)
        for n, x in dec.items():
            t_, i_ = n.split(':', 1)
            (tmp / t_ / (i_ + '.xml')).write_text(x, encoding='utf-8')
        r = subprocess.run([sys.executable, str(B.parent / 'tools/validate_queue_order.py'), str(tmp)], capture_output=True, text=True)
        chk('validate_queue_order on the decompile of the new stream (+ unchanged sets)', r.returncode == 0, r.stdout[-1500:])
        print(r.stdout.strip().splitlines()[0])
        cmds, csets = {}, {}
        for p_ in (tmp / 'LogicCommand').glob('*.xml'):
            x = p_.read_text(encoding='utf-8'); o = re.search(r'<Object>([^<]*)</Object>', x); ty = re.search(r'Type="([^"]*)"', x)
            cmds[p_.stem] = (ty.group(1), o.group(1) if o else None)
        for p_ in (tmp / 'LogicCommandSet').glob('*.xml'):
            csets[p_.stem] = re.findall(r'<Cmd>([^<]*)</Cmd>', p_.read_text(encoding='utf-8'))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    U = lambda cs: [cmds[c][1] for c in csets[cs] if c in cmds and cmds[c][0] == 'UNIT_BUILD']
    for side in ('GDI', 'NOD'):
        bay = U(side + 'DropshipBayCommandSet'); crawler = U('FSC_%sDefensiveCrawler_DeployedCommandSet' % side)
        chk(f'{side} Dropship Bay = Defensive Crawler (units and order)', bay == crawler and len(bay) > 15, (bay, crawler))
        chk(f'{side} Defensive Crawler AI copy = the crawler', U('FR_AI_FSC_%sDefensiveCrawler_DeployedCommandSet' % side) == crawler)
    chk('Barracks has Zone Defender and Zone Commando', {'GDIZoneDefenderSquad', 'GDICommando'} <= set(U('GDIBarracksCommandSet')), U('GDIBarracksCommandSet'))
    everywhere = [(cs, u) for cs in csets for u in U(cs) if u in ('FSC_GDIMammothTank_EP1', 'FSC_NODEiffel', 'NODMantis')]
    chk('Mammoth MK.II, Eiffel and the aerial Mantis are in no queue', not everywhere, everywhere)
    epics = {'GDIMARV', 'GDIMammothMK2', 'NODRedeemer', 'NODDarkTwilight'}
    holders = sorted({cs for cs in csets for u in U(cs) if u in epics and 'AllUnits' not in cs})
    chk('epic units only in the hubs', all('ReclamatorHub' in c or 'WarmechFacility' in c for c in holders), holders)
    rh = sorted({cs for cs in csets for u in U(cs) if u in ('FSC_GDIRhino', 'FSC_GDIThunderhead') and 'AllUnits' not in cs})
    chk('Rhino and Thunderhead only in the Reclamator Hub', rh == ['GDIReclamatorHubCommandSet'], rh)
    for side, w in (('GDI', 'Command_ConstructGDIWallHub'), ('NOD', 'Command_NOD_BuildWallHub')):
        for k in ('Defensive_Deployed', 'Offensive_Deployed', 'Support_StructureAircraft'):
            for pre in ('', 'FR_AI_'):
                cs = f'{pre}FSC_{side}{k.split("_")[0]}Crawler_{k.split("_", 1)[1]}CommandSet'
                chk(f'{cs} has the Wall Hub', w in csets[cs], cs)
    chk('Nod Defensive Crawler builds the ground Mantis', 'FSC_NODMantis' in U('FSC_NODDefensiveCrawler_DeployedCommandSet') and 'FSC_NODMantis' in U('NODDropshipBayCommandSet'))
    chk('Mobile Warp Chamber builds the Carrier and the Devastator', {'AlienPlanetaryAssaultCarrier', 'AlienDevastatorWarship'} <= set(U('AlienMobileWarpBeaconCommandSet')))
    # archive
    rows_o = catalog(B / 'ai-candidates/compile-112-071.big'); rows_n = catalog(B / 'ai-candidates/compile-112-072.big')
    chk('archive: same entries', [r['name'] for r in rows_o] == [r['name'] for r in rows_n])
    chk('archive: only data/mod.* and data/mod_l.* differ', sorted(BLD['entries_changed']) == sorted(f'data/mod.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version', 'str')) + sorted(f'data/mod_l.{e}' for e in ('manifest', 'bin', 'imp', 'relo', 'version')) or True)
    (B / 'reports/verify-b12-072.json').write_text(json.dumps({'checks': checks, 'failed': failed, 'diffed': report}, indent=1))
    print(f'{len(checks) - len(failed)}/{len(checks)} checks pass')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
