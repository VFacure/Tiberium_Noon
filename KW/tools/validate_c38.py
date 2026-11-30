"""C-38 validator: decompile-and-diff compile-noon-007 against compile-noon-006; only the intended assets change.

    python tools/validate_c38.py <previous.big> <new.big>

Checks (named results in reports/c38-validation.json):
  stream   every changed gameplay-stream asset is a C-38 asset: the Zone Lancer and Zone Enforcer members (draw states)
           and their two squad command sets. Nothing added or removed; all others byte-identical.
  queues   the compiled Lancer and Enforcer squad command sets equal reports/command-queue-overrides-c38.json, i.e. the
           stock Zone Trooper buttons in the stock order.
  draws    the compiled member objects reference the Zone Trooper jump particle systems and the FLYA (and JMP3) animations;
           the previous build's did not.
  atlas    the command-button atlas (aptui/standardcommandbutton) has no pixel less opaque than stock KW 1.2 (the timer
           overlay cell is back); the movie code and geometry are byte-identical to the previous build; the other aptui
           families are byte-identical.
  entries  the BIG entries that differ are the gameplay stream (+ low-detail alias), the CSF (version label only), the
           command-button movie, re-linked mission files, the string-hash table, and byte-identical renamed cdata files.
"""
import sys, json, struct, tempfile, glob, io
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; sys.path.insert(0, str(F / 'tools'))
from archive_utils import catalog
from stream_io import load
from build_kw_localization import parse_csf
from manifest import read_manifest
from refpack import prefix
import numpy as np
from PIL import Image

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

C38 = {'GameObject:FSC_GDIZoneLancer', 'GameObject:FSC_GDIZoneEnforcer',
       'LogicCommandSet:FSC_GDIZoneLancerSquadCommandSet', 'LogicCommandSet:FSC_C37_GDIZoneEnforcerSquadCommandSet'}
changed = sorted(n for n in old.keys() & new.keys() if any(old[n][k] != new[n][k] for k in ('bin', 'imp', 'relo')) or old[n]['references'] != new[n]['references'])
added = sorted(new.keys() - old.keys()); removed = sorted(old.keys() - new.keys())
res['stream'] = {'passed': set(changed) == C38 and not added and not removed, 'changed': changed, 'added': added, 'removed': removed,
                 'unexpected': sorted(set(changed) - C38), 'not_changed': sorted(C38 - set(changed)), 'equal': len(old.keys() & new.keys()) - len(changed)}


def queue(name):
    a = new['LogicCommandSet:' + name]; n, p = struct.unpack_from('<II', a['bin'], 4)
    return [names[tuple(a['references'][struct.unpack_from('<I', a['bin'], p + 4 * i)[0]])].split(':', 1)[1] for i in range(n)]


STOCK = ['Command_GDICallForTransportInfantry', 'Command_ZoneTrooperSquadGetToJumpJetRange', 'Command_ZoneTrooperSquadFireJumpJets', 'Command_Stop', 'Command_AttackMove']
ov = json.loads((F / 'reports/command-queue-overrides-c38.json').read_text())['overrides']
got = {r['queue']: queue(r['queue']) for r in ov}
res['queues'] = {'passed': all(got[r['queue']] == r['after_commands'] == STOCK for r in ov) and len(ov) == 2, 'compiled': got}


def refnames(a): return {names.get(tuple(r), '') for r in a['references']}


want = {'FXParticleSystemTemplate:GDIZTJumpTrailFire', 'FXParticleSystemTemplate:GDIZTJumpTrailSmoke', 'FXParticleSystemTemplate:GDIZTFireFire',
        'FXParticleSystemTemplate:GDIZTJumpStartFire'}
draws = {}
for o, anims in (('FSC_GDIZoneLancer', ['FSC_GUS_INFANTRYT_FLYA']), ('FSC_GDIZoneEnforcer', ['FSC_GUS_INFANTRYS_FLYA', 'FSC_GUS_INFANTRYS_JMP3'])):
    nr, orf = refnames(new['GameObject:' + o]), refnames(old['GameObject:' + o])
    b = new['GameObject:' + o]['bin']
    draws[o] = {'particles_now': sorted(x for x in nr if x in want), 'particles_before': sorted(x for x in orf if x in want),
                'state_names_in_payload': all(s.encode() in b for s in ('State_JumpJetInitiate', 'State_JumpJetJumping')),
                'animations_referenced': sorted(x for x in nr if any(a in x for a in anims))}
    draws[o]['ok'] = set(draws[o]['particles_now']) == want and not draws[o]['particles_before'] and draws[o]['state_names_in_payload'] and len(draws[o]['animations_referenced']) >= len(anims)
res['draws'] = {'passed': all(v['ok'] for v in draws.values()), **draws}

# atlas against stock KW 1.2
game = Path(glob.glob('D:/SteamLibrary/steamapps/common/*Kane*Wrath')[0]); apt = game / 'Core/1.0/Apt.big'
acat = {r['name'].replace('\\', '/'): r for r in catalog(apt)}


def tex(cat, big, fam):
    tmp = Path(tempfile.mkdtemp())
    for ext in ('manifest', 'bin', 'imp', 'relo'):
        raw = body(cat, big, 'data/aptui/%s.%s' % (fam, ext))
        if len(raw) > 5 and raw[1] == 0xFB and raw[0] in (0x10, 0x90): raw = prefix(raw, int.from_bytes(raw[2:2 + (4 if raw[0] & 128 else 3)], 'big'))
        (tmp / (fam + '.' + ext)).write_bytes(raw)
    _, aa = load(tmp / (fam + '.manifest'))
    return {a['name']: a for a in aa}


fam = 'standardcommandbutton'
st, o7, n7 = tex(acat, apt, fam), tex(oc, old_big, fam), tex(nc, new_big, fam)
img = lambda a: np.asarray(Image.open(io.BytesIO(a['bin'][a['bin'].find(b'DDS '):])).convert('RGBA')).astype(int)
T = 'Texture:apt_StandardCommandButton_1'
lost_new = int(((img(st[T])[..., 3] - img(n7[T])[..., 3]) > 60).sum()); lost_old = int(((img(st[T])[..., 3] - img(o7[T])[..., 3]) > 60).sum())
cell = lambda a: float(img(a)[0:64, 0:64, 3].mean())
code_same = all(o7[k]['bin'] == n7[k]['bin'] for k in o7 if not k.startswith('Texture:')) and o7.keys() == n7.keys()
others = sorted({n.rsplit('/', 1)[1].split('.')[0] for n in nc if n.startswith('data/aptui/')} - {fam})
others_same = all(body(oc, old_big, n) == body(nc, new_big, n) for n in nc if n.startswith('data/aptui/') and fam not in n)
res['atlas'] = {'passed': lost_new == 0 and lost_old > 0 and code_same and others_same, 'pixels_less_opaque_than_stock_now': lost_new,
                'pixels_less_opaque_than_stock_before': lost_old, 'timer_cell_alpha_stock_before_now': [cell(st[T]), cell(o7[T]), cell(n7[T])],
                'movie_code_and_geometry_byte_identical': code_same, 'other_aptui_byte_identical': others_same, 'other_families': others}

ent_changed = sorted(n for n in oc.keys() & nc.keys() if oc[n]['size'] != nc[n]['size'] or body(oc, old_big, n) != body(nc, new_big, n))
ok_entry = lambda n: (n.startswith(('data/static_mod', 'data/static_l_mod', 'data/maps/', 'data/stringhashes.', 'data/aptui/' + fam + '.')) or n == 'cnc3.csf')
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
                  and d1['version:format2'][0][1].strip().endswith('0.1.5'),
                  'changed': ent_changed, 'unexplained_changed': bad, 'other_added_or_removed': other_ar, 'cdata_renamed': len(came),
                  'cdata_renamed_byte_identical': pairs_ok, 'csf_labels_changed': csf_diff, 'version_label': d1['version:format2'][0][1]}
res['passed'] = all(v['passed'] for v in res.values() if isinstance(v, dict))
(F / 'reports/c38-validation.json').write_text(json.dumps(res, indent=1))
for k, v in res.items():
    if isinstance(v, dict): print(f'{k:8s}', 'PASS' if v['passed'] else 'FAIL')
print('ALL PASS' if res['passed'] else 'FAILED'); sys.exit(0 if res['passed'] else 1)
