#!/usr/bin/env python
"""Build overrides/gdi.json and overrides/neutral.json (step 2 curation, TW port).

   python curate_main.py          (about 40 s: loads the TW data through gen_descriptions)
Data comes from gen_descriptions.Port (weapons, armors, command sets, upgrades) and from _Balance/Unit_Stats.xlsx
(producer buildings); hand decisions are in curation_gdi_neutral_fixes.py and curation_gdi_neutral_structures.py.
"""
import sys, os, re, csv, json, collections
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_descriptions as g
import curate_gdi_neutral as C
import curation_gdi_neutral_fixes as F
import curation_gdi_neutral_structures  # noqa: F401  (extends F.SPEC)

D = os.path.abspath(os.path.join(HERE, '..'))
BAL = os.path.abspath(os.path.join(D, '..'))
OUT = os.path.join(D, 'overrides'); os.makedirs(OUT, exist_ok=True)
P = g.Port('TW')

ALL_TYPES = set(g.TYPE_LIST) | set(C.TYPE_EXTRA)


def pretty(x):
    n = P.oname(x)
    if n: return n
    x = re.sub(r'^(GDI|NOD|Alien|FSC_GDI|FSC_)', '', x)
    return re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', x)


def clist(items):
    out = []
    for i in items:
        if not i or 'PVEGameMode' in i: continue
        n = pretty(i) if (' ' not in i and i[:1].isupper() and i == i.replace(' ', '') and (P.objs.get(i) is not None)) else i
        if n and n not in out: out.append(n)
    return sorted(out)


# ---- producers from the Unit Stats workbook (covers stock structures too)
def producers():
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(BAL, 'Unit_Stats.xlsx'), read_only=True)
    prod = collections.defaultdict(set)
    for i, r in enumerate(wb['Units'].iter_rows(values_only=True)):
        if i == 0 or not r[2]: continue
        uid = r[2]
        if re.search(r'(_Veteran|_Elite|_Heroic|PVEGameMode|_Deployed|_Summoned|Unpacking|_EA)$', uid): continue
        if r[13] in (None, 'None'): continue
        for b in str(r[13]).split(','):
            b = b.strip()
            if b and b not in ('ReinforcementBay', 'CDMTower', 'GDICDMTower', 'GDICDMTower2', 'ForgottenCDMTower', 'ForgottenCDMTower2'):
                prod[b].add(uid)
    return prod


PROD = producers()


def tok(u):
    if isinstance(u, tuple): return u
    return F.UPG[u]


def fix_abil(a):
    a = F.SHORT.get(a, a)
    a = a.replace('(Air Tower/Airfield)', '(Airfield)').replace('Call For Transport', 'Call for Transport')
    return a


def upg_list(spec, d):
    if 'upg' in spec:
        items = [tok(u) for u in spec['upg']]
    else:
        items = []
        for n, w in d['upgs']:
            if re.search(r'Loadout$', n): continue
            ws = ', '.join(clist([x.strip() for x in w.split(',')])) if w else ''
            items.append((n, ws))
    seen = []
    for it in C.sort_upg(items):
        if it not in seen: seen.append(it)
    return seen


def choose(members):
    """representative member: first one whose data draft has a weapon (squads: the soldier), else the first with XML."""
    best = None
    for oid in members:
        o = P.objs.get(oid)
        if o is None: continue
        d = (g.draft_structure if g.category(o) == 'structure' else g.draft_unit)(P, oid, o)
        if best is None: best = (oid, o, d)
        if d['names']: return oid, o, d
    return best


RN = chr(92) * 2 + 'n'
KWROWS = [x for x in csv.DictReader(open(os.path.join(D, 'audit.csv'), encoding='utf-8-sig')) if x['port'] == 'KW']
KW = collections.defaultdict(list)
for _x in KWROWS: KW[(_x['type_key'], _x['desc_key'])].append(_x['id'])


def contradictions(cur_t, cur_d, new_t, new_d):
    """claims of the current text that the final text drops or changes (damage type, strong vs, upgrade bullets)."""
    out = []
    ct = re.search(r'Damage Type: (.*?)(?:' + RN + '|$)', cur_t); nt = re.search(r'Damage Type: (.*?)(?:' + RN + '|$)', new_t)
    if ct and nt and ct[1].strip(' .').upper() != nt[1].strip(' .').upper(): out.append(f'damage type: text said {ct[1]}, now {nt[1]}')
    cs = re.search(r'Strong vs[.]? (.*?)(?:' + RN + '|$)', cur_t); ns = re.search(r'Strong vs[.]? (.*?)(?:' + RN + '|$)', new_t)
    if cs and ns and cs[1].strip(' .') != ns[1].strip(' .'): out.append(f'strong vs: text said {cs[1].strip(" .")}, now {ns[1].strip(" .")}')
    def cut(d):
        lines = d.split(C.NL)
        if 'Upgrades:' not in lines: return None
        i = lines.index('Upgrades:'); res = []
        for b in lines[i + 1:]:
            if not b.startswith(C.BUL): break
            res.append(b[len(C.BUL):])
        return res
    cu, nu = cut(cur_d), cut(new_d)
    if cu is not None and nu is not None:
        drop = [u for u in cu if u not in nu and u != 'None']
        if drop: out.append('upgrades in the text but not in the data: ' + '; '.join(drop))
    return out


def notes_for(spec, rep):
    n = []
    if spec.get('note'): n.append(spec['note'])
    if rep is None: n.append('no XML for this object: curated by hand from its current string')
    return n


def main():
    rows = [x for x in csv.DictReader(open(os.path.join(D, 'audit.csv'), encoding='utf-8-sig'))
            if x['port'] == 'TW' and x['faction'] in ('GDI', 'NEUTRAL', '(no source)') and x['id'] != 'NODPhantomDeployed'
           ]
    groups = collections.OrderedDict()
    for x in rows: groups.setdefault((x['type_key'], x['desc_key']), []).append(x)
    out = {'gdi': [], 'neutral': []}; missing = []; notes = []
    for (tk, dk), mem in groups.items():
        ids = [m['id'] for m in mem]
        key = (dk or tk).split(':', 1)[1]
        spec = F.SPEC.get(key) or F.SPEC.get(tk.split(':', 1)[1])
        if spec is None:
            missing.append((key, ids[:3])); continue
        kind = mem[0]['kind']
        rep = choose(ids)
        d = rep[2] if rep else None
        dmg = spec['dmg'] if 'dmg' in spec else (d['names'] if d else [])
        if not dmg: strong = []
        elif 'strong' in spec: strong = spec['strong']
        elif 'dmg' in spec:
            anti = {'ANTI_GROUND', 'ANTI_AIRBORNE_VEHICLE'} if spec.get('air') else {'ANTI_GROUND'}
            strong = g.strong_vs(P, dmg, anti)
        else: strong = d['strong']
        abil = [(fix_abil(a), '') for a in spec['abil']]
        if kind == 'structure' or mem[0]['category'] == 'structure':
            upg = upg_list(spec, d) if d else []
            built = spec['built'] if 'built' in spec else clist(d['built_at'])
            power = spec.get('power', d['power'] if d else 'None')
            req = spec['req'] if 'req' in spec else clist(d['requires'])
            prod = set(clist(d['produces'])) if d else set()
            for oid in ids:
                for u in PROD.get(oid, ()):
                    n = P.oname(u)
                    if n: prod.add(n)
            prod = spec['prod'] if 'prod' in spec else sorted(prod)
            res = spec['res'] if 'res' in spec else (clist(d['researches']) if d else [])
            unl = spec['unl'] if 'unl' in spec else (clist(d['unlocks']) if d else [])
            t, ds = C.mk_struct(spec['type'], dmg, strong, built, power, req, prod, res, unl, abil, upg)
            kd = 'structure'
        else:
            upg = upg_list(spec, d) if d else []
            t, ds = C.mk_unit(spec['type'], dmg, strong, abil, upg); kd = 'unit'
        fac = 'neutral' if (mem[0]['faction'] == 'NEUTRAL' or ids[0].endswith('PlayerPower')) else 'gdi'
        kw_ids = KW.get((tk, dk), [])
        cur_t = mem[0]['current_type'].replace('~', C.NB); cur_d = mem[0]['current_desc'].replace('~', C.NB)
        known = {n for n, _ in (d['abil'] if d else [])}
        unver = [a for a, _ in abil if a not in known and not a.startswith('and ')]
        contra = contradictions(cur_t, cur_d, t, ds)
        out[fac].append(dict(faction=fac.upper(), ports=['TW', 'KW'] if kw_ids else ['TW'], primary=(rep[0] if rep else ids[0]), ids=ids, kw_ids=kw_ids,
                             type_key=tk, desc_key=dk, new_desc_label=(not dk), kind=kd, name=mem[0]['name'], type=t, desc=ds,
                             notes=notes_for(spec, rep), unverified=unver, contradicted=contra))
    for fac, ents in out.items():
        json.dump(dict(faction=fac.upper(), standard='DESCRIPTION_STANDARD.md', generator='tools/curate_main.py', type_extra=[x for x in C.TYPE_EXTRA if any(e['type'].startswith(x + '.') for e in ents)], entries=ents),
                  open(os.path.join(OUT, fac + '.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print(fac, len(ents), 'label groups,', sum(len(e['ids']) for e in ents), 'objects')
    print('no spec for:', missing)


if __name__ == '__main__':
    main()
