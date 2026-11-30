"""C-39 (KW 0.1.7): research clock on buildings that also train units, jump-jet fumes, AI personalities.

    python tools/author_c39.py            (dry run: checks every anchor, writes nothing)
    python tools/author_c39.py --write    (applies the edits once; asserts the old text first)

(P) docs/RESEARCH_OVERLAY.md. KW's Object keeps its production queues in a map keyed by queue Type
(cnc3ep1.dat 1.2: Object::getProductionUpdate(type) at 0x70126c; Type -1 asks for the map's first entry, the lowest
key). The command-bar progress and state paths ask with -1. Type order is INVALID -1, MAIN_STRUCTURE 0, OTHER_STRUCTURE 1,
INFANTRY 2, VEHICLE 3, AIRCRAFT 4, UPGRADE 5, so on a building that has an UPGRADE queue next to an INFANTRY / VEHICLE /
AIRCRAFT / OTHER_STRUCTURE queue the -1 lookup always lands on the unit queue: the research runs in the UPGRADE queue
but the clock and the grey-out look at the unit queue and see nothing. A research-only building has one queue, so it
works. The fix gives those research queues the untyped Type INVALID (-1): it becomes the map's first entry, so the
command bar finds the research, while every unit/structure keeps its own typed queue (units are looked up by their own
ProductionQueueType, 0x6681c1). The tool asserts that nothing these buildings make has an untyped ProductionQueueType,
which would otherwise fall into the research queue.

Writes reports/c39-authoring.json and reports/c39-approved-fields.json.
"""
from pathlib import Path
import sys, json, hashlib, re, collections, xml.etree.ElementTree as E
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; S = B / 'source'
sys.path.insert(0, str(F / 'tools'))
from kw_source_resolve import resolve, INDEX, CONV
WRITE = '--write' in sys.argv
edits = {}; log = []


def text(p):
    p = Path(p); return edits[p][1] if p in edits else p.read_text(encoding='utf-8')


def put(p, new):
    p = Path(p); edits[p] = (edits[p][0] if p in edits else p.read_text(encoding='utf-8'), new)


def span(s, oid, tag='GameObject'):
    m = re.search(r'<%s id="%s"' % (tag, re.escape(oid)), s); assert m, oid
    return m.start(), s.index('</%s>' % tag, m.start()) + len('</%s>' % tag)


def qtype(tag):
    m = re.search(r'\sType="([^"]*)"', tag); return m.group(1) if m else 'INVALID'


# ---------------------------------------------------------------- (P) research queue first in the queue map
CRAWLER_AI = S / 'kw-generated/CrawlerAI.xml'
TARGETS = [(resolve('GameObject:' + o), o) for o in (
    'NODHandOfNOD', 'NODHandOfNODPVEGameMode', 'NODSecretShrine',
    'FSC_GDIDefensiveCrawler_Deployed', 'FSC_GDIOffensiveCrawler_Deployed', 'FSC_GDISupportCrawler_StructureAircraft',
    'FSC_NODDefensiveCrawler_Deployed', 'FSC_NODOffensiveCrawler_Deployed', 'FSC_NODSupportCrawler_StructureAircraft')]
TARGETS += [(CRAWLER_AI, 'FR_AI_' + o) for o in (
    'FSC_GDIDefensiveCrawler_Deployed', 'FSC_GDIOffensiveCrawler_Deployed', 'FSC_GDISupportCrawler_StructureAircraft',
    'FSC_NODDefensiveCrawler_Deployed', 'FSC_NODOffensiveCrawler_Deployed', 'FSC_NODSupportCrawler_StructureAircraft')]
UNIT_TYPES = {'MAIN_STRUCTURE', 'OTHER_STRUCTURE', 'INFANTRY', 'VEHICLE', 'AIRCRAFT'}
queue_rows = []
for p, oid in TARGETS:
    s = text(p); a, b = span(s, oid); body = s[a:b]
    tags = re.findall(r'<ProductionUpdate\b[^>]*>', body)
    types = [qtype(t) for t in tags]
    assert types.count('UPGRADE') == 1 and UNIT_TYPES & set(types) and 'INVALID' not in types, (oid, types)
    old = next(t for t in tags if qtype(t) == 'UPGRADE')
    new = old.replace(' Type="UPGRADE"', ' Type="INVALID"'); assert new != old
    assert body.count(old) == 1, oid
    put(p, s[:a] + body.replace(old, new) + s[b:])
    qid = re.search(r'\bid="([^"]*)"', old).group(1)
    queue_rows.append({'object': oid, 'file': str(Path(p).relative_to(F)), 'queues_before': types,
                       'research_queue': qid, 'research_queue_type_after': 'INVALID'})
    log.append((oid, 'research queue %s: Type UPGRADE -> INVALID (first in the queue map; queues %s)' % (qid, types), 'P'))

# nothing these buildings make may have an untyped ProductionQueueType (it would now go into the research queue)
cmdsets = {}
for p, oid in TARGETS:
    s = text(p); a, b = span(s, oid); body = s[a:b]
    names = set(re.findall(r'\bCommandSet="([^"]+)"', body)) | set(re.findall(r'<CommandSet[^>]*>([^<]+)</', body))
    names |= set(re.findall(r'\bCommandSet="([^"]+)"', ' '.join(re.findall(r'<CommandSetUpgrade\b[^>]*>', body))))
    cmdsets[oid] = sorted(names)


def find_def(kind, ident):
    p = resolve('%s:%s' % (kind, ident))
    for q in ([p] if p else []) + [CRAWLER_AI, S / 'kw-generated/TechCoverageC37.xml', S / 'kw-generated/SubfactionAI.xml']:
        if q and q.exists():
            s = text(q); m = re.search(r'<%s id="%s"' % (kind, re.escape(ident)), s)
            if m: return s[m.start():s.index('</%s>' % kind, m.start()) if '</%s>' % kind in s[m.start():m.start() + 400000] else m.start() + 4000]
    return None


made = {}
for oid, sets in cmdsets.items():
    for cs in sets:
        d = find_def('LogicCommandSet', cs)
        if d is None: continue
        for cmd in re.findall(r'<Cmd>([^<]+)</Cmd>', d):
            c = find_def('LogicCommand', cmd)
            if not c or 'UNIT_BUILD' not in c and 'DOZER_CONSTRUCT' not in c and 'FOUNDATION_CONSTRUCT' not in c: continue
            m = re.search(r'<Object>([^<]+)</Object>', c) or re.search(r'\bObject="([^"]+)"', c)
            if not m: continue
            obj = m.group(1).split(':')[-1]; g = find_def('GameObject', obj)
            pqt = (re.search(r' ProductionQueueType="([^"]*)"', g[:6000]) or [None, 'INVALID'])[1] if g else 'not found'
            made.setdefault(oid, {})[obj] = pqt
bad = {o: {u: q for u, q in m.items() if q in ('INVALID', 'not found')} for o, m in made.items()}
bad = {o: m for o, m in bad.items() if m}
assert not bad, bad

# ---------------------------------------------------------------- (J) jump states where the stock draw has them
# C-38 appended the jump states after the draw's TRANSITION states, at the very end. The stock Zone Trooper draw (and TW
# B-08/B-09, whose fumes play) keeps them among the normal states, before the stunned/crush/move states. They move
# there, unchanged, in the stock order: Initiate, AboutToLand, Jumping, THROWN_PROJECTILE.
JUMP_CONDS = ('SPECIAL_WEAPON_ONE UNPACKING', 'ABOUT_TO_HIT', 'SPECIAL_WEAPON_ONE PACKING', 'THROWN_PROJECTILE')
for oid in ('FSC_GDIZoneLancer', 'FSC_GDIZoneEnforcer'):
    p = resolve('GameObject:' + oid); s = text(p); a, b = span(s, oid); body = s[a:b]
    d0 = body.index('<ScriptedModelDraw '); d1 = body.index('</ScriptedModelDraw>', d0); draw = body[d0:d1]
    blocks = {}
    for cond in JUMP_CONDS:
        m = list(re.finditer(r'\n[ \t]*<AnimationState [^>]*ConditionsYes="%s"[^>]*>.*?</AnimationState>' % cond, draw, re.S))
        if not m: continue
        assert len(m) == 1, (oid, cond); blocks[cond] = m[0].group(0)
    assert set(blocks) >= {'SPECIAL_WEAPON_ONE UNPACKING', 'SPECIAL_WEAPON_ONE PACKING', 'THROWN_PROJECTILE'}, (oid, list(blocks))
    first_trans = draw.index('ParseCondStateType="PARSE_TRANSITION"')
    assert all(draw.index(x) > first_trans for x in blocks.values()), oid  # the C-38 position, after the transitions
    for x in blocks.values(): draw = draw.replace(x, '', 1)
    k = draw.index('StateName="STATE_stunned_flailing"'); at = draw.rfind('\n', 0, draw.rfind('<AnimationState', 0, k))
    moved = ''.join(blocks[c] for c in JUMP_CONDS if c in blocks)
    draw = draw[:at] + moved + draw[at:]
    body = body[:d0] + draw + body[d1:]
    put(p, s[:a] + body + s[b:])
    log.append((oid, 'jump draw states moved before STATE_stunned_flailing, stock order (%s)' % ', '.join(c for c in JUMP_CONDS if c in blocks), 'J'))

# whole-flight emission: TW B-10's override of the stock templates, same ids, compiled by KW from recovered-native
FX = B / 'recovered-native/FXParticleSystemTemplate'
TRAIL, THRUST = ('GDIZTJumpTrailFire', 'GDIZTJumpTrailSmoke'), ('GDIZTFireDust', 'GDIZTFireDist', 'GDIZTFireFire')
TRAIL_LIFE = THRUST_LIFE = 270; THRUST_BURST_DELAY = 8
fx_rows = []
for i in TRAIL + THRUST:
    p = FX / (i + '.xml'); s = text(p)
    old_life = re.search(r'SystemLifetime="(\d+)"', s).group(1)
    assert old_life == ('45' if i in TRAIL else '1'), (i, old_life)
    n = re.sub(r'SystemLifetime="\d+"', 'SystemLifetime="%d"' % (TRAIL_LIFE if i in TRAIL else THRUST_LIFE), s, count=1)
    if i in THRUST:
        n, k = re.subn(r'(<BurstDelay\s+Type=")CONSTANT("\s+Low=")0("\s+High=")0(")', r'\g<1>CONSTANT\g<2>%d\g<3>%d\g<4>' % (THRUST_BURST_DELAY, THRUST_BURST_DELAY), n)
        assert k == 1, (i, 'BurstDelay')
    put(p, n); fx_rows.append({'template': i, 'SystemLifetime': [old_life, str(TRAIL_LIFE if i in TRAIL else THRUST_LIFE)],
                               'BurstDelay': ['0', str(THRUST_BURST_DELAY)] if i in THRUST else 'unchanged'})
    log.append((i, 'SystemLifetime %s -> %d%s' % (old_life, TRAIL_LIFE if i in TRAIL else THRUST_LIFE, ', BurstDelay 0 -> 8' if i in THRUST else ''), 'J'))

# ---------------------------------------------------------------- records for the parity validator
def flat(e, p=''):
    out = {p + '@' + k: v for k, v in e.attrib.items()}; out[p + '#'] = (e.text or '').strip(); seen = collections.Counter()
    for c in e:
        tag = c.tag.split('}')[-1]; j = seen[tag]; seen[tag] += 1; out.update(flat(c, p + '/' + tag + '[' + str(j) + ']'))
    return out


by_path = collections.defaultdict(list)
for key, r in INDEX.items():
    if key.split(':', 1)[0] == 'GameObject':
        rel = r['file'].replace('/', chr(92))
        if rel in CONV: by_path[(B / CONV[rel]).resolve()].append((key, rel))
approved = []
for p, (o, n) in edits.items():
    for key, rel in by_path.get(p.resolve(), []):
        ident = key.split(':', 1)[1]
        if (B / 'ai-baseline' / p.name).exists(): continue  # the parity check reads the pre-AI snapshot for these
        gt = lambda s: next((e for e in E.fromstring(s.encode('utf-8')) if e.get('id') == ident), None)
        oe, ne = gt(o), gt(n)
        if oe is None or ne is None: continue
        fo, fn = flat(oe), flat(ne)
        before = B / 'ai-baseline' / Path(rel).name
        before = before if before.exists() else B / rel
        gold = flat(next(e for e in E.parse(before).getroot() if e.get('id') == ident))
        for path in sorted(fo.keys() | fn.keys()):
            if fo.get(path) != fn.get(path) and gold.get(path) != fn.get(path):
                approved.append({'asset': key, 'path': path, 'before': gold.get(path), 'after': fn.get(path)})

sha = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest()
for p, (o, n) in edits.items(): E.fromstring(n.encode('utf-8'))
print(('Writing' if WRITE else 'Dry run:'), len(edits), 'files;', len(approved), 'approved fields;', len(log), 'edits')
for row in log: print(' ', row[2], row[0], '-', row[1])
print('made by the target buildings (ProductionQueueType):', json.dumps(made)[:3000])
if WRITE:
    for p, (o, n) in edits.items(): p.write_bytes(re.sub(r'\r?\n', '\r\n', n).encode('utf-8'))
    (F / 'reports/c39-authoring.json').write_text(json.dumps({'tool': 'tools/author_c39.py', 'files': [
        {'file': str(p.relative_to(F)), 'before_sha256': sha(o), 'after_sha256': sha(n)} for p, (o, n) in edits.items()],
        'edits': [{'object': a, 'edit': b, 'item': c} for a, b, c in log], 'research_queues': queue_rows,
        'made_by_target_buildings': made, 'command_sets_checked': cmdsets, 'jump_fx_templates': fx_rows}, indent=1))
    (F / 'reports/c39-approved-fields.json').write_text(json.dumps({'purpose': 'C-39: research queue Type INVALID on buildings that also train units (docs/RESEARCH_OVERLAY.md)', 'fields': approved}, indent=1))
