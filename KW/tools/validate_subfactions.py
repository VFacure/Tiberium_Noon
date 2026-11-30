"""Stage B validator: the six subfactions are restored and mirror their main factions; nothing else changed.

    python tools/validate_subfactions.py <stage-A.big> <stage-B.big>

Checks (each one a named result in reports/subfaction-validation.json):
  templates   all nine faction templates selectable; each subfaction keeps its native KW Side and plays
              its main family's starting building, spellbooks, AI type, money and income rules; keeps its
              own upgrade; the three main templates are byte-identical to stage A.
  side_list   what the KW skirmish/lobby Side dropdown really shows: ONE entry per distinct Side of the
              PlayableSide templates, and only Sides the engine knows (cnc3ep1.dat 1.2 maps the Side name
              to a faction id at 0x5408F8: GDI, SteelTalons, ZOCOM, NOD, BlackHand, MarkedOfKane, Alien,
              Reaper17, Traveler59). Must be all nine. Stage B (compile-noon-001/002) passed every other
              check but listed only GDI, Nod, Scrin in the real game (C-34), because the subfactions sat
              on their family's Side.
  aliases     every subfaction structure/MCV alias is the main family's effective object (same side) with
              only id and EquivalentTo changed; subfaction MCVs carry the main MCV's AI start chain.
  resolve     every subfaction starting building, alias command set and alias prototype is in the stream.
  ai          each family side has skirmish AI personalities and crawler AI in the source, and every
              subfaction Side has the family's skirmish personalities and opening moves compiled in the
              stream (tools/author_subfaction_ai.py).
  isolation   compiled against stage A, only the subfaction aliases, army aliases, the subfaction-side AI
              copies and the template INI differ; every other stream asset (all main-faction gameplay) is
              byte-identical.
  campaign    the campaign trace of the stage B stream has no unresolved spawn reference that stage A
              did not already have (stock map objects the game itself never defined).
"""
import sys, json, re, subprocess, copy, xml.etree.ElementTree as E
from pathlib import Path

sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
sys.path.insert(0, str(F / 'tools'))
from manifest import read_manifest

N = 'uri:ea.com:eala:asset'; t = lambda x: '{' + N + '}' + x
FAMILIES = {'GDI': ['SteelTalons', 'ZOCOM'], 'NOD': ['BlackHand', 'MarkedOfKane'], 'Alien': ['Reaper17', 'Traveler59']}
ENGINE_SIDES = ['GDI', 'SteelTalons', 'ZOCOM', 'NOD', 'BlackHand', 'MarkedOfKane', 'Alien', 'Reaper17', 'Traveler59']
SUBS = {m: f for f, ms in FAMILIES.items() for m in ms}
res = {}


def check(name, ok, **detail):
    res[name] = dict(passed=bool(ok), **detail)
    print(('PASS ' if ok else 'FAIL ') + name, {k: v for k, v in detail.items() if not isinstance(v, (list, dict)) or len(str(v)) < 300})


def blocks(text):
    out = {}
    for m in re.finditer(r'(?ims)^PlayerTemplate\s+(\w+)\s*\n(.*?)^End\s*$', text):
        fields = {}
        for line in m[2].splitlines():
            s = line.split(';', 1)[0].strip()
            if '=' in s:
                k, v = s.split('=', 1); fields[k.strip().lower()] = v.strip()
        out[m[1]] = (fields, m[0])
    return out


def big_entry(big, name):
    from archive_utils import catalog
    row = next(r for r in catalog(Path(big)) if r['name'] == name)
    with open(big, 'rb') as f:
        f.seek(row['offset']); return f.read(row['size'])


def main():
    stage_a, stage_b = Path(sys.argv[1]), Path(sys.argv[2])
    # templates
    a = blocks(big_entry(stage_a, 'data/ini/playertemplate.ini').decode('cp1252'))
    b = blocks(big_entry(stage_b, 'data/ini/playertemplate.ini').decode('cp1252'))
    native_ini = blocks((B / 'inputs/kw-sidecars/data/ini/playertemplate.ini').read_bytes().decode('cp1252'))
    bad = []
    for fam, members in FAMILIES.items():
        main = b['Faction' + fam][0]
        if b['Faction' + fam][1] != a['Faction' + fam][1]: bad.append(('main template changed', fam))
        if main.get('playableside', '').lower() != 'yes': bad.append(('main not playable', fam))
        for m in members:
            s = b['Faction' + m][0]
            if s.get('playableside', '').lower() != 'yes': bad.append(('not playable', m))
            native = native_ini['Faction' + m][0].get('side')
            if s.get('side') != native or s.get('side', '').lower() == fam.lower(): bad.append((m, 'side', s.get('side'), 'native', native))
            for k in ['startingbuilding', 'startingmetabuilding', 'spellbook', 'spellbookmp', 'defaultplayeraitype',
                      'startmoney', 'moneycapsp', 'moneycapmp', 'resourcemodifiervalues', 'purchasesciencecommandset', 'purchasesciencecommandsetmp']:
                if s.get(k) != main.get(k): bad.append((m, k, s.get(k), main.get(k)))
            ups = s.get('initialupgrades', '').split()
            if 'Upgrade_%sFaction' % fam not in ups or 'Upgrade_%sFaction' % m not in ups: bad.append((m, 'upgrades', ups))
    other = sorted(n for n in a if n not in b or (n not in ['Faction' + x for x in list(FAMILIES) + list(SUBS)] and a[n][1] != b[n][1]))
    check('templates', not bad and not other, problems=bad, other_templates_changed=other, playable=sorted(n for n, v in b.items() if v[0].get('playableside', '').lower() == 'yes'))

    # side_list: what the game shows (one entry per distinct Side among playable templates, engine-known Sides only)
    shown, seen = [], set()
    for n, (f, _) in b.items():
        if f.get('playableside', '').lower() != 'yes' or n == 'FactionRandom': continue
        side = f.get('side', ''); key = side.lower()
        if key in seen or key not in [x.lower() for x in ENGINE_SIDES]: continue
        seen.add(key); shown.append(side)
    want = sorted(x.lower() for x in ENGINE_SIDES)
    check('side_list', sorted(x.lower() for x in shown) == want, shown=shown, expected=ENGINE_SIDES,
          note='live-proven rule: KW lists one skirmish faction per Side (C-34)')

    # aliases: effective main object vs alias, by the same resolution the alias author uses
    ix = json.loads((B / 'inputs/tw-golden-index.json').read_text()); conv = json.loads((B / 'reports/source-conversion-map.json').read_text())
    rows = json.loads((B / 'reports/campaign-structure-alias-authoring.json').read_text())['aliases']
    aliases = {e.get('id'): e for e in E.parse(B / 'source/kw-generated/CampaignStructureAliases.xml').getroot()}
    diffs = []; mcv = []
    for r in rows:
        rel = ix['GameObject:' + r['prototype']]['file']
        proto = next(e for e in E.parse(B / conv.get(rel, rel)).getroot() if e.get('id') == r['prototype'])
        al = copy.deepcopy(aliases[r['object']]); pr = copy.deepcopy(proto)
        for e in (al, pr):
            for x in e.iter():  # layout whitespace is not content
                x.text = (x.text or '').strip() or None; x.tail = None
            e.set('id', '-')
            for q in e.findall(t('EquivalentTo')): e.remove(q)
        if E.tostring(al) != E.tostring(pr): diffs.append(r['object'])
        if r['object'].endswith('MCV'):
            tags = set(re.findall(r'ModuleTag_FR_AI\w+', E.tostring(aliases[r['object']]).decode()))
            mtags = set(re.findall(r'ModuleTag_FR_AI\w+', E.tostring(proto).decode()))
            mcv.append({'mcv': r['object'], 'equal_ai_modules': tags == mtags, 'modules': sorted(tags)})
    check('aliases', not diffs and all(x['equal_ai_modules'] for x in mcv), aliases=len(rows), differing=diffs, mcvs=mcv)

    # resolve
    stream = {x['name'] for x in read_manifest(B / 'candidate/data/static_mod.manifest')[1] if x['binary_bytes']}
    stock = set()
    for p in (B / 'reference/KW').glob('*.manifest'):
        if any(s in p.name.lower() for s in ['__data_static_common', '__data_static_l_common', '__data_global_common']):
            stock.update(x['name'] for x in read_manifest(p)[1])
    avail = stream | stock; missing = []
    for m in SUBS:
        sb = b['Faction' + m][0].get('startingbuilding')
        if 'GameObject:' + sb not in avail: missing.append(('startingbuilding', m, sb))
    for r in rows:
        for n in ['GameObject:' + r['object'], 'LogicCommandSet:' + r['commandset'], 'GameObject:' + r['prototype']]:
            if n not in avail: missing.append((r['object'], n))
    check('resolve', not missing, missing=missing)

    # ai wiring in the source the build compiles
    sides = {}
    for p in (B / 'recovered-native/AIPersonalityDefinition').glob('*.xml'):
        for e in E.parse(p).getroot():
            if e.get('SkirmishPersonality') == 'True':
                for s in e.findall(t('Side')): sides.setdefault(s.text, []).append(e.get('id'))
    plans = (B / 'source/kw-generated/OpeningPlans.xml').read_text(encoding='utf-8')
    crawler = (B / 'source/kw-generated/CrawlerAI.xml').read_text(encoding='utf-8')
    ai = {f: {'personalities': len(sides.get(f, [])), 'opening_plans': plans.count('Side="%s"' % f) + plans.count(f), 'crawler_ai_refs': crawler.count(f)} for f in FAMILIES}
    authored = json.loads((B / 'reports/subfaction-ai-authoring.json').read_text())
    sub_ai = {}
    for r in authored['personalities']:
        v = sub_ai.setdefault(r['side'], {'personalities': 0, 'missing_in_stream': []}); v['personalities'] += 1
        for n in ['AIPersonalityDefinition:' + r['personality']] + ['SkirmishOpeningMove:%s_%s' % (m, r['side']) for m in r['opening_moves']]:
            if n not in stream: v['missing_in_stream'].append(n)
    fam_count = {f: len(sides.get(f, [])) for f in FAMILIES}
    ok_sub = all(sub_ai.get(m, {}).get('personalities') == fam_count[SUBS[m]] and not sub_ai[m]['missing_in_stream'] for m in SUBS)
    check('ai', all(v['personalities'] and v['crawler_ai_refs'] for v in ai.values()) and ok_sub, per_family_side=ai, per_subfaction_side=sub_ai,
          note='each subfaction Side carries a copy of every family skirmish personality and its opening moves')

    # isolation: compiled diff against stage A
    rep = B / 'reports/stage-b-vs-stage-a.json'
    subprocess.run([sys.executable, str(F / 'tools/compare_builds.py'), str(stage_a), str(stage_b), str(rep)], check=True)
    d = json.loads(rep.read_text())
    allowed = {'GameObject:' + r['object'] for r in rows} | {'ArmyDefinition:%sArmy' % m for m in SUBS}
    allowed |= {'AIPersonalityDefinition:' + r['personality'] for r in authored['personalities']} | {'SkirmishOpeningMove:' + m for m in authored['opening_moves']}
    unexpected = [n for n in d['stream']['changed'] + d['stream']['added'] + d['stream']['removed'] if n not in allowed]
    explained = json.loads(subprocess.run([sys.executable, str(F / 'tools/explain_build_diff.py'), str(stage_a), str(stage_b),
                                           str(B / 'reports/stage-b-vs-stage-a-explained.json')], check=True, capture_output=True,
                                          text=True) and (B / 'reports/stage-b-vs-stage-a-explained.json').read_text())
    from build_kw_localization import parse_csf
    ca = dict(parse_csf(big_entry(stage_a, 'cnc3.csf'))[1]); cb = dict(parse_csf(big_entry(stage_b, 'cnc3.csf'))[1])
    csf_changed = sorted(k for k in set(ca) | set(cb) if ca.get(k) != cb.get(k))
    branding = json.loads((F / 'branding.json').read_text(encoding='utf-8'))['strings']
    entries_unexpected = [n for n in explained['other_entry_differences'] if n not in ['data/ini/playertemplate.ini', 'cnc3.csf']]
    if any(k not in branding for k in csf_changed):
        entries_unexpected.append(('cnc3.csf labels', csf_changed))
    if explained['cdata_byte_differences']:
        entries_unexpected.append(('cdata', explained['cdata_byte_differences']))
    # The string table changes only by the names of the added subfaction-side AI assets (strictly additive).
    hash_pat = rb'(?<![\x21-\x7e])[A-Za-z_][A-Za-z0-9_]{5,}(?=\x00)'
    ha = set(re.findall(hash_pat, big_entry(stage_a, 'data/stringhashes.bin')))
    hb = set(re.findall(hash_pat, big_entry(stage_b, 'data/stringhashes.bin')))
    new_names = {n.split(':', 1)[1].encode() for n in allowed if n.startswith(('AIPersonalityDefinition:', 'SkirmishOpeningMove:'))}
    strings_ok = not (ha - hb) and (hb - ha) <= new_names
    if strings_ok: allowed = allowed | {'StringHashTable:TheStringTable'}
    for stem, names in explained['stream_payload_differences'].items():
        # Campaign map streams may carry mission-local copies of aliased objects; those change with the alias.
        if any(n not in allowed for n in names):
            entries_unexpected.append((stem, [n for n in names if n not in allowed]))
    check('isolation', not unexpected and not entries_unexpected, stream_changed=len(d['stream']['changed']), stream_equal=d['stream']['equal'],
          unexpected_assets=unexpected, unexpected_entries=entries_unexpected,
          string_table={'removed': len(ha - hb), 'added': len(hb - ha), 'all_added_are_new_ai_asset_names': strings_ok})

    # campaign
    trace_a = json.loads((B / 'reports/subfaction-campaign-trace-stage-a.json').read_text())
    subprocess.run([sys.executable, str(F / 'tools/trace_subfaction_campaign.py'), str(B / 'candidate/data/static_mod.manifest'),
                    str(B / 'reports/subfaction-campaign-trace.json')], check=True, capture_output=True)
    trace_b = json.loads((B / 'reports/subfaction-campaign-trace.json').read_text())
    def unresolved(tr):
        return {(m['map'], p, n) for m in tr['maps'] for p, v in m['players'].items() for n in v['unresolved'] if n != '<none>'}
    new = sorted(unresolved(trace_b) - unresolved(trace_a))
    check('campaign', not new, new_unresolved=new, stock_unresolved_unchanged=sorted(unresolved(trace_a)))

    ok = all(v['passed'] for v in res.values())
    (F / 'reports/subfaction-validation.json').write_text(json.dumps({'passed': ok, 'checks': res}, indent=1, default=list))
    print('ALL PASSED' if ok else 'FAILED'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
