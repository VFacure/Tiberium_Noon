"""C-39 validator: decompile-and-diff compile-noon-009 against compile-noon-008; only the intended assets change.

    python tools/validate_c39.py <previous.big> <new.big>

Checks (named results in reports/c39-validation.json):
  research  every building with a research queue next to a unit/structure queue (Hand of Nod, its PVE copy, Secret Shrine,
            the six deployed crawlers, the six AI crawler copies, the four Black Hand / Marked of Kane aliases) changed by
            exactly one 32-bit field, from 5 (UPGRADE) to -1 (INVALID): the research queue's Type. Nothing else in them.
  jump      the Zone Lancer and Zone Enforcer reference the same particle systems and animations as before, and their jump
            states now come before STATE_stunned_flailing in the compiled draw (before: after it, at the end). The five
            jump particle templates changed in a few bytes each (lifetime 270; burst delay 8 on the three thruster ones).
  ai        the stream holds exactly 50 skirmish personalities: the five vanilla ids (1 Optimal ... 5 Overlord) for each of
            the ten sides; no Firestorm skirmish personality (10-21 ..._FS) is left; campaign personalities are unchanged.
  stream    every other changed / added / removed asset is one of the above or an opening move of a removed personality.
  entries   only the gameplay stream, its low-detail alias, the CSF (version label only), re-linked mission files, the
            string-hash table and byte-identical renamed cdata files differ.
"""
import sys, json, struct, tempfile, re
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; sys.path.insert(0, str(F / 'tools'))
from archive_utils import catalog
from stream_io import load
from build_kw_localization import parse_csf
from manifest import read_manifest

old_big, new_big = Path(sys.argv[1]), Path(sys.argv[2])


def body(cat, big, n):
    r = cat[n]
    with big.open('rb') as f: f.seek(r['offset']); return f.read(r['size'])


def stream(big, cat, base):
    tmp = Path(tempfile.mkdtemp())
    for ext in ('manifest', 'bin', 'imp', 'relo'): (tmp / (Path(base).name + '.' + ext)).write_bytes(body(cat, big, base + '.' + ext))
    h, aa = load(tmp / (Path(base).name + '.manifest'))
    return {a['name']: a for a in aa}


oc = {r['name'].replace('\\', '/'): r for r in catalog(old_big)}; nc = {r['name'].replace('\\', '/'): r for r in catalog(new_big)}
old = stream(old_big, oc, 'data/static_mod'); new = stream(new_big, nc, 'data/static_mod')
names = {}
for a in list(new.values()) + list(old.values()): names[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
for p in sorted((B / 'reference/KW').glob('*.manifest')):
    for a in read_manifest(p)[1]: names.setdefault((int(a['type_id'], 16), int(a['instance_id'], 16)), a['name'])
res = {}
changed = sorted(n for n in old.keys() & new.keys() if any(old[n][k] != new[n][k] for k in ('bin', 'imp', 'relo')) or old[n]['references'] != new[n]['references'])
added = sorted(new.keys() - old.keys()); removed = sorted(old.keys() - new.keys())

# ---------------------------------------------------------------- research
P = ['NODHandOfNOD', 'NODHandOfNODPVEGameMode', 'NODSecretShrine', 'BlackHandHandOfNOD', 'MarkedOfKaneHandOfNOD',
     'BlackHandSecretShrine', 'MarkedOfKaneSecretShrine']
for c in ('GDIDefensiveCrawler_Deployed', 'GDIOffensiveCrawler_Deployed', 'GDISupportCrawler_StructureAircraft',
          'NODDefensiveCrawler_Deployed', 'NODOffensiveCrawler_Deployed', 'NODSupportCrawler_StructureAircraft'):
    P += ['FSC_' + c, 'FR_AI_FSC_' + c]
P = ['GameObject:' + x for x in P]
research = {}
for n in P:
    if n not in old or n not in new: research[n] = {'ok': False, 'why': 'missing'}; continue
    a, b = old[n]['bin'], new[n]['bin']
    diff = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]
    ok = len(a) == len(b) and old[n]['imp'] == new[n]['imp'] and old[n]['relo'] == new[n]['relo'] and old[n]['references'] == new[n]['references']
    field = None
    if ok and diff and diff[-1] - diff[0] < 4:
        at = diff[0] - diff[0] % 4
        o_v, n_v = struct.unpack_from('<i', a, at)[0], struct.unpack_from('<i', b, at)[0]
        field = {'offset': at, 'before': o_v, 'after': n_v}
        ok = o_v == 5 and n_v == -1
    else: ok = False
    research[n] = {'ok': ok, 'bytes_differing': len(diff), 'field': field}
res['research'] = {'passed': all(v['ok'] for v in research.values()), **research}

# ---------------------------------------------------------------- jump
def refnames(a): return sorted({names.get(tuple(r), '') for r in a['references']})


jump = {}
for o in ('FSC_GDIZoneLancer', 'FSC_GDIZoneEnforcer'):
    a, b = old['GameObject:' + o], new['GameObject:' + o]
    pos = lambda x, s: x['bin'].rfind(s.encode())  # the draw's own state names are the last occurrence (an earlier table repeats some)
    jump[o] = {'same_references': refnames(a) == refnames(b), 'same_size': len(a['bin']) == len(b['bin']),
               'jump_state_before_stunned_now': pos(b, 'State_JumpJetInitiate') < pos(b, 'STATE_stunned_flailing') and pos(b, 'State_JumpJetJumping') < pos(b, 'TRANS_IdleToSelected'),
               'jump_state_after_transitions_before': pos(a, 'State_JumpJetInitiate') > pos(a, 'TRANS_IdleToSelected')}
    jump[o]['ok'] = all(jump[o].values())
FX = ['FXParticleSystemTemplate:' + x for x in ('GDIZTJumpTrailFire', 'GDIZTJumpTrailSmoke', 'GDIZTFireDust', 'GDIZTFireDist', 'GDIZTFireFire')]
for n in FX:
    a, b = old[n]['bin'], new[n]['bin']
    diff = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]
    words = sorted({i - i % 4 for i in diff})
    vals = [(struct.unpack_from('<I', a, w)[0], struct.unpack_from('<I', b, w)[0], round(struct.unpack_from('<f', b, w)[0], 3)) for w in words]
    has = lambda v: any(x[1] == v or x[2] == float(v) for x in vals)
    thrust = 'Trail' not in n
    jump[n] = {'bytes_differing': len(diff), 'words': [{'offset': w, 'before': hex(x[0]), 'after': hex(x[1])} for w, x in zip(words, vals)],
               'ok': len(a) == len(b) and 0 < len(words) <= (3 if thrust else 1) and has(270) and has(8) == thrust}
res['jump'] = {'passed': all(v['ok'] for v in jump.values()), **jump}

# ---------------------------------------------------------------- ai
SIDES = ['GDI', 'NOD', 'Alien', 'Random', 'SteelTalons', 'ZOCOM', 'BlackHand', 'MarkedOfKane', 'Reaper17', 'Traveler59']
ARCH = ['Optimal', 'Offensive', 'Defensive', 'Guerilla', 'Overlord']
want = {'AIPersonalityDefinition:%d%s%s' % (i + 1, s, a) for s in SIDES for i, a in enumerate(ARCH)}
fs = re.compile(r'^AIPersonalityDefinition:(1[0-9]|2[01])(GDI|NOD|Alien|Random)\w*_FS(_\w+)?$')
pers_new = {n for n in new if n.startswith('AIPersonalityDefinition:')}
pers_old = {n for n in old if n.startswith('AIPersonalityDefinition:')}
camp_old = {n for n in pers_old if not fs.match(n)}
res['ai'] = {'passed': want <= pers_new and not any(fs.match(n) for n in pers_new) and camp_old <= pers_new
             and all(new[n]['bin'] == old[n]['bin'] for n in camp_old if n not in want),
             'vanilla_in_new_stream': len(want & pers_new), 'firestorm_removed': len([n for n in pers_old if fs.match(n)]),
             'firestorm_left': sorted(n for n in pers_new if fs.match(n)), 'campaign_unchanged': len(camp_old - want)}

# ---------------------------------------------------------------- stream
expected = set(P) | {'GameObject:FSC_GDIZoneLancer', 'GameObject:FSC_GDIZoneEnforcer'} | set(FX)
moves_old = {n for n in old if n.startswith('SkirmishOpeningMove:')}
unexpected_changed = [n for n in changed if n not in expected and not n.startswith(('SkirmishOpeningMove:', 'AIPersonalityDefinition:'))]
unexpected_added = [n for n in added if n not in want]
unexpected_removed = [n for n in removed if not fs.match(n) and not n.startswith('SkirmishOpeningMove:')]
res['stream'] = {'passed': not unexpected_changed and not unexpected_added and not unexpected_removed and expected <= set(changed),
                 'changed': len(changed), 'added': len(added), 'removed': len(removed), 'equal': len(old.keys() & new.keys()) - len(changed),
                 'unexpected_changed': unexpected_changed, 'unexpected_added': unexpected_added, 'unexpected_removed': unexpected_removed,
                 'opening_moves_removed': sorted(n for n in removed if n.startswith('SkirmishOpeningMove:')),
                 'opening_moves_changed': sorted(n for n in changed if n.startswith('SkirmishOpeningMove:')),
                 'not_changed': sorted(expected - set(changed))}

# ---------------------------------------------------------------- entries
ent_changed = sorted(n for n in oc.keys() & nc.keys() if oc[n]['size'] != nc[n]['size'] or body(oc, old_big, n) != body(nc, new_big, n))
ok_entry = lambda n: n.startswith(('data/static_mod', 'data/static_l_mod', 'data/maps/', 'data/stringhashes.')) or n == 'cnc3.csf'
_, l0 = parse_csf(body(oc, old_big, 'cnc3.csf')); _, l1 = parse_csf(body(nc, new_big, 'cnc3.csf'))
d0 = {k.lower(): v for k, v in l0}; d1 = {k.lower(): v for k, v in l1}
csf_diff = sorted(k for k in set(d0) | set(d1) if d0.get(k) != d1.get(k))
ckey = lambda n: '.'.join(n.rsplit('/', 1)[-1].split('.')[:3])
gone_c = {ckey(n): n for n in oc.keys() - nc.keys() if n.endswith('.cdata')}
came = [n for n in nc.keys() - oc.keys() if n.endswith('.cdata')]
pairs_ok = sum(1 for n in came if ckey(n) in gone_c and body(nc, new_big, n) == body(oc, old_big, gone_c[ckey(n)]))
other_ar = sorted(n for n in nc.keys() ^ oc.keys() if not n.endswith('.cdata'))
bad = [n for n in ent_changed if not ok_entry(n)]
res['entries'] = {'passed': not bad and not other_ar and pairs_ok == len(gone_c) == len(came) and csf_diff == ['version:format2']
                  and d1['version:format2'][0][1].strip().endswith('0.1.7'),
                  'changed': ent_changed, 'unexplained_changed': bad, 'other_added_or_removed': other_ar, 'cdata_renamed': len(came),
                  'cdata_renamed_byte_identical': pairs_ok, 'csf_labels_changed': csf_diff, 'version_label': d1['version:format2'][0][1]}
res['passed'] = all(v['passed'] for v in res.values() if isinstance(v, dict))
(F / 'reports/c39-validation.json').write_text(json.dumps(res, indent=1))
for k, v in res.items():
    if isinstance(v, dict): print(f'{k:9s}', 'PASS' if v['passed'] else 'FAIL')
print('ALL PASS' if res['passed'] else 'FAILED'); sys.exit(0 if res['passed'] else 1)
