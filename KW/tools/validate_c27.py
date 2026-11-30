"""C-27 checks for a KW build: byte colours recovered from Firestorm compile to TW's bytes (button tints and the rest).

Usage: python tools/validate_c27.py <new core dir name> <previous core dir name> <new BIG> <previous BIG>
Checks:
  * versus the previous core, the only changed assets are the nine byte-colour assets (InGameUISettings_FS, seven
    MultiplayerColor entries, FX_TwilightNuclearBombHitBlue), each the same size with the same imports, relocations and
    references, and every differing byte lies in a 3-byte colour whose previous value is the R/B swap of the new one;
  * the command-button tints in the assembled stream: GDI gold e6 be 0d -> stored 0d be e6 (read B,G,R = R230 G190 B13),
    Nod 60 61 ff (R255 G97 B96), Scrin ff 99 ba (R186 G153 B255) - TW's exact bytes - and the 068 blue bytes are gone;
  * validate_byte_colours.py on the staged stream (all 30 asymmetric byte colours equal TW's stored bytes);
  * AI opening plans byte-identical to the previous core (32 with FR_OpeningCrawler orders, none ordering NODDropZone);
  * HUD atlases (aptui) in the new BIG byte-identical to the previous BIG (this item changes no art).
Report: reports/c27-validation.json
"""
from pathlib import Path
import json, subprocess, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import read_manifest
from stream_io import load_selected
from archive_utils import catalog
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
new_core, old_core, new_big, old_big = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
EXPECTED = {'InGameUISettings:InGameUISettings_FS', 'FXList:FX_TwilightNuclearBombHitBlue'} | {
    'MultiplayerColor:Color' + c for c in ('DeepPink', 'Gold', 'Green', 'Orange', 'Pink', 'Purple', 'Red')}
checks, fail = [], []
def chk(n, ok, d=''):
    checks.append({'check': n, 'passed': bool(ok), 'detail': str(d)[:1200]})
    if not ok: fail.append(n)

F5 = ['bin', 'imp', 'relo', 'references', 'type_hash']
ho, old = read_manifest(B / old_core / 'Static_mod.manifest'); hn, new = read_manifest(B / new_core / 'Static_mod.manifest')
om = {a['name']: a for a in old}; nm = {a['name']: a for a in new}
chk('same asset names as the previous core', set(om) == set(nm), sorted(set(om) ^ set(nm))[:20])
cand = {n for n in nm if n in om and (nm[n]['instance_hash'] != om[n]['instance_hash'] or nm[n]['binary_bytes'] != om[n]['binary_bytes'] or nm[n]['references'] != om[n]['references'])}
_, on = load_selected(B / old_core / 'Static_mod.manifest', lambda a: a['name'] in cand | EXPECTED)
_, nn = load_selected(B / new_core / 'Static_mod.manifest', lambda a: a['name'] in cand | EXPECTED)
on = {a['name']: a for a in on}; nn = {a['name']: a for a in nn}
changed = {n for n in cand | EXPECTED if n in on and n in nn and any(on[n][f] != nn[n][f] for f in F5)}
chk('only the nine byte-colour assets changed versus the previous core', changed == EXPECTED, sorted(changed ^ EXPECTED))
for n in sorted(EXPECTED & set(on) & set(nn)):
    a, b = on[n]['bin'], nn[n]['bin']
    same = len(a) == len(b) and all(on[n][f] == nn[n][f] for f in ('imp', 'relo', 'references', 'type_hash'))
    diff = [i for i in range(len(a)) if a[i] != b[i]] if len(a) == len(b) else None
    # each differing byte is the first or third byte of a B,G,R triple that is the swap of the old triple
    ok = same and diff is not None and bool(diff)
    if ok:
        starts = sorted({i if (i + 2 < len(a) and a[i] == b[i + 2] and a[i + 2] == b[i]) else i - 2 for i in diff})
        ok = all(s >= 0 and a[s] == b[s + 2] and a[s + 2] == b[s] and a[s + 1] == b[s + 1] for s in starts) and set(diff) <= {s for s in starts} | {s + 2 for s in starts}
    chk(f'{n}: same size/imports/relocations/references, only R<->B swaps of colour triples', ok, diff[:24] if diff else diff)

P = B / 'candidate/data/static_mod.manifest'
_, sel = load_selected(P, lambda a: a['name'] == 'InGameUISettings:InGameUISettings_FS')
igs = sel[0]['bin'] if sel else b''
for fac, good, bad in (('GDI', '0dbee6ff', 'e6be0dff'), ('NOD', '6061ffff', 'ff6160ff'), ('Alien', 'ff99baff', 'ba99ffff')):
    chk(f'assembled InGameUISettings_FS: {fac} button tint stored {good} (TW bytes), not the 068 bytes {bad}',
        bytes.fromhex(good) in igs and bytes.fromhex(bad) not in igs)
r = subprocess.run([sys.executable, str(F / 'tools/validate_byte_colours.py')], cwd=F, capture_output=True, text=True)
chk('validate_byte_colours.py (staged stream): every asymmetric byte colour equals TW bytes', r.returncode == 0, r.stdout.strip()[-600:])

ops = {n for n in nm if n.startswith('SkirmishOpeningMove:')}
_, oo = load_selected(B / old_core / 'Static_mod.manifest', lambda a: a['name'] in ops)
_, no = load_selected(B / new_core / 'Static_mod.manifest', lambda a: a['name'] in ops)
oo = {a['name']: a for a in oo}; no = {a['name']: a for a in no}
chk('AI opening plans byte-identical to the previous core', ops and all(all(oo[n][f] == no[n][f] for f in F5) for n in ops), len(ops))
h, assets = read_manifest(P)
idx = {(int(a['type_id'], 16), int(a['instance_id'], 16)): a['name'] for a in assets}
fr = sorted(n for n in ops if any((idx.get(x) or '').find('FR_OpeningCrawler') >= 0 for x in no[n]['references']) or b'FR_OpeningCrawler' in no[n]['bin'])
dz = sorted(n for n in ops if any(idx.get(x) == 'GameObject:NODDropZone' for x in no[n]['references']))
chk('32 opening plans carry FR_OpeningCrawler orders; none orders NODDropZone', len(fr) == 32 and not dz, (len(fr), dz))

def entries(big, pred):
    out = {}
    with open(big, 'rb') as f:
        for e in catalog(big):
            if pred(e['name']):
                f.seek(e['offset']); out[e['name']] = f.read(e['size'])
    return out
na = entries(new_big, lambda n: n.startswith('data/aptui/')); oa = entries(old_big, lambda n: n.startswith('data/aptui/'))
chk('HUD atlases (data/aptui) byte-identical to the previous BIG', na == oa and len(na) > 0, sorted(k for k in set(na) | set(oa) if na.get(k) != oa.get(k))[:10])

res = {'new_core': new_core, 'previous_core': old_core, 'new_big': str(new_big), 'previous_big': str(old_big), 'passed': not fail, 'failed': fail, 'checks': checks}
(F / 'reports/c27-validation.json').write_text(json.dumps(res, indent=2) + '\n')
for c in checks: print('PASS' if c['passed'] else 'FAIL', c['check'], '' if c['passed'] else c['detail'][:300])
print('ALL PASSED' if not fail else 'FAILED: ' + str(fail)); sys.exit(1 if fail else 0)
