"""C-109 validator (KW, pipeline step after validate_kw_campaigns.py; also standalone): writes reports/c109-validation.json.

A. Source: the human free-choice powers (six free crawlers, Scrin free Mobile Portals) are disabled by nothing but a pick
   (ForbiddenUpgrade Upgrade_FSC_FreeCrawlerChosen only, no NeededUpgrade); only FSC_FreeCrawlerRetireToken grants
   Upgrade_FSC_FreeCrawlerChosen and Upgrade_FSC_FreeCrawlerRetire, and only the free-choice OCLs create that token's
   parent; the campaign AI block (Upgrade_FR_CampaignAIBlocked) is DO_NOT_TRANSFER.
B. Every shipped campaign map (_Build/candidate, after patch_kw_campaigns.py): no enabled script action sets the
   availability of a free power, grants or removes an upgrade those powers depend on, deletes, kills or sells a human's
   providers or default team, or transfers a human player wholesale; each human player has its providers; every transfer
   of a human's default team to another player is followed at once by the providers' return to that human.
C. Every GameObject the build compiles: each model its FORMATION_PREVIEW draw states name, when its meshes are in the
   source, is in preview format like every stock preview mesh (no Tangents/Binormals; both UV sets within 0..1).
   Models resolved from stock streams or binary-only media are listed, not judged.
Exit status 1 on any failure.
"""
from pathlib import Path
import json
import re
import sys
import xml.etree.ElementTree as E

sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]
B = F / '_Build'
A = B / 'source/assets'
sys.path.insert(0, str(F / 'tools'))
from campaign_maps import unpack_map, players, Reader, props  # noqa: E402
from campaign_script_reader import walk, actions  # noqa: E402
from kw_source_resolve import resolve, INDEX  # noqa: E402

CHOSEN, RETIRE, BLOCK = 'Upgrade_FSC_FreeCrawlerChosen', 'Upgrade_FSC_FreeCrawlerRetire', 'Upgrade_FR_CampaignAIBlocked'
POWERS = ['SpecialPower_FSC_Free' + f + r + 'Crawler' for f in ('GDI', 'NOD') for r in ('Offensive', 'Defensive', 'Support')] + \
         ['SpecialPower_FSC_FreeAlienMobilePortals']
TOKEN, CHOICE = 'FSC_FreeCrawlerRetireToken', 'FSC_FreeCrawlerChoiceToken'
UV_SLACK = 0.05
failures = []


def fail(part, message):
    failures.append(f'{part}: {message}')


def local(tag):
    return tag.split('}')[1] if '}' in tag else tag


# ---- A. Source ----
source_report = {}
for power in POWERS:
    root = E.parse(A / f'SpecialPowerTemplate_{power}.xml').getroot()[0]
    dep = next((c for c in root if local(c.tag) == 'GameDependency'), None)
    forbidden = sorted(c.text for c in (dep if dep is not None else []) if local(c.tag) == 'ForbiddenUpgrade')
    needed = sorted(c.text for c in (dep if dep is not None else []) if local(c.tag) == 'NeededUpgrade')
    source_report[power] = {'forbidden': forbidden, 'needed': needed}
    if forbidden != [CHOSEN] or needed:
        fail('A', f'{power} depends on {forbidden + needed}, expected only ForbiddenUpgrade {CHOSEN}')
inputs = [p for p in (B / 'source').rglob('*.xml')]
granters = {CHOSEN: set(), RETIRE: set()}
choice_creators = set()
for p in inputs:
    t = p.read_text(encoding='utf-8', errors='replace')
    if CHOSEN not in t and RETIRE not in t and CHOICE not in t:
        continue
    for obj in re.finditer(r'<GameObject id="([^"]+)".*?</GameObject>', t, re.S):
        for up in (CHOSEN, RETIRE):
            if re.search(r'UpgradeToGrant="' + up + '"', obj.group(0)):
                granters[up].add(obj.group(1))
    for ocl in re.finditer(r'<ObjectCreationList id="([^"]+)".*?</ObjectCreationList>', t, re.S):
        if '>' + CHOICE + '<' in ocl.group(0):
            choice_creators.add(ocl.group(1))
# The AI's own deployed crawler variants grant the pick to their AI owner: that is the AI's choice, as designed.
AI_PICK = re.compile(r'FR_AI_FSC_(GDI|NOD)(Offensive|Defensive|Support)Crawler_(Deployed|StructureAircraft)')
for up, who in granters.items():
    if TOKEN not in who or any(w != TOKEN and not AI_PICK.fullmatch(w) for w in who):
        fail('A', f'{up} is granted by {sorted(who)}, expected only {TOKEN} and the AI crawler variants')
lua = (B / 'source/data/scripts/scripts.lua').read_text(encoding='utf-8', errors='replace')
if CHOSEN in lua or RETIRE in lua:
    fail('A', 'scripts.lua grants or names a free-choice upgrade')
unexpected = sorted(c for c in choice_creators if not re.fullmatch(r'OCL_FSC_Free\w+|OCL_FR_AI\w+Crawler', c))
if unexpected:
    fail('A', f'{CHOICE} is created by unexpected lists {unexpected}')
ai = (B / 'source/kw-generated/CrawlerAI.xml').read_text(encoding='utf-8')
block = re.search(r'<UpgradeTemplate id="' + BLOCK + r'"[^>]*>', ai)
if not block or 'DO_NOT_TRANSFER' not in block.group(0):
    fail('A', f'{BLOCK} is not DO_NOT_TRANSFER')

# ---- B. Campaign maps ----
LOSS = {'TEAM_DELETE', 'TEAM_KILL', 'TEAM_DELETE_LIVING', 'PLAYER_SELL_EVERYTHING', 'PLAYER_TRANSFER_OWNERSHIP_PLAYER',
        'UNIT_KILL_ALL_IN_AREA', 'PLAYER_KILL'}
map_report = []
maps = sorted((B / 'candidate/data/maps/official').glob('*/*.map'))
if len(maps) != 14:
    fail('B', f'{len(maps)} campaign maps in the candidate, expected 13 missions and the tutorial')
for m in maps:
    raw, names, start, chunks = unpack_map(m.read_bytes())
    people = players(names, chunks)
    humans = {p['playerName'] for p in people if p.get('playerIsHuman') and p.get('playerName')
              and p.get('playerFaction') not in ('FactionNeutral', 'FactionCivilian')}
    r = Reader(next(c for c in chunks if c['name'] == 'ObjectsList')['data'])
    labels = {}
    while r.pos < len(r.b):
        _, _, length = r.unpack('IHI'); end = r.pos + length; r.unpack('ffffI'); kind = r.string(); ps = props(r, names)
        assert r.pos == end
        name = ps.get('objectName', (None, ''))[1]
        team = next((v for k, (t, v) in ps.items() if k == 'originalOwner'), '')
        if name.startswith('FR_CampaignChoice_'):
            labels.setdefault(team.split('/', 1)[0], []).append((name, kind))
    row = {'map': m.stem, 'humans': sorted(humans), 'providers': {h: sorted(n for n, _ in v) for h, v in labels.items()},
           'transfers_away_with_return': 0, 'findings': []}
    for h in humans:
        kinds = {k for _, k in labels.get(h, [])}
        if not any(k.startswith('FSC_FreeCrawlerProvider') for k in kinds):
            fail('B', f'{m.stem}: {h} has no free crawler provider')
    teams = {t: h for h in humans for t in ('team' + h.lower(), h.lower() + '/team' + h.lower())}
    provider_names = {n.lower() for v in labels.values() for n, _ in v}
    ps = next(c for c in chunks if c['name'] == 'PlayerScriptsList')
    rows = walk(ps['data'], names)

    def scripts(rs):
        for x in rs:
            if x['kind'] == 'Script':
                yield x
            yield from scripts(x.get('children', []))
    for s in scripts(rows):
        acts = [c for c in s['children'] if c['kind'] in ('ScriptAction', 'ScriptActionFalse') and c['enabled']]
        for i, a in enumerate(acts):
            texts = [str(x.get('text') or '') for x in a['args']]
            low = [t.lower() for t in texts]
            where = f"{m.stem} '{s['label']}'"
            if a['action'] == 'PLAYER_SPECIAL_POWER_AVAILABILITY' and texts[1] in POWERS:
                fail('B', f'{where}: sets {texts[1]} to {texts[2]}')
            if a['action'] in ('GIVE_PLAYER_UPGRADE', 'REMOVE_PLAYER_UPGRADE', 'NAMED_RECEIVE_UPGRADE') and any(u in texts for u in (CHOSEN, RETIRE, BLOCK)):
                fail('B', f'{where}: {a["action"]} {texts}')
            if a['action'] in ('NAMED_KILL', 'NAMED_DELETE') and low and low[0] in provider_names:
                fail('B', f'{where}: {a["action"]} of a provider')
            if a['action'] in LOSS:
                hit = any(t in teams for t in low) or (a['action'] in ('PLAYER_SELL_EVERYTHING', 'PLAYER_TRANSFER_OWNERSHIP_PLAYER', 'PLAYER_KILL')
                                                       and low and low[0] in {h.lower() for h in humans} | {'<local player>', '<all players>'})
                if hit:
                    fail('B', f'{where}: {a["action"]} {texts} can remove a human\'s providers')
            if a['action'] == 'TEAM_TRANSFER_TO_PLAYER' and low[0] in teams and low[1] != teams[low[0]].lower():
                human = teams[low[0]]
                want = sorted(n.lower() for n, _ in labels.get(human, []))
                after = acts[i + 1:i + 1 + len(want)]
                got = sorted(x['args'][0]['text'].lower() for x in after if x['action'] == 'NAMED_TRANSFER_OWNERSHIP_PLAYER'
                             and x['args'][1]['text'].lower() == human.lower())
                if got != want:
                    fail('B', f'{where}: {human}\'s default team goes to {texts[1]} without its providers coming back ({got})')
                else:
                    row['transfers_away_with_return'] += 1
                    row['findings'].append(f"'{s['label']}' hands {texts[0]} to {texts[1]}; providers returned to {human}")
    map_report.append(row)

# ---- C. Formation previews ----
state = re.compile(r'<ModelConditionState[^>]*ConditionsYes="[^"]*FORMATION_PREVIEW[^"]*"[^>]*>\s*<Model Name="([^"]+)"', re.S)


def mesh_files(model):
    kind, ident = model.split(':', 1)
    if kind == 'W3DMesh':
        cands = [A / f'W3DMesh_{ident}.xml', A / f'Stock_W3DMesh_{ident}.xml']
        return [c for c in cands if c.exists()]
    if kind == 'W3DContainer':
        c = A / f'W3DContainer_{ident}.xml'
        if not c.exists():
            return []
        out = []
        for mesh in re.findall(r'<Mesh>W3DMesh:([^<]+)</Mesh>', c.read_text(encoding='utf-8', errors='replace')):
            out += [x for x in (A / f'W3DMesh_{mesh}.xml', A / f'Stock_W3DMesh_{mesh}.xml') if x.exists()]
        return out
    return []


def preview_defects(path):
    mesh = E.parse(path).getroot()[0]
    defects = []
    for sec in mesh:
        tag = local(sec.tag)
        if tag in ('Tangents', 'Binormals') and len(sec):
            defects.append(f'{tag} (bump-map vertex data)')
        if tag == 'TexCoords' and len(sec):
            xs = [float(e.get('X')) for e in sec]
            ys = [float(e.get('Y')) for e in sec]
            if min(xs + ys) < -UV_SLACK or max(xs + ys) > 1 + UV_SLACK:
                defects.append(f'UVs {min(xs + ys):.2f}..{max(xs + ys):.2f}')
    return defects


preview = {'checked': {}, 'not_in_source': {}, 'defects': {}}
seen = set()
for key in INDEX:
    if not key.startswith('GameObject:'):
        continue
    p = resolve(key)
    if not p or not p.exists() or p in seen:
        continue
    seen.add(p)
    for model in sorted(set(state.findall(p.read_text(encoding='utf-8', errors='replace')))):
        files = mesh_files(model)
        unit = key.split(':', 1)[1]
        if not files:
            preview['not_in_source'].setdefault(model, []).append(unit)
            continue
        defects = sorted({d for f in files for d in preview_defects(f)})
        preview['checked'].setdefault(model, []).append(unit)
        if defects:
            preview['defects'].setdefault(model, {'units': [], 'defects': defects})['units'].append(unit)
for model, d in preview['defects'].items():
    fail('C', f'{model} (used by {d["units"]}) is not in preview format: {d["defects"]}')
# A model the source does not hold must be a stock preview (named *_FP, *_FP_FS, or the invisible-bone helper); a mod body
# model drawn as the ghost is the same defect as a body-derived preview mesh.
preview['body_models_as_ghost'] = {m: u for m, u in preview['not_in_source'].items() if not re.search(r'_FP(_FS)?$|FXINVISBONE', m.split(':', 1)[1])}
for model, units in preview['body_models_as_ghost'].items():
    fail('C', f'{model} (used by {units}) is a body model drawn as the formation ghost')

report = {'source': source_report, 'granters': {k: sorted(v) for k, v in granters.items()}, 'choice_token_creators': sorted(choice_creators),
          'maps': map_report, 'formation_preview': {'checked_models': len(preview['checked']), 'defects': preview['defects'],
                                                    'not_in_source_models': len(preview['not_in_source']),
                                                    'body_models_as_ghost': preview['body_models_as_ghost']},
          'failures': failures, 'pass': not failures}
(F / 'reports').mkdir(exist_ok=True)
(F / 'reports/c109-validation.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
for f in failures:
    print('FAIL', f)
print('C-109:', 'ALL PASS' if not failures else f'{len(failures)} failure(s)',
      f"(maps {len(map_report)}, previews checked {len(preview['checked'])}, defects {len(preview['defects'])}, "
      f"body models as ghost {len(preview['body_models_as_ghost'])})")
sys.exit(1 if failures else 0)
