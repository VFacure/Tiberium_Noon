"""B-12 authoring, part 3: removals, the AI, the Scrin funds, the strings (see author_b12_072.py)."""
import json, re
from author_b12_072 import *
from author_b12_queues import *
from inventory import B

PREV_STR = B / 'compile-112-071/release-root/data/mod.str'
NBSP = '\xa0' * 5 + '\xbb'
TEXT_EDITS = {}   # key -> [old body, new body]
TEXT_DELETE = []
_STR = None


def strs():
    global _STR
    if _STR is None:
        s = PREV_STR.read_bytes().decode('latin1')
        _STR = {}
        for m in re.finditer(r'(?m)^(\S+)\r?\n"((?:[^"]|"")*)"', s):
            _STR.setdefault(m.group(1), []).append(m.group(2))
    return _STR


def set_text(key, new):
    s = strs()
    assert key in s and len(set(s[key])) == 1, (key, key in s and len(set(s[key])))
    TEXT_EDITS[key] = [s[key][0], new, len(s[key])]


def display_name(unit):
    k = GO[unit]['dn']
    return strs()[k][0] if k in strs() else None


# --------------------------------------------------------------------------------------------------------------- removals
def aerial_mantis():
    """B: the aerial Mantis (a duplicate of the Harpy) is deleted: object, command, experience levels, strings, the AI state that named it."""
    for typ, oid in (('GameObject', 'NODMantis'), ('LogicCommand', 'Command_ConstructNODMantis'),
                     *[('ExperienceLevelTemplate', 'NODMantisExperienceLevel_%d' % i) for i in (1, 2, 3, 4)]):
        REMOVED.append((typ, oid))
        remove(typ, oid)
    TEXT_DELETE.extend(['Name:NODMantis', 'Desc:NODMantis', 'Type:NODMantis'])

    def iso(t):
        return subre(t, r'[ \t]*<UnitModifierByName\b(?:(?!</UnitModifierByName>|/>).)*?UnitName="NODMantis"\s*/>[ \t]*\r?\n?', '', what='isolation mantis')
    edit('AIStrategicStateDefinition', 'NODIsolation_FS', iso)
    doc('BB', 'Aerial `NODMantis` deleted: GameObject, `Command_ConstructNODMantis`, the four `NODMantisExperienceLevel_*`, the strings `Name/Desc/Type:NODMantis`; '
              'the `UnitModifierByName` for it was removed from the AI state `NODIsolation_FS` (an aircraft-preference list). No prerequisite or other asset referenced it.')


# --------------------------------------------------------------------------------------------------------------- Scrin funds
def scrin_funds():
    t = merged_text('GameObject', 'FSC_SupplyClickMoney')
    t2 = sub1(t, 'id="FSC_SupplyClickMoney"', 'id="FSC_SupplyClickMoneyAlien"', what='id')
    t2 = sub1(t2, 'DepositAmount="5000"', 'DepositAmount="10000"', what='deposit')
    t2 = t2.replace('EditorName="FSC_SupplyClickMoney"', 'EditorName="FSC_SupplyClickMoneyAlien"')
    put('GameObject', 'FSC_SupplyClickMoneyAlien', t2, '(copy of FSC_SupplyClickMoney, deposit 10000)')
    edit('ObjectCreationList', 'OCL_FSC_EmergencyRequisitionsAlien',
         lambda t: sub1(t, '<CreateObject>FSC_SupplyClickMoney</CreateObject>', '<CreateObject>FSC_SupplyClickMoneyAlien</CreateObject>', what='ocl'))
    set_text('Desc:FSC_EmergencyRequisitionsAlien', 'Provides $10,000 in starting funds.')
    doc('BD', 'Scrin starting-money power (`FSC_EmergencyRequisitionsProviderAlien` -> `OCL_FSC_EmergencyRequisitionsAlien`, text "Ichor Allocation"): the OCL now creates '
              'the new `FSC_SupplyClickMoneyAlien` (a copy of `FSC_SupplyClickMoney` with `AutoDepositUpdate DepositAmount` 10000, the GDI and Nod power keep the 5000 one); '
              '`Desc:FSC_EmergencyRequisitionsAlien` now reads "Provides $10,000 in starting funds."')


# ---------------------------------------------------------------------------------------------------------------- strings
def mission_names():
    """10: the campaign mission names back to the stock names (MissionName:* and the MAP:* labels the mod changed)."""
    import sys
    sys.path.insert(0, str(B.parent / 'tools/tech_audit'))
    import stock_strings
    st = stock_strings.load()
    s = strs()
    rows = []
    for k, bodies in sorted(s.items()):
        if not re.match(r'(MissionName|MAP):', k):
            continue
        low = k.lower()
        if low in st:
            if st[low] != bodies[0]:
                set_text(k, st[low]); rows.append((k, bodies[0], st[low]))
        elif k.startswith('MAP:MAP_SP_Alien_'):
            # the mod-only Scrin map labels: "Scrin - <stock mission name>"
            n = {'1_1_London': 'ALIEN_1_1', '1_2_Munich': 'ALIEN_1_2', '1_3_Croatia': 'ALIEN_1_3', '1_5_Italy': 'ALIEN_1_4'}[k.split('MAP_SP_Alien_')[1]]
            new = 'Scrin - ' + st[('MissionName:' + n).lower()]
            set_text(k, new); rows.append((k, bodies[0], new))
    assert len(rows) >= 70, len(rows)
    for k, a, b in rows:
        doc('B10', f'`{k}`: "{a}" -> "{b}"')
    return rows


def produces_text(cs, old):
    names = sorted({display_name(unit_of(c)) for c in Q[cs] if is_unit_cmd(c) and display_name(unit_of(c))}, key=str.lower)
    head, rest = old.split('Produces:\\n', 1)
    tail = rest[rest.index('\\nResearches:'):]
    if len(names) > 9:
        body = ''.join(f'{NBSP} {n}\\n' for n in names[:8]) + f'{NBSP} and {len(names) - 8} more'
    else:
        body = '\\n'.join(f'{NBSP} {n}' for n in names)
    return head + 'Produces:\\n' + body + tail


def produces_texts():
    obj_of = {}
    for o, g in GO.items():
        if g['cs'] in Q and g['cs'] != 'AllUnitsConstruct_CommandSet':
            obj_of.setdefault(g['cs'], o)
    todo = ['GDIReclamatorHubCommandSet', 'NODWarmechFacilityCommandSet', 'NODDropZoneCommandSet'] + [c for g in (DEF, OFF, SUP) for s in g for c in g[s] if not c.startswith('FR_AI')]
    for cs in todo:
        if Q[cs] == BEFORE[cs]:
            continue
        o = obj_of[cs]
        desc = re.search(r'\bDescription="([^"]+)"', merged_text('GameObject', o)).group(1)
        if desc not in strs() or 'Produces:' not in strs()[desc][0]:
            continue
        old = strs()[desc][0]
        set_text(desc, produces_text(cs, old))
        doc('BT', f'`{desc}` (Produces list of `{cs}`): regenerated from the new queue.')
    # the Advanced Battle Lab unlocks Rhino and Thunderhead now
    old = strs()['Desc:GDIAdvancedLab'][0]
    assert 'Unlocks:\\n' + NBSP + ' Mammoth Walker MK.II' in old
    set_text('Desc:GDIAdvancedLab', old.replace('Unlocks:\\n' + NBSP + ' Mammoth Walker MK.II', 'Unlocks:\\n' + NBSP + ' Mammoth Walker MK.II\\n' + NBSP + ' Rhino\\n' + NBSP + ' Thunderhead'))
    doc('BT', '`Desc:GDIAdvancedLab`: Unlocks now also lists Rhino and Thunderhead (their requirement is the Advanced Battle Lab).')
