"""B-13 (TW 0.1.10, data build compile-112-073): port the vanilla Kane's Wrath Combat Support Airfield (GDIAirSupport) and Air Support Tower
(NODAirSupport) into the TW stream.

    python port_kw_airfield_073.py            # all steps; writes _assets/kw-airfield/** (git-ignored) and the TW source edits

Steps (each reproducible from the owner's KW 1.2 install; nothing of KW is committed, the KW art stays in the local _assets library):
 1 extract   the KW 1.0-1.2 global/static streams from the install (RefPack) into _assets/kw-airfield/kw-streams.
 2 closure   walk every asset the two airfields (and their construct commands, command sets, experience levels, portraits) reference,
             stopping at assets the TW stock or the Tiberium Noon stream already hold. Each KW-only asset is classified by its schema type
             hash: equal to the TW type hash = the compiled bytes are the TW layout (binary copy); different = recompile from XML.
 3 decompile the recompile set with the KW SageRecover and the KW game definition (KW/_Build/tools/runner, used read only) into
             _assets/kw-airfield/xml.
 4 convert   the TW edits into _assets/kw-airfield/tw (see CONVERT below), included from _Build/source/mod.xml.
 5 binary    the binary-copy set (plus the three KW portrait atlases under new names, because TW has different PackedImages_028/029/210)
             into the reference stream _assets/kw-airfield/bin/kw_airfield.manifest (+ .bin .imp .relo), appended by build_b13_073.py.
 6 author    the TW source: mod.xml includes, the two Support Crawler command sets (player and AI copy) get the construct command after
             the Wall Hub, and the strings for the build (reports/author-b13-073.json).
"""
import json, os, re, shutil, struct, subprocess, sys, tempfile, zipfile
from collections import Counter, defaultdict
from pathlib import Path
from inventory import B, read_manifest
from stream_io import load, write
from campaign_script_reader_069 import hash_name
import b12_lib as L

REPO = B.parent.parent
AF = REPO / '_assets/kw-airfield'
KWGAME = Path(os.environ.get('KW_GAME', r"D:\SteamLibrary\steamapps\common\Command and Conquer 3 - Kane's Wrath\Core"))
TWGAME = Path(os.environ.get('TW_GAME', r"D:\SteamLibrary\steamapps\common\Command and Conquer 3 Tiberium Wars\Core"))
KWR = REPO / 'KW/_Build/tools/runner'
STREAMS = [('1.0', 'GlobalStream.big', 'global_common'), ('1.0', 'StaticStream.big', 'static_common'), ('1.1', 'patch1.big', 'global_common_1'),
           ('1.1', 'patch1.big', 'static_common_1'), ('1.2', 'patch2.big', 'global_common_2'), ('1.2', 'patch2.big', 'static_common_2')]
ROOTS = ['GameObject:GDIAirSupport', 'GameObject:NODAirSupport', 'LogicCommand:Command_ConstructGDIAirSupport', 'LogicCommand:Command_ConstructNODAirSupport',
         'LogicCommandSet:GDIAirSupportCommandSet', 'LogicCommandSet:NODAirSupportCommandSet', 'ExperienceLevelTemplate:GDIAirSupportExperienceLevel_1',
         'ExperienceLevelTemplate:NODAirSupport_1', 'PackedTextureImage:Portrait_AirSupport', 'PackedTextureImage:Portrait_AirSupportTower',
         'PackedTextureImage:Portrait_NODAirSupport']
ATLASES = ['PackedImages_028', 'PackedImages_029', 'PackedImages_210']   # TW has its own, different images under these names
PREFIX = 'KWAF_'
NOD_SELECT = ('NOD_AirSupportTower_Select', 'NOD_HangarSelect')   # KW-only audio data (not in any TW stream): the TW Hangar's select sound
SUBFACTION = ['ZOCOMAirSupport', 'SteelTalonsAirSupport', 'MarkedOfKaneAirSupport']
SUPPORT = {'GDI': ('Command_ConstructGDIAirSupport', 'Command_ConstructGDIWallHub',
                   ['FSC_GDISupportCrawler_StructureAircraftCommandSet', 'FR_AI_FSC_GDISupportCrawler_StructureAircraftCommandSet']),
           'NOD': ('Command_ConstructNODAirSupport', 'Command_NOD_BuildWallHub',
                   ['FSC_NODSupportCrawler_StructureAircraftCommandSet', 'FR_AI_FSC_NODSupportCrawler_StructureAircraftCommandSet'])}
LOG = []


# --------------------------------------------------------------------------------------------------------------------- 1 extract
def extract():
    sys.path.insert(0, str(B.parent / 'tools/tech_audit'))
    import run_audit as ra   # the EA stream decompressor the audit tools use (RefPack, chunked for large streams)
    from addon_io import catalog
    d = AF / 'kw-streams'
    for v, big, stem in STREAMS:
        out = d / v
        if all((out / f'{stem}.{e}').exists() for e in ('manifest', 'bin', 'imp', 'relo')):
            continue
        out.mkdir(parents=True, exist_ok=True)
        rows = {r['name'].replace('\\', '/').lower(): r for r in catalog(KWGAME / v / big)}
        with open(KWGAME / v / big, 'rb') as f:
            for e in ('manifest', 'bin', 'imp', 'relo'):
                r = rows[f'data/{stem}.{e}']; f.seek(r['offset']); raw = f.read(r['size'])
                (out / f'{stem}.{e}').write_bytes(ra.unrefpack(raw))
        LOG.append(f'extracted KW {v}/{stem}')


def kw_manifests():
    return [AF / 'kw-streams' / v / f'{stem}.manifest' for v, _, stem in STREAMS]


def merged(paths):
    d, byname = {}, {}
    for p in paths:
        h, a = read_manifest(str(p))
        for x in a:
            k = x['type_id'] + ':' + x['instance_id']
            if x['binary_bytes'] > 0 or k not in d:
                x['stream'] = p; d[k] = x; byname[x['name']] = k
    return d, byname


def tw_manifests():
    from verify_balance_066 import REFS
    return [Path(r) for r in REFS] + [B / 'compile-112-072/release-root/data/mod.manifest', B / 'baseline/data/mod.manifest']


# --------------------------------------------------------------------------------------------------------------------- 2 closure
def closure():
    kw, kwn = merged(kw_manifests())
    tw, twn = merged(tw_manifests())
    rk = lambda r: '%08x:%08x' % tuple(r)
    seen, st = {}, [kwn[r] for r in ROOTS]
    while st:
        k = st.pop()
        if k in seen: continue
        x = kw[k]
        local = k in tw or x['name'] in twn
        seen[k] = (local, x['name'])
        if not local:
            st.extend(rk(r) for r in x['references'])
    th = defaultdict(set)
    for x in tw.values(): th[x['name'].split(':')[0]].add(x['type_hash'])
    out = {'binary': [], 'recompile': [], 'tw': []}
    for k, (local, n) in seen.items():
        if local: out['tw'].append(n); continue
        t = n.split(':')[0]
        same = kw[k]['type_hash'] in th[t]
        # command sets and the experience levels are tiny: recompiled from XML like the objects, so the source shows them
        out['binary' if same and t not in ('LogicCommandSet',) else 'recompile'].append(n)
    for v in out.values(): v.sort()
    (AF / 'closure.json').write_text(json.dumps(out, indent=1))
    c = Counter((n.split(':')[0], g) for g in ('binary', 'recompile') for n in out[g])
    LOG.append('closure: ' + ', '.join(f'{t} {g} {n}' for (t, g), n in sorted(c.items())) + f'; {len(out["tw"])} references already in TW')
    return out, kw, kwn


# ------------------------------------------------------------------------------------------------------------------- 3 decompile
def decompile(names, kw, kwn):
    out = AF / 'xml'
    if out.exists(): shutil.rmtree(out)
    by = defaultdict(list)
    for n in names:
        x = kw[kwn[n]]; by[x['stream']].append(n)
    loaded = {}
    for s, lst in by.items():
        _, a = load(s); A = {x['name']: x for x in a}
        d = tempfile.mkdtemp(prefix='kwaf_')
        try:
            os.makedirs(d + '/mini'); os.makedirs(d + '/xml')
            write(d + '/mini/mod.manifest', [A[n] for n in lst])
            Path(d, 'in.tsv').write_text(''.join(n + '\t' + n.replace(':', '/') + '.xml\n' for n in lst))
            r = subprocess.run([str(KWR / 'SageRecover.exe'), str(KWR / "Games/Kane's Wrath.xml")] + [d + '/mini/mod.' + e for e in ('manifest', 'bin', 'imp', 'relo')]
                               + [d + '/in.tsv', d + '/xml'] + [str(m) for m in kw_manifests()], capture_output=True, text=True, cwd=str(KWR))
            assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-1500:]
            z = zipfile.ZipFile(d + '/xml.zip'); z.extractall(out); assert len(z.namelist()) == len(lst), (s, len(z.namelist()), len(lst))
        finally:
            shutil.rmtree(d, ignore_errors=True)
    LOG.append(f'decompiled {len(names)} KW assets with the KW SageRecover into _assets/kw-airfield/xml')


# --------------------------------------------------------------------------------------------------------------------- 4 convert
def convert(names):
    src, dst = AF / 'xml', AF / 'tw'
    if dst.exists(): shutil.rmtree(dst)
    kept = []
    for n in names:
        t, i = n.split(':', 1)
        if n in ('AudioEvent:' + NOD_SELECT[0], 'AudioFile:NBAirSu_selecta'):
            LOG.append(f'{n}: not ported (KW-only audio data that no TW stream holds); the Air Support Tower uses the TW Hangar select sound {NOD_SELECT[1]}')
            continue
        x = (src / t / (i + '.xml')).read_text(encoding='utf-8')
        y = x
        if t == 'GameObject':
            # the KW decompile names draw models without their type; the TW compiler then resolves them to another type than W3DContainer
            y, k = re.subn(r'(<Model\s+Name=")([^":]+)"', lambda m: m.group(1) + 'W3DContainer:' + m.group(2) + '"', y)
            assert k > 0, n
        if n == 'GameObject:NODAirSupport':
            y = L.sub1(y, 'Sound="%s"' % NOD_SELECT[0], 'Sound="%s"' % NOD_SELECT[1], what='nod select')
        if t == 'ExperienceLevelTemplate':
            for s in SUBFACTION:
                y = re.sub(r'[ \t]*<Target>%s</Target>\r?\n' % s, '', y)
            assert not any(s in y for s in SUBFACTION)
        if t == 'PackedTextureImage':
            y, k = re.subn(r'Texture="(%s)"' % '|'.join(ATLASES), lambda m: 'Texture="%s%s"' % (PREFIX, m.group(1)), y)
            assert k == 1, n
        (dst / t).mkdir(parents=True, exist_ok=True)
        (dst / t / (i + '.xml')).write_text(y, encoding='utf-8', newline='')
        kept.append(n)
        if y != x: LOG.append(f'{n}: converted for TW')
    LOG.append(f'converted {len(kept)} XML assets into _assets/kw-airfield/tw')
    return kept


# ---------------------------------------------------------------------------------------------------------------------- 5 binary
def binary(names, kw, kwn):
    tw, twn = merged(tw_manifests())
    rows = []
    by = defaultdict(list)
    for n in names + ['Texture:' + a for a in ATLASES]:
        x = kw[kwn[n]]; by[x['stream']].append(n)
    for s, lst in by.items():
        _, a = load(s); A = {x['name']: x for x in a}
        for n in lst:
            x = dict(A[n])
            if n.split(':', 1)[1] in ATLASES:
                new = PREFIX + n.split(':', 1)[1]
                x['name'] = 'Texture:' + new; x['instance_id'] = '%08x' % hash_name(new.lower())
                assert x['type_id'] + ':' + x['instance_id'] not in tw, new
            rows.append(x)
    out = AF / 'bin/kw_airfield.manifest'
    if out.parent.exists(): shutil.rmtree(out.parent)
    write(out, rows)
    LOG.append(f'binary reference stream _assets/kw-airfield/bin/kw_airfield.manifest: {len(rows)} assets ({len(names)} KW art assets with the TW type hash, '
               f'and the KW portrait atlases {", ".join(ATLASES)} as {PREFIX}*)')
    return [x['name'] for x in rows]


# ---------------------------------------------------------------------------------------------------------------------- 6 author
def author(kept, bins):
    mt = L.MOD.read_text(encoding='utf-8')
    assert 'kw-airfield' not in mt
    inc = ''.join('    <Include type="all" source="%s" />\n' % os.path.relpath(AF / 'tw' / n.split(':')[0] / (n.split(':', 1)[1] + '.xml'), L.SRC).replace(os.sep, '/')
                  for n in kept)
    k = mt.rindex('  </Includes>')
    L.MOD.write_text(mt[:k] + inc + mt[k:], encoding='utf-8', newline='')
    for n in kept:
        L.LOG.append(f'{n} NEW (KW port, _assets/kw-airfield/tw)')
    for n in bins:
        L.LOG.append(f'{n} NEW (KW port, binary, _assets/kw-airfield/bin)')
    for side, (cmd, after, sets) in SUPPORT.items():
        for cs in sets:
            def f(t, cmd=cmd, after=after):
                c = L.cs_cmds(t)
                assert after in c and cmd not in c, (cs, c)
                c.insert(c.index(after) + 1, cmd)
                return L.cs_with(t, c)
            # the B-12 source file is the shipped state of these sets (the 072 stream is their compile)
            p = L.source_index()[('LogicCommandSet', cs)]
            t = p.read_text(encoding='utf-8')
            m = re.search(r'<LogicCommandSet\b[^>]*?\bid="%s"[^>]*>.*?</LogicCommandSet>' % re.escape(cs), t, re.S)
            assert m, (cs, p)
            p.write_text(t[:m.start()] + f(m.group(0)) + t[m.end():], encoding='utf-8', newline='')
            L.LOG.append(f'LogicCommandSet:{cs} rebased on the shipped decompile, then edited [{p.name}] + {cmd} after {after}')
    kws = json.loads((AF / 'kw_strings.json').read_text())
    NB = '\\n' + '\xa0' * 5 + '\xbb '
    text = {}
    for side, obj, need, fac in (('GDI', 'GDIAirSupport', 'Airfield', 'GDI'), ('NOD', 'NODAirSupport', 'Air Tower', 'Nod')):
        name = kws['name:' + obj.lower()]
        text['Name:' + obj] = name
        text['Type:' + obj] = kws['type:' + obj.lower()]
        text['Desc:' + obj] = ('Built at: Support Crawler' + '\\nPower: -5\\nRequires: ' + need + '\\nProduces:' + NB + 'None\\nResearches:' + NB + 'None\\nUnlocks:' + NB
                               + 'None\\nAbilities:' + NB + f'Repairs and rearms {fac} aircraft (4 pads; cannot build them)' + NB + 'Recall all aircraft\\nUpgrades:' + NB + 'None')
    (B / 'reports/author-b13-073.json').write_text(json.dumps({'text_add': text, 'kept_xml': kept, 'binary': bins, 'log': LOG}, indent=1, ensure_ascii=False), encoding='utf-8')
    (B / 'reports/author-b13-073.txt').write_text('\n'.join(L.LOG) + '\n', encoding='utf-8')


def kw_strings():
    sys.path.insert(0, str(B.parent / 'tools/tech_audit'))
    import stock_strings as S
    s = S.parse_csf(S.big_entry(KWGAME.parent / 'Lang-english/1.2/patch2.big', 'cnc3.csf'))
    out = {k: s[k] for k in ('name:gdiairsupport', 'desc:gdiairsupport', 'type:gdiairsupport', 'name:nodairsupport', 'desc:nodairsupport', 'type:nodairsupport')}
    (AF / 'kw_strings.json').write_text(json.dumps(out, indent=1))


def main():
    AF.mkdir(parents=True, exist_ok=True)
    if '--convert-author' in sys.argv:   # steps 1-3 already done: redo the conversion, the binary stream and the source edits
        out, kw, kwn = closure()
        kept = convert(out['recompile'])
        bins = binary(out['binary'], kw, kwn)
        author(kept, bins)
        print(chr(10).join(LOG)); return
    if '--author-only' in sys.argv:   # steps 1-5 already done: redo only the source edits from their outputs
        out = json.loads((AF / 'closure.json').read_text())
        kept = sorted(f'{d.name}:{x.stem}' for d in (AF / 'tw').iterdir() for x in d.glob('*.xml'))
        bins = [a['name'] for a in read_manifest(str(AF / 'bin/kw_airfield.manifest'))[1]]
        author(kept, bins)
        print(chr(10).join(LOG)); return
    extract()
    out, kw, kwn = closure()
    decompile(out['recompile'], kw, kwn)
    kept = convert(out['recompile'])
    bins = binary(out['binary'], kw, kwn)
    kw_strings()
    author(kept, bins)
    print('\n'.join(LOG))


if __name__ == '__main__':
    main()
