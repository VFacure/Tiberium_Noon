"""Shared helpers for B-12 (TW 0.1.9, data build compile-112-072): the authoring tool, the build tool and the verifier all use these.

Rule of the authoring: every asset the edit touches is BASED ON THE DECOMPILE OF THE SHIPPED 0.1.8 STREAM (stock for stock assets the
mod does not carry): the 'merged' work folder written by `b12_prepare.py` (x071 = SageRecover decompile of every asset of the shipped
071 stream, dstock = the stock 1.0-1.9 decompile, merged = stock overlaid by x071). The source file of an edited asset is replaced by
that decompile with the edit applied (the B-08 'rebase'), so nothing but the edit travels, even where the source compile differs from
the shipped object. Assets the source does not define become new override files, included from mod.xml.
"""
import os, re, subprocess
from pathlib import Path
from inventory import B

SRC = B / 'source'
ASSETS = SRC / 'assets'
MOD = SRC / 'mod.xml'
LOG = []

WORK = Path(os.environ.get('B12_WORK') or (Path(os.environ['LOCALAPPDATA']) / 'Temp/claude/b12'))
MERGED = WORK / 'merged'

TYPES = ['GameObject', 'WeaponTemplate', 'LogicCommand', 'LogicCommandSet', 'UpgradeTemplate', 'SpecialPowerTemplate', 'ObjectCreationList',
         'AIStrategicStateDefinition', 'AIPersonalityDefinition', 'AIBudgetStateDefinition', 'SkirmishOpeningMove', 'ArmorTemplate',
         'AttributeModifier', 'UnitAbilityButtonTemplateStore', 'ExperienceLevelTemplate', 'InGameUISettings', 'DamageFX']
_TAG = re.compile(r'<(%s)\b[^>]*?\bid="([^"]+)"' % '|'.join(TYPES))
_IDX = None


def source_index():
    """(Type, id) -> source file, over the files mod.xml really includes."""
    global _IDX
    if _IDX is None:
        _IDX = {}
        inc = re.findall(r'<Include type="all" source="([^"]+)"', MOD.read_text(encoding='utf-8'))
        for p in inc:
            f = SRC / p
            if not f.exists():
                continue
            t = f.read_text(encoding='utf-8')
            for m in _TAG.finditer(t):
                _IDX.setdefault((m.group(1), m.group(2)), f)
    return _IDX


def merged_path(typ, oid):
    return MERGED / typ / (oid + '.xml')


def merged_text(typ, oid):
    p = merged_path(typ, oid)
    assert p.exists(), ('no decompile of', typ, oid)
    return p.read_text(encoding='utf-8')


def _block_re(typ, oid):
    return re.compile(r'[ \t]*<%s\b[^>]*?\bid="%s"[^>]*?(?:/>|>.*?</%s>)[ \t]*\r?\n?' % (typ, re.escape(oid), typ), re.S)


def put(typ, oid, text, note=''):
    """Place `text` (a whole decompiled AssetDeclaration with one asset) as the source of (typ, oid)."""
    idx = source_index()
    f = idx.get((typ, oid))
    if f is None:
        f = ASSETS / ('%s_%s.xml' % (typ, oid))
        assert not f.exists(), f
        f.write_text(text, encoding='utf-8', newline='')
        mt = MOD.read_text(encoding='utf-8')
        line = '    <Include type="all" source="assets/%s" />\n' % f.name
        assert line not in mt
        k = mt.rindex('  </Includes>')
        MOD.write_text(mt[:k] + line + mt[k:], encoding='utf-8', newline='')
        idx[(typ, oid)] = f
        LOG.append(f'{typ}:{oid} NEW source file {f.name} {note}')
        return
    cur = f.read_text(encoding='utf-8')
    if f.name == '%s_%s.xml' % (typ, oid) and f.parent == ASSETS:   # a one-asset file of its own
        f.write_text(text, encoding='utf-8', newline='')
    else:  # several assets in one file: replace only this asset's block
        m = re.search(r'<%s\b[^>]*?\bid="%s"' % (typ, re.escape(oid)), cur)
        assert m, (typ, oid, f)
        body = re.search(r'<%s\b.*?</%s>' % (typ, typ), text, re.S).group(0)
        a = cur.rfind('\n', 0, m.start()) + 1
        e = cur.index('</%s>' % typ, m.start()) + len('</%s>' % typ)
        f.write_text(cur[:a] + '  ' + body + cur[e:], encoding='utf-8', newline='')
    LOG.append(f'{typ}:{oid} rebased on the shipped decompile, then edited [{f.name}] {note}')


def remove(typ, oid, note=''):
    """Drop an asset from the source (the build drops it from the stream). Returns True when the source held it."""
    idx = source_index()
    f = idx.pop((typ, oid), None)
    LOG.append(f'{typ}:{oid} REMOVED {note}')
    if f is None:
        return False
    cur = f.read_text(encoding='utf-8')
    if f.name == '%s_%s.xml' % (typ, oid) and f.parent == ASSETS:
        mt = MOD.read_text(encoding='utf-8')
        line = '    <Include type="all" source="assets/%s" />\n' % f.name
        assert mt.count(line) == 1, f
        MOD.write_text(mt.replace(line, ''), encoding='utf-8', newline='')
        f.unlink()
    else:
        cur2, n = _block_re(typ, oid).subn('', cur)
        assert n == 1, (typ, oid)
        f.write_text(cur2, encoding='utf-8', newline='')
    return True


def edit(typ, oid, fn, note=''):
    t = merged_text(typ, oid)
    t2 = fn(t)
    assert t2 != t, ('edit changed nothing', typ, oid)
    put(typ, oid, t2, note)
    return t2


def sub1(t, old, new, n=1, what=''):
    assert t.count(old) == n, (what, old, t.count(old), n)
    return t.replace(old, new)


def subre(t, pat, rep, n=1, flags=re.S, what=''):
    t2, k = re.subn(pat, rep, t, flags=flags)
    assert k == n, (what, pat, k, n)
    return t2


# ----------------------------------------------------------------------------------------------------- command sets
CMD_RE = re.compile(r'[ \t]*<Cmd>([^<]*)</Cmd>[ \t]*\r?\n?')


def cs_cmds(t):
    return [m.group(1) for m in CMD_RE.finditer(t)]


def cs_with(t, cmds):
    """The command set text with its <Cmd> list replaced by `cmds` (the rest of the text is kept)."""
    ms = list(CMD_RE.finditer(t))
    assert ms, 'no <Cmd>'
    a, e = ms[0].start(), ms[-1].end()
    sample = ms[0].group(0)
    ind = sample[:len(sample) - len(sample.lstrip())]
    nl = '\r\n' if '\r\n' in sample else '\n'
    return t[:a] + ''.join('%s<Cmd>%s</Cmd>%s' % (ind, c, nl) for c in cmds) + t[e:]


def git(*a):
    return subprocess.run(['git', *a], capture_output=True, text=True, cwd=str(B.parent.parent))
