"""C-48 (KW 0.1.12): the real unit lists of the Scrin, Reaper-17 and Traveler-59 themed uplinks (owner decision 2026-11-22).

    python tools/author_c48.py            dry run
    python tools/author_c48.py --write    applies the change

author_c46.py cannot be re-run (it asserts that its modules do not exist yet), so this script moves the three sides from the placeholder
list (Devastator Warship only) to tools/c46_sides.py's lists: it removes every ModuleTag_C46_<Alien|Reaper17|Traveler59> module from the
compile inputs, adds the modules of the new lists (each unit and its Veteran/Elite/Heroic variants), replaces the two labels per side in
localization-fallbacks.json, and refreshes reports/c46-authoring.json and reports/c46-approved-fields.json (idempotent: it can be re-run).
"""
from pathlib import Path
import sys, json, hashlib, re, collections, xml.etree.ElementTree as E
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
sys.path.insert(0, str(F / 'tools'))
from kw_source_resolve import INDEX, CONV
import c46_sides as C
import author_c46_lib as L
WRITE = '--write' in sys.argv
SIDES = ['Alien', 'Reaper17', 'Traveler59']
rep = json.loads((F / 'reports/c46-authoring.json').read_text(encoding='utf-8'))
sha = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest()
STRIP = re.compile(r'[ \t]*<AttributeModifierUpgrade id="ModuleTag_C46_(?:%s)"[^>]*>.*?</AttributeModifierUpgrade>\r?\n' % '|'.join(SIDES), re.S)

orig = {}     # path -> text as read from disk
now = {}      # path -> current text
pre = {}      # path -> text without the Scrin-family modules (state before this change)
def cur(p): return now[p] if p in now else p.read_text(encoding='utf-8')
def put(p, n):
    if p not in orig: orig[p] = p.read_text(encoding='utf-8')
    now[p] = n

old_objs = sorted({o for s in SIDES for o in rep['units'][s]})
for oid in old_objs:
    p = L.obj_path(oid); s = cur(p); a, b = L.span(s, 'GameObject', oid)
    put(p, s[:a] + STRIP.sub('', s[a:b]) + s[b:])
for p in now: pre[p] = now[p]

rows = {}
for side in SIDES:
    rows[side] = []
    for uid in C.SIDES[side]['units']:
        for vid in L.variants(uid):
            p = L.obj_path(vid)
            if p not in pre: pre[p] = cur(p)
            s = cur(p); a, b = L.span(s, 'GameObject', vid); body = s[a:b]
            assert 'ModuleTag_C46_%s"' % side not in body, ('module still there', vid)
            i = body.rindex('</Behaviors>'); j = body.rfind('\n', 0, i); assert body[j + 1:i].strip() == '', vid
            put(p, s[:a] + body[:j + 1] + L.module(side, uid) + body[j + 1:] + s[b:]); rows[side].append(vid)


def flat(e, p=''):
    out = {p + '@' + k: v for k, v in e.attrib.items()}; out[p + '#'] = (e.text or '').strip(); seen = collections.Counter()
    for c in e:
        tag = c.tag.split('}')[-1]; j = seen[tag]; seen[tag] += 1; out.update(flat(c, p + '/' + tag + '[' + str(j) + ']'))
    return out


by_path = collections.defaultdict(list)
for key, r in INDEX.items():
    rel = r['file'].replace('/', chr(92))
    if rel in CONV: by_path[(B / CONV[rel]).resolve()].append((key, rel))
appr = json.loads((F / 'reports/c46-approved-fields.json').read_text(encoding='utf-8'))
new_fields = []
for p, n in now.items():
    for key, rel in by_path.get(p.resolve(), []):
        if (B / 'ai-baseline' / p.name).exists(): continue
        ident = key.split(':', 1)[1]
        gfn = lambda s: next((e for e in E.fromstring(s.encode('utf-8')) if e.get('id') == ident), None)
        new_e = gfn(n); old_e = gfn(pre[p]); gold_e = next((e for e in E.parse(B / rel).getroot() if e.get('id') == ident), None)
        if new_e is None or old_e is None or gold_e is None or key.startswith('LogicCommandSet:'): continue
        fo, fn, gold = flat(old_e), flat(new_e), flat(gold_e)
        for path in sorted(fo.keys() | fn.keys()):
            if fo.get(path) != fn.get(path) and gold.get(path) != fn.get(path):
                new_fields.append({'asset': key, 'path': path, 'before': gold.get(path), 'after': fn.get(path)})
redone = {x['asset'] for x in new_fields} | {'GameObject:' + o for o in old_objs}
fields = [x for x in appr['fields'] if x['asset'] not in redone]
# an asset that also carries OTHER C-46 changes (its entries are in the old list and not re-derivable from the stripped text) keeps them via new_fields
fields += new_fields
labels = {}
for side in SIDES:
    labels[C.name_label(side)] = C.SIDES[side]['title']; labels[C.desc_label(side)] = C.desc_text(side)

print(('Writing' if WRITE else 'Dry run:'), len(now), 'files;', {s: len(r) for s, r in rows.items()}, 'objects;', len(new_fields), 'approved fields (was %d of %d)' % (len(appr['fields']) - len([x for x in appr['fields'] if x['asset'] not in redone]), len(appr['fields'])))
for s, r in rows.items(): print('  %-11s %s' % (s, ', '.join(r)))
if WRITE:
    for p, n in now.items(): p.write_bytes(re.sub(r'\r?\n', '\r\n', n).encode('utf-8'))
    FB = F / 'localization-fallbacks.json'; fb = json.loads(FB.read_text(encoding='utf-8')); fb.update(labels); FB.write_text(json.dumps(fb, indent=1, ensure_ascii=False), encoding='utf-8')
    byfile = {r['file']: r for r in rep['files']}
    for p, n in now.items():
        rel = str(p.relative_to(F))
        if rel in byfile: byfile[rel]['after_sha256'] = sha(n)
        else: byfile[rel] = {'file': rel, 'before_sha256': sha(pre[p]), 'after_sha256': sha(n)}
    rep['files'] = list(byfile.values())
    for s in SIDES: rep['units'][s] = rows[s]
    rep['object_edits'] = [e for e in rep['object_edits'] if e['why'].split()[1:2] and e['why'].split()[1] not in SIDES] + \
        [{'asset': 'GameObject:' + v, 'why': 'C-48 %s uplink effect' % s} for s, r in rows.items() for v in r]
    rep['labels'].update(labels)
    (F / 'reports/c46-authoring.json').write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    appr['fields'] = fields; (F / 'reports/c46-approved-fields.json').write_text(json.dumps(appr, indent=1))
