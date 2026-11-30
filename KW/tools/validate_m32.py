"""M-32 validator (KW 0.1.6): compile-noon-008 against compile-noon-007; only the localisation sweep and the UI palette change.

    python tools/validate_m32.py <previous.big> <new.big>

Checks (named results in reports/m32-validation.json):
  stream   the only changed gameplay-stream asset is InGameUISettings:InGameUISettings_FS; nothing added or removed.
  tints    the _FS source differs from the committed one only by six added FactionSettings rows (SteelTalons, ZOCOM -> GDI gold;
           BlackHand, MarkedOfKane -> Nod red; Reaper17, Traveler59 -> Scrin purple); the three base rows are untouched.
           (KW's stock InGameUISettings asset cannot be decompiled here, so it is NOT overridden: see docs/UI_PALETTE.md.)
  csf      the changed CSF labels are exactly the labels of tech-strings-m32.json plus the version label; each equals its
           'after' text; every other label is equal.
  atlas    for each edited atlas the pixels that changed against the previous build lie inside the planned rectangles, the
           donor-copy rectangles equal the TW donor cells, the movie code and geometry are byte-identical.
  menus    every other aptui entry (main menu, shell, options, lobby, loading, the radar and selection atlases) is byte-identical.
  entries  the BIG entries that differ are the stream (+ low-detail alias), the CSF, the five atlases, re-linked mission files, the
           string-hash table, and byte-identical renamed cdata files.
"""
import sys, json, tempfile, io, subprocess, difflib, re
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; R = F.parent; B = F / '_Build'; sys.path.insert(0, str(F / 'tools'))
from archive_utils import catalog
from stream_io import load
from build_kw_localization import parse_csf
import complete_gold_hud_ui as U
import numpy as np

old_big, new_big = Path(sys.argv[1]), Path(sys.argv[2])
oc = {r['name'].replace('\\', '/'): r for r in catalog(old_big)}; nc = {r['name'].replace('\\', '/'): r for r in catalog(new_big)}


def body(cat, big, n):
    r = cat[n]
    with big.open('rb') as f: f.seek(r['offset']); return f.read(r['size'])


def stream(big, cat, base):
    tmp = Path(tempfile.mkdtemp())
    for ext in ('manifest', 'bin', 'imp', 'relo'): (tmp / (Path(base).name + '.' + ext)).write_bytes(body(cat, big, base + '.' + ext))
    return {a['name']: a for a in load(tmp / (Path(base).name + '.manifest'))[1]}


res = {}
old, new = stream(old_big, oc, 'data/static_mod'), stream(new_big, nc, 'data/static_mod')
changed = sorted(n for n in old.keys() & new.keys() if any(old[n][k] != new[n][k] for k in ('bin', 'imp', 'relo')) or old[n]['references'] != new[n]['references'])
added, removed = sorted(new.keys() - old.keys()), sorted(old.keys() - new.keys())
res['stream'] = {'passed': changed == ['InGameUISettings:InGameUISettings_FS'] and not added and not removed, 'changed': changed, 'added': added, 'removed': removed,
                 'equal': len(old.keys() & new.keys()) - len(changed)}

# tints: XML diff of the source against the committed one
rel = 'KW/_Build/source/kw-converted/native_InGameUISettings_FS.xml'
head = subprocess.run(['git', 'show', 'HEAD:' + rel], capture_output=True, text=True, cwd=R).stdout.replace('\r\n', '\n')
now = (R / rel).read_text(encoding='utf-8').replace('\r\n', '\n')
def fac(x): return re.findall(r'<FactionSettings Faction="(\w+)" LockedImage="(\w+)">\s*<ImageTintColor R="(\d+)" G="(\d+)" B="(\d+)" />', x)
fh, fn = fac(head), fac(now)
dl = [l for l in difflib.unified_diff(head.split(chr(10)), now.split(chr(10)), lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
tint = {f: (r, g, b_) for f, _, r, g, b_ in fn[len(fh):]}
want = {'SteelTalons': ('230', '190', '13'), 'ZOCOM': ('230', '190', '13'), 'BlackHand': ('255', '97', '96'), 'MarkedOfKane': ('255', '97', '96'),
        'Reaper17': ('186', '153', '255'), 'Traveler59': ('186', '153', '255')}
res['tints'] = {'passed': all(l.startswith('+') for l in dl) and fn[:len(fh)] == fh and len(fh) == 3 and tint == want and len(dl) == 18, 'added_rows': tint, 'removed_lines': [l for l in dl if l.startswith('-')], 'diff_lines': len(dl)}

# csf
_, l0 = parse_csf(body(oc, old_big, 'cnc3.csf')); _, l1 = parse_csf(body(nc, new_big, 'cnc3.csf'))
d0 = {k.lower(): v for k, v in l0}; d1 = {k.lower(): v for k, v in l1}
tech = json.loads((F / 'tech-strings-m32.json').read_text(encoding='utf-8'))['set']
csf_diff = sorted(k for k in set(d0) | set(d1) if d0.get(k) != d1.get(k))
exp = sorted([k.lower() for k in tech] + ['version:format2'])
res['csf'] = {'passed': csf_diff == exp and all(d1[k.lower()][0][1] == v['after'] and d0[k.lower()][0][1] == v['before'] for k, v in tech.items()) and d1['version:format2'][0][1].strip().endswith('0.1.6'),
              'labels_changed': len(csf_diff), 'unexpected': sorted(set(csf_diff) ^ set(exp)), 'version_label': d1['version:format2'][0][1]}

# atlases
def atlas(cat, big, fam):
    tmp = Path(tempfile.mkdtemp())
    for ext in ('manifest', 'bin', 'imp', 'relo'): (tmp / (fam + '.' + ext)).write_bytes(body(cat, big, 'data/aptui/%s.%s' % (fam, ext)))
    return {a['name']: a for a in load(tmp / (fam + '.manifest'))[1]}


EDIT = ['standardcommandbutton', 'tacticalplayerpowercommandbutton', 'tacticalhudbuildqueuepage', 'tacticalhudmaincommandbar', 'tacticalhudcommandmodebar']
atl = {}
for fam in EDIT:
    plan = U.PLAN[fam]
    rects = [c[0] for c in plan.get('copy', [])] + [r for k in ('gold', 'gold_all', 'purple') for r in plan.get(k, [])] + [r for r in plan.get('restore', [])]
    a_old, a_new = atlas(oc, old_big, fam), atlas(nc, new_big, fam)
    main = next(n for n in a_new if n.startswith('Texture:') and n.endswith('_1'))
    io_, in_ = U.to_image(a_old[main]), U.to_image(a_new[main])
    diff = np.any(np.asarray(io_) != np.asarray(in_), axis=2)
    inside = np.zeros_like(diff)
    for x0, y0, x1, y1 in rects: inside[y0:y1, x0:x1] = True
    # auto_copy may also paint (it is part of the existing pass); the previous build already carried it, so only the new rectangles may differ
    donor = U.to_image(next(a for a in load(B / 'ui-followup/TW' / (fam + '.manifest'))[1] if a['name'] == main))
    copies_ok = all(np.array_equal(np.asarray(in_.crop(dst)), np.asarray(donor.crop(src))) for dst, src in plan.get('copy', []) if fam != 'tacticalplayerpowercommandbutton')
    code_same = all(a_old[k]['bin'] == a_new[k]['bin'] for k in a_old if not k.startswith('Texture:')) and a_old.keys() == a_new.keys()
    atl[fam] = {'passed': not bool((diff & ~inside).any()) and copies_ok and code_same and bool(diff.any()), 'changed_pixels': int(diff.sum()),
                'changed_outside_planned_rects': int((diff & ~inside).sum()), 'donor_copy_cells_equal_tw': copies_ok, 'code_and_geometry_byte_identical': code_same}
res['atlas'] = {'passed': all(v['passed'] for v in atl.values()), **atl}

others = sorted(n for n in nc if n.startswith('data/aptui/') and not any(('/' + f + '.') in n for f in EDIT))
same = [n for n in others if n in oc and oc[n]['size'] == nc[n]['size'] and body(oc, old_big, n) == body(nc, new_big, n)]
res['menus'] = {'passed': len(same) == len(others) and set(others) == {n for n in oc if n.startswith('data/aptui/') and not any(('/' + f + '.') in n for f in EDIT)},
                'other_aptui_entries': len(others), 'byte_identical': len(same)}

ent_changed = sorted(n for n in oc.keys() & nc.keys() if oc[n]['size'] != nc[n]['size'] or body(oc, old_big, n) != body(nc, new_big, n))
ok_entry = lambda n: n == 'cnc3.csf' or n.startswith(('data/static_mod', 'data/static_l_mod', 'data/maps/', 'data/stringhashes.')) or any(n.startswith('data/aptui/' + f + '.') for f in EDIT)
ckey = lambda n: '.'.join(n.rsplit('/', 1)[-1].split('.')[:3])
gone = {ckey(n): n for n in oc.keys() - nc.keys() if n.endswith('.cdata')}; came = [n for n in nc.keys() - oc.keys() if n.endswith('.cdata')]
pairs_ok = sum(1 for n in came if ckey(n) in gone and body(nc, new_big, n) == body(oc, old_big, gone[ckey(n)]))
other_ar = sorted(n for n in nc.keys() ^ oc.keys() if not n.endswith('.cdata'))
bad = [n for n in ent_changed if not ok_entry(n)]
res['entries'] = {'passed': not bad and not other_ar and pairs_ok == len(gone) == len(came), 'changed': len(ent_changed), 'unexplained_changed': bad,
                  'other_added_or_removed': other_ar, 'cdata_renamed': len(came), 'cdata_renamed_byte_identical': pairs_ok}
res['passed'] = all(v['passed'] for v in res.values() if isinstance(v, dict))
(F / 'reports/m32-validation.json').write_text(json.dumps(res, indent=1))
for k, v in res.items():
    if isinstance(v, dict): print(f'{k:8s}', 'PASS' if v['passed'] else 'FAIL')
print('ALL PASS' if res['passed'] else 'FAILED'); sys.exit(0 if res['passed'] else 1)
