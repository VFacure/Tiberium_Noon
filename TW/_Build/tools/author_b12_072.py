"""B-12 (TW 0.1.9, data build compile-112-072): the owner's tweak lists of 2026-11-21, authored into _Build/source.

One-time authoring tool. Run from a clean source tree (`git checkout -- TW/_Build/source` and delete the untracked files in it first):

    python author_b12_072.py

Every asset it edits is based on the decompile of the shipped 0.1.8 stream (b12_lib: the 'merged' work folder, written by
b12_prepare.py), so only the edit travels. The log of every touched asset is written to reports/author-b12-072.txt; the
before/after tables are written to docs/BALANCE_0.1.10.md and docs/QUEUE_ORDER.md by the same run (the `DOC` dict).
"""
import json, re, sys
from b12_lib import *
import b12_lib as L
import queue_master as QM

DOC = {}          # name -> list of lines (written into the docs at the end)
REMOVED = []      # (type, id) dropped from the stream
TEXT = []         # string edits for the build (key, kind, payload)


def doc(section, line=''):
    DOC.setdefault(section, []).append(line)


# ------------------------------------------------------------------------------------------------------------ the data model
IDX = json.loads((WORK / 'index.json').read_text())
GO, LC, LCS = IDX['GO'], IDX['LC'], IDX['LCS']
UNIT_TYPES = ('UNIT_BUILD',)


def unit_of(cmd):
    l = LC.get(cmd)
    return l['obj'] if l and l['type'] in UNIT_TYPES else None


def is_unit_cmd(cmd):
    return unit_of(cmd) is not None


def side_of(unit):
    return (GO.get(unit) or {}).get('side')


Q = {}   # command set id -> list of <Cmd> ids (the working copy; written back where it differs from the shipped text)
ORIG = {}


def load_queues():
    for p in sorted((MERGED / 'LogicCommandSet').glob('*.xml')):
        t = p.read_text(encoding='utf-8')
        ORIG[p.stem] = cs_cmds(t)
        Q[p.stem] = list(ORIG[p.stem])
    assert set(Q) == set(LCS), set(Q) ^ set(LCS)


def units_of(cs):
    return [unit_of(c) for c in Q[cs] if is_unit_cmd(c)]


def drop_unit(cs, unit):
    n = len(Q[cs])
    Q[cs] = [c for c in Q[cs] if unit_of(c) != unit]
    return n - len(Q[cs])


def drop_unit_everywhere(unit):
    return {cs: drop_unit(cs, unit) for cs in Q if any(unit_of(c) == unit for c in Q[cs])}


def put_cmd(cs, cmd, after_unit_or_cmd=None):
    """Insert `cmd` at the end of the set, or after the given command/unit (the final sort places units, this only has to add them)."""
    assert cmd in LC or cmd in NEWCMDS, cmd
    assert cmd not in Q[cs], (cs, cmd)
    Q[cs].append(cmd)


NEWCMDS = {}


# ------------------------------------------------------------------------------------------------------------------- 1 and 3
def zone_weapons():
    """1: Zone Defender BLAST, Zone Lancer LASER. 3: Lancer x0.8; Defender damage equalised on effective DPS per armour class."""
    d = json.loads((WORK / 'dmg2.json').read_text())
    base, si, ss = d['base_damage'], d['si'], d['ss']
    lanc_old, lanc_new = 825, 660
    assert lanc_new == round(lanc_old * 0.8)

    def lancer(t):
        t = sub1(t, 'Damage="825"', 'Damage="%d"' % lanc_new, what='lancer damage')
        t = sub1(t, 'DamageType="CANNON"', 'DamageType="LASER"', what='lancer type')
        return t
    edit('WeaponTemplate', 'FSC_GDIZoneLancerLaserRefractor', lancer)

    def defender(t):
        t = sub1(t, 'Damage="135"', 'Damage="%d"' % base, what='defender damage')
        t = sub1(t, 'DamageType="CANNON"', 'DamageType="BLAST"', what='defender type')
        # the shipped scalars: STRUCTURE (not TIBERIUM_BASED) 35%, STRUCTURE TIBERIUM_BASED 50%, INFANTRY TIBERIUM_BASED 150%,
        # VEHICLE TIBERIUM_BASED 150%, TIBERIUM 1200%. New: structure 57% / 81% (same 35:50 ratio), a new infantry scalar of 18% for
        # infantry that is not Tiberium based, and the Tiberium based infantry 27% (same 1.5x ratio). Vehicles keep 100% / 150%.
        t = sub1(t, 'Scalar="35%"', 'Scalar="%d%%"' % ss, what='structure scalar')
        t = sub1(t, 'Scalar="50%"', 'Scalar="%d%%"' % round(ss * 50 / 35), what='structure tib scalar')
        a = t.index('Scalar="150%"')
        inf = re.compile(r'(\t+)<DamageScalarDetails\s+Scalar="150%">\s*<Filter\s+Rule="NONE"\s+Relationship=""\s+Alignment="NONE"\s+Include="INFANTRY TIBERIUM_BASED"')
        m = inf.search(t)
        assert m, 'infantry tib scalar'
        ind = m.group(1)
        new_inf = (f'{ind}<DamageScalarDetails\n{ind}\tScalar="{si}%">\n{ind}\t<Filter\n{ind}\t\tRule="NONE"\n{ind}\t\tRelationship=""\n'
                   f'{ind}\t\tAlignment="NONE"\n{ind}\t\tInclude="INFANTRY"\n{ind}\t\tExclude="TIBERIUM_BASED" />\n{ind}</DamageScalarDetails>\n')
        t = t[:m.start()] + new_inf + t[m.start():]
        t = subre(t, r'Scalar="150%">(\s*<Filter\s+Rule="NONE"\s+Relationship=""\s+Alignment="NONE"\s+Include="INFANTRY TIBERIUM_BASED")',
                  r'Scalar="%d%%">\1' % round(si * 1.5), what='infantry tib scalar')
        return t
    edit('WeaponTemplate', 'GDIZoneDefenderSonicCannonWarhead', defender)
    doc('B3', f'Zone Lancer shot damage {lanc_old} -> {lanc_new} (x0.8), DamageType CANNON -> LASER (`FSC_GDIZoneLancerLaserRefractor`).')
    doc('B3', f'Zone Defender shot damage 135 -> {base}, DamageType CANNON -> BLAST (`GDIZoneDefenderSonicCannonWarhead`); '
              f'scalars: STRUCTURE 35% -> {ss}%, STRUCTURE+TIBERIUM_BASED 50% -> {round(ss*50/35)}%, INFANTRY (not TIBERIUM_BASED) new {si}%, '
              f'INFANTRY+TIBERIUM_BASED 150% -> {round(si*1.5)}%, VEHICLE+TIBERIUM_BASED 150% and TIBERIUM 1200% unchanged.')
    return d


# ------------------------------------------------------------------------------------------------------------------------ 5
def numbers():
    # Falcon: delay between shots / reload divided by 1.5 (both weapons)
    for w in ('GDIFalconRocketWeapon', 'GDIFalconThermobaricRocketWeapon'):
        def f(t):
            t = sub1(t, 'MinSeconds="3s"', 'MinSeconds="2s"', what='falcon min')
            t = sub1(t, 'MaxSeconds="3.2s"', 'MaxSeconds="2.1333s"', what='falcon max')
            return t
        edit('WeaponTemplate', w, f)
    doc('B5', 'GDI Falcon (`GDIFalcon`, weapons `GDIFalconRocketWeapon` and `GDIFalconThermobaricRocketWeapon`): `ClipReloadTime` 3 s / 3.2 s -> 2 s / 2.1333 s (rate of fire x1.5; clip size 1, no other delay).')

    # GDI "Resonator": the Thunderhead's laser resonator weapon (both modes); the only GDI weapon the game itself calls a resonator.
    for w in ('FSC_GDIThunderhead_LaserResonatorWeapon', 'FSC_GDIThunderhead_LaserResonatorWeapon_Deployed'):
        t = merged_text('WeaponTemplate', w)
        dm = re.findall(r'\bDamage="([\d.]+)"', t)
        assert dm, w
        DOC.setdefault('_resonator', []).append((w, dm))

        def f(t, dm=dm):
            return re.sub(r'(<DamageNugget\b[^>]*?\bDamage=")([\d.]+)(")', lambda m: m.group(1) + _fmt(float(m.group(2)) * 1.2) + m.group(3), t, flags=re.S)
        edit('WeaponTemplate', w, f)
    doc('B5', 'GDI Resonator = the Thunderhead\'s laser resonator weapon (`FSC_GDIThunderhead_LaserResonatorWeapon`, `..._Deployed`): '
              'every DamageNugget `Damage` x1.2 (' + '; '.join(f'{w}: {", ".join(d)} -> {", ".join(_fmt(float(x) * 1.2) for x in d)}' for w, d in DOC['_resonator']) + ').')

    # silos: storage x2, health x4 (the Scrin Growth Accelerator is the Scrin silo equivalent: B-05)
    for o, cap, hp in (('GDITiberiumSilo', 6000, 6000), ('NODTiberiumSilo', 6000, 6000)):
        def f(t, cap=cap, hp=hp):
            t = sub1(t, 'Capacity="%d"' % cap, 'Capacity="%d"' % (cap * 2), what='silo capacity')
            return sub1(t, 'MaxHealth="%d"' % hp, 'MaxHealth="%d"' % (hp * 4), what='silo health')
        edit('GameObject', o, f)
        doc('B5', f'`{o}`: `DistributedMoney Capacity` (stored Tiberium) {cap} -> {cap*2}; `ActiveBody MaxHealth` {hp} -> {hp*4}.')
    t = merged_text('GameObject', 'AlienSporePod')
    cap = re.search(r'<DistributedMoney\b[^>]*\bCapacity="(\d+)"', t, re.S)
    hp = re.search(r'MaxHealth="(\d+)"', t)
    if cap and int(cap.group(1)) >= 1000000:
        cap = None   # 99999999 means "no limit", not a storage size: left alone

    def f(t):
        if cap:
            t = sub1(t, 'Capacity="%s"' % cap.group(1), 'Capacity="%d"' % (int(cap.group(1)) * 2), what='sporepod cap')
        return sub1(t, 'MaxHealth="%s"' % hp.group(1), 'MaxHealth="%d"' % (int(hp.group(1)) * 4), what='sporepod hp')
    edit('GameObject', 'AlienSporePod', f)
    doc('B5', f'`AlienSporePod` (Scrin Growth Accelerator, the Scrin silo equivalent of B-05): `MaxHealth` {hp.group(1)} -> {int(hp.group(1))*4}'
              + (f'; `DistributedMoney Capacity` {cap.group(1)} -> {int(cap.group(1))*2}' if cap else '; it has no stored-Tiberium capacity') + '.')
    doc('B5', 'Silos: no other object is a faction silo (no crawler-deployed or AI copy exists in TW; the opening dispatch spawns the same `GDITiberiumSilo` / `NODTiberiumSilo`). The neutral capturable `TiberiumSilo` is a tech building and is untouched.')

    # Armadillo x1.5 (moving and deployed), Widow x2
    for o, hp, k in (('GDIArmadillo', 3400, 1.5), ('GDIArmadilloDeployed', 3400, 1.5), ('FSC_NODWidow', 8000, 2)):
        edit('GameObject', o, lambda t, hp=hp, k=k: sub1(t, 'MaxHealth="%d"' % hp, 'MaxHealth="%d"' % round(hp * k), what='health'))
        doc('B5', f'`{o}`: `ActiveBody MaxHealth` {hp} -> {round(hp*k)} (x{k}).')
    doc('B5', 'Armadillo: the two GameObjects are the moving and the deployed form; `GDIArmadilloDeployedHusk*` are dead hulks (2000) and untouched. TW has no subfaction aliases.')


def _fmt(x):
    s = ('%.4f' % x).rstrip('0').rstrip('.')
    return s


def crawler_ranges():
    rows = []
    for o in sorted(GO):
        if 'Crawler' in o and not o.startswith('FR_Opening') and (MERGED / 'GameObject' / (o + '.xml')).exists():
            t = merged_text('GameObject', o)
            m = re.search(r'<ProjectedBuildabilityInfo\s+Radius="([\d.]+)"', t)
            if m and float(m.group(1)) > 0:
                rows.append((o, m.group(1)))
    assert len(rows) == 12, rows
    for o, r in rows:
        edit('GameObject', o, lambda t, r=r: subre(t, r'(<ProjectedBuildabilityInfo\s+Radius=")%s(")' % re.escape(r), r'\g<1>%s\g<2>' % _fmt(float(r) / 2), what='radius'))
        doc('B9', f'`{o}`: `ProjectedBuildabilityInfo Radius` {r} -> {_fmt(float(r)/2)}.')
    return rows
