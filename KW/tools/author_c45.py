"""C-45 (KW 0.1.11): the six spells the owner wants back, in KW, the same way as in TW (docs/SPELL_PARITY.md).

    python tools/author_c45.py            dry run: checks every anchor, writes nothing
    python tools/author_c45.py --write    applies the edits once (each old text is asserted first)

  Seed Tiberium, Tiberium Vein Detonation   buttons on NODTiberiumLiquidationFacilityCommandSet (the modules are on the structure)
  Ichor Seed (Scrin)                        button on AlienReactorCommandSet (module on the structure)
  Cloaking Field (Nod)                      button on NODTechAssemblyPlantCommandSet (module on the structure)
  Signature Generator (Nod Venom)           the two stock Venom modules back on NODVenom (copied from KW's own BlackHandVenom, so the attributes
                                            are KW-valid), its button on NODVenomCommandSet and its research on NODTechAssemblyPlantCommandSet
  Reconstruction Drones (Scrin)             the stock OCLSpecialPower module back on AlienGateway (template, command and OCL still exist)
Not restored, by the owner's order: Rift, Avatar Commandeer, GDI powers, anything subfaction-only.
Writes reports/c45-authoring.json, reports/c45-approved-fields.json, reports/command-queue-overrides-c45.json.
"""
from pathlib import Path
import sys, json, hashlib, re, os, collections, xml.etree.ElementTree as E
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'; S = B / 'source'; C = S / 'kw-converted'
sys.path.insert(0, str(F / 'tools'))
from kw_source_resolve import resolve, INDEX, CONV
WRITE = '--write' in sys.argv
BS = chr(92)
CONV_PATH = B / 'reports/source-conversion-map.json'
conv_map = json.loads(CONV_PATH.read_text())
STOCK_AG = Path(os.environ['LOCALAPPDATA']) / 'Temp/claude/b12/dstock/GameObject/AlienGateway.xml'   # stock TW 1.9 decompile (read-only)
edits = {}; log = []; new_conv = {}


def text(p):
    p = Path(p); return edits[p][1] if p in edits else p.read_text(encoding='utf-8')


def put(p, new):
    p = Path(p); edits[p] = (edits[p][0] if p in edits else p.read_text(encoding='utf-8'), new)


def writable(key):
    p = resolve(key); assert p is not None and p.exists(), key
    rel = str(p.relative_to(B))
    if rel.startswith('inputs' + BS + 'tw-golden'):
        q = C / ('c45_' + p.name)
        if q not in edits: edits[q] = (None, p.read_text(encoding='utf-8'))
        new_conv[rel] = str(q.relative_to(B)); return q
    return p


def span(s, tag, oid):
    m = re.search(r'<%s id="%s"[\s>/]' % (tag, re.escape(oid)), s); assert m, (tag, oid)
    return m.start(), s.index('</%s>' % tag, m.start()) + len('</%s>' % tag)


queues = []


def edit_set(name, fn, why):
    p = writable('LogicCommandSet:' + name); s = text(p); a, b = span(s, 'LogicCommandSet', name); body = s[a:b]
    old = re.findall(r'<Cmd>([^<]*)</Cmd>', body); new = fn(list(old)); assert new != old, name
    ind = re.search(r'\n(\s*)<Cmd>', body).group(1); head = body[:body.index('<Cmd>')].rstrip(' ')
    nb = head + ''.join('%s<Cmd>%s</Cmd>\n' % (ind, c) for c in new) + body[body.rindex('</Cmd>') + len('</Cmd>\n'):]
    put(p, s[:a] + nb + s[b:])
    queues.append({'queue': name, 'file': str(p.relative_to(F)), 'before_commands': old, 'after_commands': new,
                   'removed_commands': sorted(set(old) - set(new)), 'added_commands': sorted(set(new) - set(old))}); log.append((name, why))


def before(anchor, *cmds):
    def f(lst):
        for c in cmds: assert c not in lst, c
        i = lst.index(anchor); return lst[:i] + list(cmds) + lst[i:]
    return f


edit_set('NODTiberiumLiquidationFacilityCommandSet', before('Command_TogglePower', 'Command_TiberiumFacilitySeedTiberium', 'Command_ChemicalPlantTibVeinDetonation'), 'C-45: Seed Tiberium and Tiberium Vein Detonation buttons')
edit_set('AlienReactorCommandSet', before('Command_TogglePower', 'Command_AlienSeedTiberium'), 'C-45: Ichor Seed button')
edit_set('NODTechAssemblyPlantCommandSet', before('Command_TogglePower', 'Command_CloakingField', 'Command_UpgradeNODSignatureGenerator'), 'C-45: Cloaking Field button and Signature Generator research')
edit_set('NODVenomCommandSet', lambda l: (l.insert(l.index('Command_ActivateVenomStealth') + 1, 'Command_NODSignatureGenerator'), l)[1], 'C-45: Signature Generator button')


def add_modules(oid, snippet, why):
    p = resolve('GameObject:' + oid); assert 'tw-golden' not in str(p), p
    s = text(p); a, b = span(s, 'GameObject', oid); body = s[a:b]
    i = body.rindex('</Behaviors>'); j = body.rfind('\n', 0, i); assert body[j + 1:i].strip() == '', oid
    put(p, s[:a] + body[:j + 1] + snippet + body[j + 1:] + s[b:]); log.append((oid, why))


def module_text(src, tag, tmpl):
    s = Path(src).read_text(encoding='utf-8')
    m = re.search(r'<%s\b[^>]*SpecialPowerTemplate="%s"[^>]*?(/>|>)' % (tag, re.escape(tmpl)), s); assert m, (tag, tmpl, src)
    end = m.end() if m.group(1) == '/>' else s.index('</%s>' % tag, m.end()) + len('</%s>' % tag)
    return s[m.start():end]


def reindent(x, tag_id, new_id):
    x = re.sub(r'<(\w+) id="[^"]*"', lambda m: '<%s id="%s"' % (m.group(1), new_id), x, count=1)
    return '      ' + re.sub(r'\n\s*', '\n        ', x.strip()) + '\n'


# Venom: the two stock modules, from KW's own BlackHandVenom
BH = B / 'kw-subfaction-recovered/GameObject/BlackHandVenom.xml'
vz = text(resolve('GameObject:NODVenom')); a, b = span(vz, 'GameObject', 'NODVenom'); assert 'NODSignatureGenerator' not in vz[a:b], 'Venom already has it'
unp = module_text(BH, 'UnpauseSpecialPowerUpgrade', 'NODSignatureGenerator'); hack = module_text(BH, 'RadarHackSpecialPower', 'NODSignatureGenerator')
add_modules('NODVenom', reindent(unp, '', 'ModuleTag_C45_SignatureGeneratorUnpause') + reindent(hack, '', 'ModuleTag_C45_SignatureGenerator'), 'C-45: Signature Generator modules back on the Nod Venom')
# Gateway: the stock OCLSpecialPower
gw = reindent(module_text(STOCK_AG, 'OCLSpecialPower', 'SpecialPowerAlienRepairDrones'), '', 'ModuleTag_C45_ReconstructionDrones')
known = set()
for f in (C / 'render_GameObject_AlienReactor.xml', C / 'render_GameObject_NODTiberiumLiquidationFacility.xml', C / 'render_GameObject_GDIAdvancedLab.xml'):
    for m in re.finditer(r'<OCLSpecialPower\b([^>]*)>', f.read_text(encoding='utf-8')): known |= set(re.findall(r'(\w+)=', m.group(1)))
used = set(re.findall(r'(\w+)=', re.search(r'<OCLSpecialPower\b([^>]*)>', gw).group(1)))
assert used <= known, ('attributes KW does not use on OCLSpecialPower', sorted(used - known))
add_modules('AlienGateway', gw, 'C-45: Reconstruction Drones module back on the Scrin Gateway')


def flat(e, p=''):
    out = {p + '@' + k: v for k, v in e.attrib.items()}; out[p + '#'] = (e.text or '').strip(); seen = collections.Counter()
    for c in e:
        tag = c.tag.split('}')[-1]; j = seen[tag]; seen[tag] += 1; out.update(flat(c, p + '/' + tag + '[' + str(j) + ']'))
    return out


conv_all = dict(conv_map); conv_all.update(new_conv)
by_path = collections.defaultdict(list)
for key, r in INDEX.items():
    rel = r['file'].replace('/', BS)
    if rel in conv_all: by_path[(B / conv_all[rel]).resolve()].append((key, rel))
approved = []
for p, (o, n) in edits.items():
    for key, rel in by_path.get(p.resolve(), []):
        if (B / 'ai-baseline' / p.name).exists(): continue
        ident = key.split(':', 1)[1]
        g = lambda s: next((e for e in E.fromstring(s.encode('utf-8')) if e.get('id') == ident), None)
        new_e = g(n); old_e = g(o) if o is not None else None; gold_e = next((e for e in E.parse(B / rel).getroot() if e.get('id') == ident), None)
        if new_e is None or gold_e is None or key.startswith('LogicCommandSet:'): continue
        fo, fn, gold = flat(old_e if old_e is not None else gold_e), flat(new_e), flat(gold_e)
        for path in sorted(fo.keys() | fn.keys()):
            if fo.get(path) != fn.get(path) and gold.get(path) != fn.get(path): approved.append({'asset': key, 'path': path, 'before': gold.get(path), 'after': fn.get(path)})

sha = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest() if s is not None else None
for p, (o, n) in edits.items(): E.fromstring(n.encode('utf-8'))
print(('Writing' if WRITE else 'Dry run:'), len(edits), 'files;', len(new_conv), 'new conversions;', len(queues), 'sets;', len(approved), 'approved fields')
for q in queues: print('  %-46s +%s' % (q['queue'], q['added_commands']))
if WRITE:
    for p, (o, n) in edits.items(): p.write_bytes(re.sub(r'\r?\n', '\r\n', n).encode('utf-8'))
    if new_conv: conv_map.update(new_conv); CONV_PATH.write_text(json.dumps(conv_map, indent=2))
    rows = [{'file': str(p.relative_to(F)), 'before_sha256': sha(o), 'after_sha256': sha(n)} for p, (o, n) in edits.items()]
    (F / 'reports/c45-authoring.json').write_text(json.dumps({'tool': 'tools/author_c45.py', 'files': rows, 'conversions_added': new_conv, 'object_edits': [{'asset': a, 'why': w} for a, w in log]}, indent=1))
    (F / 'reports/c45-approved-fields.json').write_text(json.dumps({'purpose': 'C-45: reviewed gameplay field changes (docs/SPELL_PARITY.md)', 'fields': approved}, indent=1))
    (F / 'reports/command-queue-overrides-c45.json').write_text(json.dumps({'purpose': 'Reviewed C-45 queue changes (spell buttons restored); chained after C-43 by the queue validators.', 'overrides': queues}, indent=1))
