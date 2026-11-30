"""C-46 (KW 0.1.11): one themed uplink per side (nine sides), researchable on every crawler of its family
(docs/SUBFACTION_UPGRADES.md, sides and unit lists in tools/c46_sides.py).

    python tools/author_c46.py            dry run: checks every anchor, writes nothing
    python tools/author_c46.py --write    applies the edits once (each old text is asserted first)

What it writes (all compile inputs, nothing frozen is edited):
  _Build/source/kw-generated/SubfactionUpgradesC46.xml   the nine UpgradeTemplates ($0, 1 s), AttributeModifiers (RATE_OF_FIRE 110 %,
                                                          HEALTH_MULT 110 %), research LogicCommands, their buttons, and the per-subfaction
                                                          copies of the crawler command sets
  the six human crawlers (+ the Scrin Signal Transmitter)  one CommandSetUpgrade per subfaction of the family, triggered by that
                                                          subfaction's own player upgrade (Upgrade_<Side>Faction), that swaps in its set
  the six human crawler command sets                      the family's main uplink next to the other uplinks
  the six AI crawler command sets and objects             every family uplink listed, and granted at creation (the effect modules only
                                                          fire for the owner's own side, see below)
  every unit of every side (+ its X_Veteran/_Elite/_Heroic variants)
                                                          one AttributeModifierUpgrade: the side's upgrade, AND (subfaction) its player
                                                          marker (RequiresAllTriggers), or (main side) NOT any subfaction marker
Writes reports/c46-authoring.json, reports/c46-approved-fields.json, reports/command-queue-overrides-c46.json and adds the
labels to localization-fallbacks.json.
"""
from pathlib import Path
import sys, json, hashlib, re, collections, xml.etree.ElementTree as E
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; S = B / 'source'
sys.path.insert(0, str(F / 'tools'))
from kw_source_resolve import resolve, INDEX, CONV
import c46_sides as C
WRITE = '--write' in sys.argv
BS = chr(92)
GEN = S / 'kw-generated/SubfactionUpgradesC46.xml'
CRAWLER_AI = S / 'kw-generated/CrawlerAI.xml'
edits = {}; log = []


def text(p):
    p = Path(p); return edits[p][1] if p in edits else p.read_text(encoding='utf-8')


def put(p, new):
    p = Path(p); edits[p] = (edits[p][0] if p in edits else p.read_text(encoding='utf-8'), new)


def span(s, tag, oid):
    m = re.search(r'<%s id="%s"[\s>/]' % (tag, re.escape(oid)), s); assert m, (tag, oid)
    end = s.index('</%s>' % tag, m.start()) + len('</%s>' % tag); return m.start(), end


def obj_path(oid):
    p = resolve('GameObject:' + oid); assert p is not None and p.exists(), ('no source for', oid)
    assert 'tw-golden' not in str(p), ('frozen golden file', oid, p)
    return p


def add_module(p, oid, snippet, why, anchor='</Behaviors>'):
    s = text(p); a, b = span(s, 'GameObject', oid); body = s[a:b]
    assert snippet.split('id="')[1].split('"')[0] and ('id="%s"' % snippet.split('id="')[1].split('"')[0]) not in body, ('module exists', oid, snippet[:60])
    i = body.rindex(anchor); j = body.rfind('\n', 0, i)
    assert body[j + 1:i].strip() == '', (oid, 'unexpected </Behaviors> placement')
    nb = body[:j + 1] + snippet + body[j + 1:]
    put(p, s[:a] + nb + s[b:]); log.append((oid, why))


# ---------------------------------------------------------------- unit modules
def variants(uid):
    out = [uid]
    for v in ('Veteran', 'Elite', 'Heroic'):
        p = resolve('GameObject:%s_%s' % (uid, v))
        if p is not None and p.exists(): out.append('%s_%s' % (uid, v))
    return out


def module(side, uid):
    d = C.SIDES[side]
    trig = ['<TriggeredBy>%s</TriggeredBy>' % C.upgrade_id(side)]
    if d['marker']: trig.append('<TriggeredBy>%s</TriggeredBy>' % d['marker'])
    trig += ['<ConflictsWith>%s</ConflictsWith>' % c for c in d['conflicts']]
    return ('      <AttributeModifierUpgrade id="ModuleTag_C46_%s" RequiresAllTriggers="%s" RequiresAllConflictingTriggers="False" Permanent="False" '
            'WaypointMode="False" WaypointModeTerminal="True" AttributeModifier="%s">\n%s\n      </AttributeModifierUpgrade>\n') % (
        side, 'True' if d['marker'] else 'False', C.modifier_id(side), '\n'.join('        ' + t for t in trig))


unit_rows = collections.OrderedDict()
for side, d in C.SIDES.items():
    rows = []
    for uid in d['units']:
        for vid in variants(uid):
            p = obj_path(vid); s = text(p); a, b = span(s, 'GameObject', vid); head = s[a:s.index('>', a)]
            kind = re.search(r'KindOf="([^"]*)"', head).group(1).split()
            if side == 'GDI': assert 'AIRCRAFT' in kind, (vid, 'not an aircraft')
            add_module(p, vid, module(side, uid), 'C-46 %s uplink effect' % side)
            rows.append(vid)
    unit_rows[side] = rows

# ---------------------------------------------------------------- command sets
def cmds_of(body): return re.findall(r'<Cmd>([^<]*)</Cmd>', body)


def set_file(name):
    if name.startswith('FR_AI_'):
        return CRAWLER_AI
    p = resolve('LogicCommandSet:' + name); assert p is not None and 'tw-golden' not in str(p), (name, p); return p


def set_body(name):
    p = set_file(name); s = text(p); a, b = span(s, 'LogicCommandSet', name); return p, s, a, b


def with_cmds(body, cmds):
    ind = re.search(r'\n(\s*)<Cmd>', body).group(1)
    head = body[:body.index('<Cmd>')].rstrip(' ')
    return head + ''.join('%s<Cmd>%s</Cmd>\n' % (ind, c) for c in cmds) + body[body.rindex('</Cmd>') + len('</Cmd>\n'):]


def last_uplink(cmds):
    idx = [i for i, c in enumerate(cmds) if re.search(r'Uplink|Weaponized|PurchaseUpgrade', c)]
    assert idx, cmds; return idx[-1]


queues = []; variant_sets = []; row_changes = {}
for fam, hosts in C.HOSTS.items():
    sides = C.FAMILIES[fam]; main = sides[0]; subs = sides[1:]
    for host in hosts:
        hp = obj_path(host); hs = text(hp); a, b = span(hs, 'GameObject', host)
        base = re.search(r'\sCommandSet="([^"]*)"', hs[a:hs.index('>', a)]).group(1)
        # human base set: the main side's uplink after the last uplink
        p, s, a2, b2 = set_body(base); body = s[a2:b2]; old = cmds_of(body); assert C.command_id(main) not in old, base
        new = list(old); new.insert(last_uplink(old) + 1, C.command_id(main))
        put(p, s[:a2] + with_cmds(body, new) + s[b2:])
        queues.append({'queue': base, 'file': str(p.relative_to(F)), 'before_commands': old, 'after_commands': new, 'removed_commands': [],
                       'added_commands': [C.command_id(main)]})
        # per-subfaction copies of the final human set: the main uplink swapped for the subfaction's
        for sub in subs:
            vid = 'FSC_C46_%s_%s' % (sub, base)
            vcmds = [C.command_id(sub) if c == C.command_id(main) else c for c in new]
            variant_sets.append((vid, vcmds))
            snippet = ('      <CommandSetUpgrade id="ModuleTag_C46_CS_%s" CommandSet="%s">\n        <TriggeredBy>%s</TriggeredBy>\n      </CommandSetUpgrade>\n'
                       % (sub, vid, C.SIDES[sub]['marker']))
            add_module(hp, host, snippet, 'C-46 %s command set for %s players' % (sub, fam))
        # AI copy: every family uplink listed; granted at creation
        ai = 'FR_AI_' + base
        if fam != 'Alien':
            p, s, a2, b2 = set_body(ai); body = s[a2:b2]; old = cmds_of(body)
            new = list(old); at = last_uplink(old) + 1
            for sd in sides: new.insert(at, C.command_id(sd)); at += 1
            put(p, s[:a2] + with_cmds(body, new) + s[b2:])
            queues.append({'queue': ai, 'file': str(p.relative_to(F)), 'before_commands': old, 'after_commands': new, 'removed_commands': [],
                           'added_commands': [C.command_id(sd) for sd in sides]})
            aid = 'FR_AI_' + host; ap = CRAWLER_AI; ats = text(ap); aa, ab = span(ats, 'GameObject', aid)
            anchor = re.search(r'      <GrantUpgradeCreate id="ModuleTag_FR_AutoWeapons"[^\n]*\n', ats[aa:ab]); assert anchor, aid
            grants = ''.join('      <GrantUpgradeCreate id="ModuleTag_FR_C46_%s" UpgradeToGrant="%s" GiveOnBuildComplete="False" />\n' % (sd, C.upgrade_id(sd)) for sd in sides)
            at = aa + anchor.end(); put(ap, ats[:at] + grants + ats[at:]); log.append((aid, 'C-46 family uplinks granted to the AI crawler'))

# ---------------------------------------------------------------- generated assets
ET = '<?xml version="1.0" encoding="utf-8"?>\n<AssetDeclaration xmlns="uri:ea.com:eala:asset">\n  <!-- C-46 (tools/author_c46.py): nine themed uplinks. Sides and unit lists: tools/c46_sides.py. -->\n'
g = [ET]
for side, d in C.SIDES.items():
    g.append('  <UpgradeTemplate id="%s" Type="PLAYER" BuildCost="0" BuildTime="1s" Options="DO_NOT_TRANSFER" DisplayName="%s" Description="%s" '
             'IconImage="%s" ResearchCompleteEvaEvent="UpgradeComplete" SkirmishAIHeuristic="IMPORTANT" />\n' % (
                 C.upgrade_id(side), C.name_label(side), C.desc_label(side), d['host_icon']))
    g.append('  <AttributeModifier id="%s" Category="NONE" Duration="0s" MetaDuration="0" StartFX="" EndFX="" ObjectStatusToSet="" StackingLimit="1" '
             'ReplaceInCategoryIfLongest="False" IgnoreIfAnticategoryActive="False">\n    <Modifier Type="RATE_OF_FIRE" Value="110%%" />\n'
             '    <Modifier Type="HEALTH_MULT" Value="110%%" />\n  </AttributeModifier>\n' % C.modifier_id(side))
    g.append('  <LogicCommand id="%s" Type="PLAYER_UPGRADE">\n    <Upgrade>%s</Upgrade>\n  </LogicCommand>\n' % (C.command_id(side), C.upgrade_id(side)))
    g.append('  <ButtonSingleStateData id="FR_State_%s">\n    <State Image="%s" Title="%s" Description="%s" />\n  </ButtonSingleStateData>\n'
             '  <UnitAbilityButtonTemplate id="FR_Button_%s" LogicCommand="%s">\n    <Data>\n      <PlayerUpgrade StateData="FR_State_%s" />\n    </Data>\n'
             '  </UnitAbilityButtonTemplate>\n' % (C.command_id(side), d['host_icon'], C.name_label(side), C.desc_label(side),
                                                      C.command_id(side), C.command_id(side), C.command_id(side)))
for vid, vcmds in variant_sets:
    g.append('  <LogicCommandSet id="%s">\n%s  </LogicCommandSet>\n' % (vid, ''.join('    <Cmd>%s</Cmd>\n' % c for c in vcmds)))
g.append('</AssetDeclaration>\n')
gen = ''.join(g)

# ---------------------------------------------------------------- strings
labels = {}
for side in C.SIDES:
    labels[C.name_label(side)] = C.SIDES[side]['title']; labels[C.desc_label(side)] = C.desc_text(side)
FB = F / 'localization-fallbacks.json'; fb = json.loads(FB.read_text(encoding='utf-8'))
assert not any(k in fb for k in labels), 'labels already present'

# ---------------------------------------------------------------- approved gameplay fields (parity validator)
def flat(e, p=''):
    out = {p + '@' + k: v for k, v in e.attrib.items()}; out[p + '#'] = (e.text or '').strip(); seen = collections.Counter()
    for c in e:
        tag = c.tag.split('}')[-1]; j = seen[tag]; seen[tag] += 1; out.update(flat(c, p + '/' + tag + '[' + str(j) + ']'))
    return out


by_path = collections.defaultdict(list)
for key, r in INDEX.items():
    rel = r['file'].replace('/', BS)
    if rel in CONV: by_path[(B / CONV[rel]).resolve()].append((key, rel))
approved = []
for p, (o, n) in edits.items():
    for key, rel in by_path.get(p.resolve(), []):
        if (B / 'ai-baseline' / p.name).exists(): continue
        ident = key.split(':', 1)[1]
        gfn = lambda s: next((e for e in E.fromstring(s.encode('utf-8')) if e.get('id') == ident), None)
        new_e = gfn(n); old_e = gfn(o); gold_e = next((e for e in E.parse(B / rel).getroot() if e.get('id') == ident), None)
        if new_e is None or old_e is None or gold_e is None or key.startswith('LogicCommandSet:'): continue
        fo, fn, gold = flat(old_e), flat(new_e), flat(gold_e)
        if fo == fn: continue
        for path in sorted(fo.keys() | fn.keys()):
            if fo.get(path) != fn.get(path) and gold.get(path) != fn.get(path):
                approved.append({'asset': key, 'path': path, 'before': gold.get(path), 'after': fn.get(path)})

# ---------------------------------------------------------------- write
sha = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest() if s is not None else None
for p, (o, n) in edits.items(): E.fromstring(n.encode('utf-8'))
E.fromstring(gen.encode('utf-8'))
print(('Writing' if WRITE else 'Dry run:'), len(edits), 'files;', sum(len(v) for v in unit_rows.values()), 'unit modules;', len(variant_sets), 'new command sets;',
      len(queues), 'changed sets;', len(approved), 'approved fields;', len(labels), 'labels')
for side, rows in unit_rows.items(): print('  %-13s %s' % (side, ', '.join(rows)))
if WRITE:
    for p, (o, n) in edits.items(): p.write_bytes(re.sub(r'\r?\n', '\r\n', n).encode('utf-8'))
    GEN.write_bytes(re.sub(r'\r?\n', '\r\n', gen).encode('utf-8'))
    fb.update(labels); FB.write_text(json.dumps(fb, indent=1, ensure_ascii=False), encoding='utf-8')
    rows = [{'file': str(p.relative_to(F)), 'before_sha256': sha(o), 'after_sha256': sha(n)} for p, (o, n) in edits.items()]
    rows.append({'file': str(GEN.relative_to(F)), 'before_sha256': None, 'after_sha256': sha(gen)})
    (F / 'reports/c46-authoring.json').write_text(json.dumps({'tool': 'tools/author_c46.py', 'files': rows, 'object_edits': [{'asset': a, 'why': w} for a, w in log],
        'units': unit_rows, 'variant_sets': [{'set': v, 'commands': c} for v, c in variant_sets],
        'labels': labels}, indent=1, ensure_ascii=False))
    (F / 'reports/c46-approved-fields.json').write_text(json.dumps({'purpose': 'C-46: reviewed gameplay field changes (docs/SUBFACTION_UPGRADES.md)', 'fields': approved}, indent=1))
    (F / 'reports/command-queue-overrides-c46.json').write_text(json.dumps({'purpose': 'Reviewed C-46 queue changes (the themed uplinks); chained after C-43 by the queue validators.', 'overrides': queues}, indent=1))
