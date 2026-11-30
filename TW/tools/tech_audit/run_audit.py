"""Re-run the tech audit end to end on a built data stream (B-08 driver for the B-07 scripts).

    python run_audit.py <work folder> [mod manifest]

1. Decompiles the mod stream (default: _Build/compile-112-068/release-root/data/mod.manifest) with SageRecover:
   GameObject, UpgradeTemplate, LogicCommand, LogicCommandSet, UnitAbilityButtonTemplateStore -> <work>/d066/xml
2. Reads the stock static streams read-only from the game install (1.0 and patches 1.1-1.9, RefPack-decompressed into
   <work>/stock) and decompiles the same types, newest patch winning -> <work>/dstock/xml
3. extract.py over stock (stock.json) and over stock overlaid by the mod (merged.json); stock strings (stock_strings.json)
4. audit.py with the shipped data/mod.str -> <work>/audit/audit.json; report.py prints every finding.
The folder names d066/dstock are the ones the B-07 scripts use; d066 holds whatever stream is audited.
"""
import os, shutil, subprocess, sys, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TW = HERE.parents[1]
sys.path.insert(0, str(TW / '_Build/tools'))
from stream_io import load, write  # noqa: E402
from addon_io import catalog  # noqa: E402
from verify_balance_066 import REFS, R  # noqa: E402
import stock_strings  # noqa: E402

TYPES = ('GameObject', 'UpgradeTemplate', 'LogicCommand', 'LogicCommandSet', 'UnitAbilityButtonTemplateStore')
STOCK = [('1.0', 'StaticStream.big', 'static_common'), ('1.1', 'patch1.big', 'static_common_1'), ('1.5', 'patch5.big', 'static_common_5'),
         ('1.6', 'patch6.big', 'static_common_6'), ('1.7', 'patch7.big', 'static_common_7'), ('1.8', 'patch8.big', 'static_common_8'),
         ('1.9', 'patch9.big', 'static_common_9')]


def unrefpack(d):
    if d[1] != 0xfb or d[0] not in (0x10, 0x90):
        return d
    big = d[0] & 0x80
    size = int.from_bytes(d[2:6] if big else d[2:5], 'big'); i = 6 if big else 5
    out, n = bytearray(), len(d)
    while i < n:
        b0 = d[i]
        if b0 < 0x80:
            b1 = d[i + 1]; i += 2; lit = b0 & 3; cnt = ((b0 & 0x1c) >> 2) + 3; off = ((b0 & 0x60) << 3) + b1 + 1
        elif b0 < 0xc0:
            b1, b2 = d[i + 1], d[i + 2]; i += 3; lit = (b1 >> 6) & 3; cnt = (b0 & 0x3f) + 4; off = ((b1 & 0x3f) << 8) + b2 + 1
        elif b0 < 0xe0:
            b1, b2, b3 = d[i + 1], d[i + 2], d[i + 3]; i += 4; lit = b0 & 3; cnt = ((b0 & 0x0c) << 6) + b3 + 5; off = ((b0 & 0x10) << 12) + (b1 << 8) + b2 + 1
        elif b0 < 0xfc:
            i += 1; lit = ((b0 & 0x1f) + 1) * 4; out += d[i:i + lit]; i += lit; continue
        else:
            i += 1; lit = b0 & 3; out += d[i:i + lit]; break
        if lit:
            out += d[i:i + lit]; i += lit
        s = len(out) - off
        if off >= cnt:
            out += out[s:s + cnt]
        else:
            for k in range(cnt):
                out.append(out[s + k])
    assert len(out) == size, (len(out), size)
    return bytes(out)


def decompile(manifest, names, out):
    out = Path(out); tmp = out.parent / (out.name + '_tmp')
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp / 'xml')
    (tmp / 'in.tsv').write_text(''.join(n + chr(9) + n.replace(':', '/') + '.xml' + chr(10) for n in names))
    base = str(manifest)[:-len('.manifest')]
    args = [str(R / 'SageRecover.exe'), str(R / 'Games/Tiberium Wars.xml')] + [base + '.' + e for e in ('manifest', 'bin', 'imp', 'relo')] + [str(tmp / 'in.tsv'), str(tmp / 'xml')] + REFS
    subprocess.run(args, capture_output=True, text=True, cwd=str(R))
    zipfile.ZipFile(tmp / 'xml.zip').extractall(out)
    shutil.rmtree(tmp, ignore_errors=True)


def main():
    W = Path(sys.argv[1]); W.mkdir(parents=True, exist_ok=True)
    M = Path(sys.argv[2]) if len(sys.argv) > 2 else TW / '_Build/compile-112-068/release-root/data/mod.manifest'
    _, dep = load(M)
    shutil.rmtree(W / 'd066', ignore_errors=True)
    decompile(M, [a['name'] for a in dep if a['name'].split(':')[0] in TYPES], W / 'd066/xml')
    game = stock_strings.GAME / 'Core'
    if not (W / 'dstock/xml').exists():
        for v, big, stem in STOCK:
            d = W / 'stock' / v; d.mkdir(parents=True, exist_ok=True)
            rows = {r['name'].replace(chr(92), '/'): r for r in catalog(game / v / big)}
            with open(game / v / big, 'rb') as f:
                for e in ('manifest', 'bin', 'imp', 'relo'):
                    r = rows['data/%s.%s' % (stem, e)]; f.seek(r['offset'])
                    (d / ('%s.%s' % (stem, e))).write_bytes(unrefpack(f.read(r['size'])))
        for v, big, stem in STOCK:  # oldest first, newer patches overwrite
            m = W / 'stock' / v / (stem + '.manifest')
            _, a = load(m)
            decompile(m, [x['name'] for x in a if x['bin'] and x['name'].split(':')[0] in TYPES], W / 'dstock/xml')
    shutil.rmtree(W / 'merged', ignore_errors=True)
    shutil.copytree(W / 'dstock/xml', W / 'merged')
    shutil.copytree(W / 'd066/xml', W / 'merged', dirs_exist_ok=True)
    (W / 'audit').mkdir(exist_ok=True)
    py = sys.executable
    subprocess.run([py, str(HERE / 'extract.py'), str(W / 'dstock/xml'), str(W / 'audit/stock.json')], check=True)
    subprocess.run([py, str(HERE / 'extract.py'), str(W / 'merged'), str(W / 'audit/merged.json')], check=True)
    import json
    (W / 'audit/stock_strings.json').write_text(json.dumps(stock_strings.load(), ensure_ascii=False), encoding='utf-8')
    env = dict(os.environ, AUDIT_WORK=str(W))
    subprocess.run([py, str(HERE / 'audit.py'), str(M.parent / 'mod.str')], check=True, env=env)
    subprocess.run([py, str(HERE / 'report.py'), str(W / 'audit/audit.json'), 'print'], check=True)


if __name__ == '__main__':
    main()
