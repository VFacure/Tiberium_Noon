"""C-38 (KW 0.1.5): Zone Lancer / Zone Enforcer Jump Jets usable, and jump-jet fumes on both.

    python tools/author_c38.py            (dry run: checks every anchor, writes nothing)
    python tools/author_c38.py --write    (applies the edits once; asserts the old text first)

Why (docs/JUMP_JET_FUMES.md): C-37 gave both squads the Zone Trooper's jump-jet modules but put only
Command_ZoneTrooperSquadFireJumpJets in their command sets. That command is the *chained* half of the ability: KW has no
button template for it, so nothing appeared on the command bar. The clickable button is
Command_ZoneTrooperSquadGetToJumpJetRange (KW's ButtonJumpJets), which chains into the fire command, exactly as the stock
GDIZoneTrooperSquadCommandSet does: [CallForTransport, GetToJumpJetRange, FireJumpJets, AttackMove, Stop]. TW's B-08 puts
both buttons after CallForTransport; this does the same.

The members also lacked jump draw states (TW B-08 added them; KW C-37 did not), so they had no jump pose and no exhaust.
They get the Zone Trooper's states, using each model's own airborne animation (FLYA; the Enforcer also its JMP3 landing),
with the stock Zone Trooper particle systems on bones that exist in their skeletons:
  launch  GDIZTJumpStartDist + GDIZTJumpStartFire   on the jet bone (Lancer T_BACKPACK, Enforcer FXJUMPJET01)
  jump    GDIZTFireDust + GDIZTFireDist + GDIZTFireFire on the jet bone, GDIZTJumpTrailFire + GDIZTJumpTrailSmoke on B_SPINE2
  flight  (THROWN_PROJECTILE, as the Zone Trooper) GDIZTJumpTrailFire + GDIZTJumpTrailSmoke on B_SPINE2
The states are appended after the draw's last AnimationState, so no existing state moves.
Writes reports/c38-authoring.json, reports/c38-approved-fields.json, reports/command-queue-overrides-c38.json.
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


def replace(p, old, new):
    s = text(p); assert s.count(old) == 1, (str(p), s.count(old), old[:200]); put(p, s.replace(old, new))


def span(s, oid):
    m = re.search(r'<GameObject id="%s"' % re.escape(oid), s); assert m, oid
    return m.start(), s.index('</GameObject>', m.start()) + len('</GameObject>')


# ---------------------------------------------------------------- (J1) the clickable Jump Jet button
OLD = '    <Cmd>Command_GDICallForTransportInfantry</Cmd>\n    <Cmd>Command_Stop</Cmd>\n    <Cmd>Command_AttackMove</Cmd>\n    <Cmd>Command_ZoneTrooperSquadFireJumpJets</Cmd>\n'
NEW = ('    <Cmd>Command_GDICallForTransportInfantry</Cmd>\n    <Cmd>Command_ZoneTrooperSquadGetToJumpJetRange</Cmd>\n'
       '    <Cmd>Command_ZoneTrooperSquadFireJumpJets</Cmd>\n    <Cmd>Command_Stop</Cmd>\n    <Cmd>Command_AttackMove</Cmd>\n')
LCS = resolve('LogicCommandSet:FSC_GDIZoneLancerSquadCommandSet')
replace(LCS, OLD.replace('\n', '\r\n') if '\r\n' in LCS.read_text(encoding='utf-8') else OLD, NEW)
log.append(('FSC_GDIZoneLancerSquadCommandSet', 'jump buttons in stock order', 'J'))
GEN = S / 'kw-generated/TechCoverageC37.xml'  # holds the C-37 Enforcer command set
g = text(GEN); nl = '\r\n' if '\r\n' in g else '\n'
replace(GEN, OLD.replace('\n', nl), NEW.replace('\n', nl))
log.append(('FSC_C37_GDIZoneEnforcerSquadCommandSet', 'jump buttons in stock order', 'J'))

# ---------------------------------------------------------------- (J2) jump states with fumes on the members
zt = resolve('GameObject:GDIZoneTrooper').read_text(encoding='utf-8')


def zt_state(name):
    m = re.search(r'\n( *)<AnimationState [^>]*StateName="%s".*?</AnimationState>' % name, zt, re.S); assert m, name
    return m.group(0).lstrip('\n')


def particles(xml_state, jet_bone):
    """Keep the Zone Trooper's ParticleSysBone lines, moved onto bones this skeleton has."""
    out = []
    for line in re.findall(r'<ParticleSysBone [^>]*/>', xml_state):
        line = line.replace('BoneName="Main_Thrstr_R"', 'BoneName="%s"' % jet_bone).replace('BoneName="Main_Thrstr_L"', 'BoneName="%s"' % jet_bone)
        line = line.replace('BoneName="ZT_SPINE2"', 'BoneName="B_SPINE2"')
        if line not in out: out.append(line)  # the two thrusters collapse onto one bone
    return out


def state(cond, name, anim, mode, ps, ind):
    head = ('<AnimationState ParseCondStateType="PARSE_NORMAL" ConditionsYes="%s"%s EnteringStateFX="" FrameForPristineBonePositions="0" '
            'ShareAnimation="False" AllowRepeatInRandomPick="False" SimilarRestart="False">' % (cond, ' StateName="%s"' % name if name else ''))
    an = ('<Animation AnimationName="%s" AnimationMode="%s" Distance="0" AnimationBlendTime="5" AnimationSpeedFactorMin="1" AnimationSpeedFactorMax="1" '
          'WeaponTimingOrdering="PRIMARY_WEAPON" WeaponTimingSlotID="1" AnimationPriority="1" FadeBeginFrame="-1" FadeEndFrame="-1" '
          'AnimationMustCompleteBlend="False" UseWeaponTiming="False" FadingIn="False" />' % (anim, mode))
    return ind + head + '\n' + ''.join(ind + '  ' + x + '\n' for x in [an] + ps) + ind + '</AnimationState>\n'


START, JUMP, FLY = zt_state('State_JumpJetInitiate'), zt_state('State_JumpJetJumping'), None
m = re.search(r'\n *<AnimationState [^>]*ConditionsYes="THROWN_PROJECTILE".*?</AnimationState>', zt, re.S); assert m; FLY = m.group(0)
for need in ('GDIZTJumpStartFire', 'GDIZTJumpStartDist'): assert need in START, need
for need in ('GDIZTFireFire', 'GDIZTFireDist', 'GDIZTFireDust', 'GDIZTJumpTrailFire', 'GDIZTJumpTrailSmoke'): assert need in JUMP, need
assert 'GDIZTJumpTrailFire' in FLY and 'GDIZTJumpTrailSmoke' in FLY

for oid, fly, land, jet in (('FSC_GDIZoneLancer', 'FSC_GUS_INFANTRYT_FLYA', None, 'T_BACKPACK'),
                            ('FSC_GDIZoneEnforcer', 'FSC_GUS_INFANTRYS_FLYA', 'FSC_GUS_INFANTRYS_JMP3', 'FXJUMPJET01')):
    p = resolve('GameObject:' + oid); s = text(p); a, b = span(s, oid); body = s[a:b]
    assert 'State_JumpJet' not in body and 'THROWN_PROJECTILE' not in body, oid
    d0 = body.index('<ScriptedModelDraw '); d1 = body.index('</ScriptedModelDraw>', d0)
    last = body.rfind('</AnimationState>', d0, d1); assert last > 0, oid
    ins = body.index('\n', last) + 1
    ind = re.search(r'\n( *)<AnimationState ', body[d0:d1]).group(1)
    st = (state('SPECIAL_WEAPON_ONE UNPACKING', 'State_JumpJetInitiate', fly, 'ONCE', particles(START, jet), ind)
          + state('SPECIAL_WEAPON_ONE PACKING', 'State_JumpJetJumping', fly, 'LOOP', particles(JUMP, jet), ind)
          + state('THROWN_PROJECTILE', None, fly, 'LOOP', particles(FLY, jet), ind))
    if land: st += state('ABOUT_TO_HIT', 'State_AboutToLand', land, 'ONCE', [], ind)
    body = body[:ins] + st + body[ins:]
    put(p, s[:a] + body + s[b:]); log.append((oid, 'jump draw states + fumes (%s, %s, jet bone %s)' % (fly, land or 'no landing anim', jet), 'J'))

# ---------------------------------------------------------------- records for the parity and queue validators
def flat(e, p=''):
    out = {p + '@' + k: v for k, v in e.attrib.items()}; out[p + '#'] = (e.text or '').strip(); seen = collections.Counter()
    for c in e:
        tag = c.tag.split('}')[-1]; j = seen[tag]; seen[tag] += 1; out.update(flat(c, p + '/' + tag + '[' + str(j) + ']'))
    return out


TYPES = {'GameObject', 'LogicCommandSet'}
by_path = collections.defaultdict(list)
for key, r in INDEX.items():
    if key.split(':', 1)[0] in TYPES:
        rel = r['file'].replace('/', chr(92))
        if rel in CONV: by_path[(B / CONV[rel]).resolve()].append((key, rel, True))
        elif key.startswith('LogicCommandSet:'): by_path[(B / rel).resolve()].append((key, rel, False))
approved = []; queues = []
for p, (o, n) in edits.items():
    if p == GEN:
        g_o = next(e for e in E.fromstring(o.encode('utf-8')) if e.get('id') == 'FSC_C37_GDIZoneEnforcerSquadCommandSet')
        g_n = next(e for e in E.fromstring(n.encode('utf-8')) if e.get('id') == 'FSC_C37_GDIZoneEnforcerSquadCommandSet')
        queues.append({'queue': 'FSC_C37_GDIZoneEnforcerSquadCommandSet', 'file': str(p.relative_to(F)), 'before_commands': [c.text for c in g_o],
                       'after_commands': [c.text for c in g_n], 'removed_commands': [], 'added_commands': ['Command_ZoneTrooperSquadGetToJumpJetRange'],
                       'note': 'generated by C-37 (not in the frozen TW queue reference); listed for the record'})
        continue
    for key, rel, converted in by_path.get(p.resolve(), []):
        ident = key.split(':', 1)[1]
        before_path = B / 'ai-baseline' / Path(rel).name
        before_path = before_path if before_path.exists() else B / rel
        snap = (B / 'ai-baseline' / p.name).exists()
        gt = lambda s: next((e for e in E.fromstring(s.encode('utf-8')) if e.get('id') == ident), None)
        oe, ne = gt(o), gt(n)
        if oe is None or ne is None: continue
        fo, fn = flat(oe), flat(ne)
        if fo == fn: continue
        if key.startswith('LogicCommandSet:'):
            queues.append({'queue': ident, 'file': str(p.relative_to(F)), 'before_commands': [c.text for c in oe], 'after_commands': [c.text for c in ne],
                           'removed_commands': sorted({c.text for c in oe} - {c.text for c in ne}), 'added_commands': sorted({c.text for c in ne} - {c.text for c in oe})})
            continue
        if snap or not converted: continue
        gold = flat(next(e for e in E.parse(before_path).getroot() if e.get('id') == ident))
        for path in sorted(fo.keys() | fn.keys()):
            if fo.get(path) != fn.get(path) and gold.get(path) != fn.get(path):
                approved.append({'asset': key, 'path': path, 'before': gold.get(path), 'after': fn.get(path)})

sha = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest()
for p, (o, n) in edits.items(): E.fromstring(n.encode('utf-8'))
print(('Writing' if WRITE else 'Dry run:'), len(edits), 'files;', len(approved), 'approved fields;', len(queues), 'queues;', len(log), 'edits')
print(collections.Counter(a['asset'] for a in approved))
for q in queues: print(' ', q['queue'], q['after_commands'])
if WRITE:
    for p, (o, n) in edits.items(): p.write_bytes(re.sub(r'\r?\n', '\r\n', n).encode('utf-8'))
    (F / 'reports/c38-authoring.json').write_text(json.dumps({'tool': 'tools/author_c38.py', 'files': [
        {'file': str(p.relative_to(F)), 'before_sha256': sha(o), 'after_sha256': sha(n)} for p, (o, n) in edits.items()],
        'edits': [{'object': a, 'edit': b, 'item': c} for a, b, c in log]}, indent=1))
    (F / 'reports/c38-approved-fields.json').write_text(json.dumps({'purpose': 'C-38: Zone Lancer/Enforcer jump draw states and fumes (docs/JUMP_JET_FUMES.md)', 'fields': approved}, indent=1))
    (F / 'reports/command-queue-overrides-c38.json').write_text(json.dumps({'purpose': 'C-38: the clickable Jump Jet button (Command_ZoneTrooperSquadGetToJumpJetRange) on the Zone Lancer and Zone Enforcer squads, stock Zone Trooper order. Chained after command-queue-overrides-c37.json by the queue validators.', 'overrides': queues}, indent=1))
