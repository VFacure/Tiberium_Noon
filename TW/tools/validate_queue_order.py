"""Validate the build queue order (owner's order of 2026-11-21).

Every build queue (a LogicCommandSet with UNIT_BUILD commands) must list its units as a subsequence of the faction's master order
(`_Build/tools/queue_master.py`), and no non-vanilla unit may come before a vanilla one. A reduced or partial queue keeps the relative
order of the full one. Also checked: no command twice in one set, every unit command in a queue names a unit the master order knows.

Input: a folder with decompiled LogicCommandSet/ and LogicCommand/ XML (the SageRecover decompile of the stream, or the 'merged'
work folder of b12_prepare.py), optionally overlaid with the source files of _Build/source/assets (the static, pre-compile check).

    python tools/validate_queue_order.py <decompile-folder> [--overlay]     exit 1 on a violation
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TW = HERE.parent
sys.path.insert(0, str(TW / '_Build/tools'))
import queue_master as QM  # noqa: E402

VANILLA = set(json.loads((TW / '_Build/reports/b12/vanilla-units.json').read_text()))
UNIT_TYPES = ('UNIT_BUILD',)


def _cmd_tags(text):
    for m in re.finditer(r'<LogicCommand\b([^>]*)>(.*?)</LogicCommand>|<LogicCommand\b([^>]*?)/>', text, re.S):
        a = m.group(1) if m.group(1) is not None else m.group(3)
        body = m.group(2) or ''
        cid = re.search(r'\bid="([^"]+)"', a)
        typ = re.search(r'\bType="([^"]*)"', a)
        o = re.search(r'<Object>([^<]*)</Object>', body) or re.search(r'\bObject="([^"]*)"', a)
        if cid:
            yield cid.group(1), (typ.group(1) if typ else None, o.group(1) if o else None)


def parse_commands(folder, overlay):
    cmds = {}
    for p in (Path(folder) / 'LogicCommand').glob('*.xml'):
        cmds.update(_cmd_tags(p.read_text(encoding='utf-8')))
    if overlay:
        for p in (TW / '_Build/source/assets').glob('LogicCommand_*.xml'):
            cmds.update(_cmd_tags(p.read_text(encoding='utf-8')))
    return cmds


def parse_sets(folder, overlay):
    sets = {}
    for p in (Path(folder) / 'LogicCommandSet').glob('*.xml'):
        t = p.read_text(encoding='utf-8')
        sets[p.stem] = re.findall(r'<Cmd>([^<]*)</Cmd>', t)
    if overlay:
        for p in (TW / '_Build/source/assets').glob('LogicCommandSet_*.xml'):
            t = p.read_text(encoding='utf-8')
            for m in re.finditer(r'<LogicCommandSet\b[^>]*?\bid="([^"]+)"[^>]*>(.*?)</LogicCommandSet>', t, re.S):
                sets[m.group(1)] = re.findall(r'<Cmd>([^<]*)</Cmd>', m.group(2))
    return sets


def validate(folder, overlay=False):
    cmds = parse_commands(folder, overlay)
    sets = parse_sets(folder, overlay)
    bad, checked = [], 0
    for cs, lst in sorted(sets.items()):
        if len(set(lst)) != len(lst):
            bad.append((cs, 'a command is listed twice', [c for c in lst if lst.count(c) > 1]))
        units = [cmds[c][1] for c in lst if c in cmds and cmds[c][0] in UNIT_TYPES and cmds[c][1]]
        if len(units) < 2:
            continue
        checked += 1
        unknown = [u for u in units if QM.base(u) not in QM.RANK]
        if unknown:
            bad.append((cs, 'unit not in the master order', unknown))
            continue
        ranks = [QM.rank(u) for u in units]
        for i in range(1, len(units)):
            if ranks[i] < ranks[i - 1]:
                bad.append((cs, 'breaks the master order', f'{units[i - 1]} before {units[i]}'))
        # a vanilla unit after an added unit of the same faction
        by_side = {}
        for u in units:
            s = 'GDI' if QM.base(u) in QM.GDI else 'NOD' if QM.base(u) in QM.NOD else 'ALIEN' if QM.base(u) in QM.ALIEN else 'MUTANT'
            by_side.setdefault(s, []).append(u)
        for s, us in by_side.items():
            first_added = next((i for i, u in enumerate(us) if QM.base(u) not in VANILLA), None)
            if first_added is not None:
                late = [u for u in us[first_added:] if QM.base(u) in VANILLA]
                if late:
                    bad.append((cs, 'a vanilla unit after an added unit', f'{s}: {us[first_added]} before {late}'))
    return bad, checked, len(sets)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    bad, checked, n = validate(sys.argv[1], '--overlay' in sys.argv)
    print(f'{n} command sets, {checked} build queues checked, {len(bad)} violations')
    for b in bad:
        print('VIOLATION', *b)
    raise SystemExit(1 if bad else 0)


if __name__ == '__main__':
    main()
