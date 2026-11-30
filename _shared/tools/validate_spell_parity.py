"""C-45: spell parity between the Tiberium Wars and Kane's Wrath editions of Tiberium Noon (docs/SPELL_PARITY.md).

    python _shared/tools/validate_spell_parity.py [--strict] [--tw <mod.manifest>] [--kw <static_mod.manifest>]

A spell is
  * a SIDEBAR power: a SpecialPowerTemplate listed in the player spell book (GameObject:PlayerSpellBook), or
  * an ABILITY button: a command that fires a special power, on a command set of the Noon roster (compared by command id), and
  * a HOSTED power (the sidebar powers' hosts, and every unit/structure ability): a SpecialPowerTemplate referenced by an object a player can
    build (an object some LogicCommand builds, which is itself in a command set), or by the hidden per-faction power stores.
Objects of the subfactions (Steel Talons, ZOCOM, Black Hand, Marked of Kane, Reaper-17, Traveler-59: stock KW subfaction content, not part of the
Noon roster in either game, owner order C-45 item 3), the KW AI/campaign machinery (FR_AI*, MetaGame*) and the campaign spell books are left out
in both games.

The check fails (exit 1) when any spell is present in one game and not the other, except the OPEN GAPS listed in
_shared/docs/spell_parity_exceptions.json, each with its reason; they are printed. `--strict` also fails while any open gap remains.
Writes _shared/docs/spell_parity_report.json (both inventories, the differences, the open gaps).
"""
import sys, re, json
from pathlib import Path
sys.dont_write_bytecode = True
P = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(P / 'KW/tools'))
from manifest import read_manifest

TW_STOCK = P / '_assets/resonance-unpacked/Unpack/references/TW'
KW_STOCK = P / 'KW/_Build/reference/KW'
SUBFACTION = re.compile(r'^(SteelTalons|ZOCOM|BlackHand|MarkedOfKane|MOK|Reaper17|Traveler59)')
SYSTEM = re.compile(r'^(FR_|MG_|MetaGame|FSC_CampaignSpellBook)')
SET_SKIP = re.compile(r'^(AllUnitsConstruct_CommandSet|PlayerSpellBookCommandSet|FSC_CampaignSpellBook|FR_AI|SteelTalons|ZOCOM|BlackHand|MarkedOfKane|MOK|Reaper17|Traveler59|.*MetaHive|.*MetaGame)')  # not production queues of the Noon roster in skirmish


def ver(p):
    m = re.match(r'(\d+)\.(\d+)_', p.name); return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def build(stock, mod):
    ids, asset = {}, {}
    paths = stock + [mod]
    for p in paths:
        for a in read_manifest(p)[1]: ids[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
    for p in paths:
        for a in read_manifest(p)[1]: asset[a['name']] = [ids.get(tuple(r), '?') for r in a['references']]
    return asset


def inventory(g):
    book = {x.split(':', 1)[1] for x in g['GameObject:PlayerSpellBook'] if x.startswith('SpecialPowerTemplate:')}
    in_set = {c for k, v in g.items() if k.startswith('LogicCommandSet:') and not SET_SKIP.match(k.split(':', 1)[1])
              for c in v if c.startswith('LogicCommand:')}
    playable = set()
    for c in in_set:
        for r in g.get(c, []):
            if r.startswith('GameObject:'): playable.add(r.split(':', 1)[1])
    playable |= {k.split(':', 1)[1] for k in g if k.startswith('GameObject:') and k.endswith('PowerStore')}
    hosted = {}
    for o in playable:
        if SUBFACTION.match(o) or SYSTEM.match(o): continue
        for r in g.get('GameObject:' + o, []):
            if r.startswith('SpecialPowerTemplate:'): hosted.setdefault(r.split(':', 1)[1], set()).add(o)
    abil = {}
    for k, v in g.items():
        if not k.startswith('LogicCommandSet:') or SET_SKIP.match(k.split(':', 1)[1]): continue
        for c in v:
            if c.startswith('LogicCommand:') and any(r.startswith('SpecialPowerTemplate:') for r in g.get(c, [])): abil.setdefault(c.split(':', 1)[1], set()).add(k.split(':', 1)[1])
    return book, hosted, abil


def main():
    args = sys.argv[1:]
    twm = Path(args[args.index('--tw') + 1]) if '--tw' in args else next(p for p in (P / 'TW/_Build/compile-112-075/release-root/data/mod.manifest', P / 'TW/_Build/compile-112-074/release-root/data/mod.manifest') if p.exists())
    kwm = Path(args[args.index('--kw') + 1]) if '--kw' in args else P / 'KW/_Build/candidate/data/static_mod.manifest'
    T = build(sorted((p for p in TW_STOCK.glob('*static_common*.manifest') if '_l_' not in p.name), key=ver), twm)
    K = build(sorted((p for p in KW_STOCK.glob('*static_common*.manifest') if '_l_' not in p.name), key=ver), kwm)
    tb, th, ta = inventory(T); kb, kh, ka = inventory(K)
    exc = json.loads((P / '_shared/docs/spell_parity_exceptions.json').read_text(encoding='utf-8'))
    open_gaps = {e['spell']: e for e in exc['open_gaps']}
    diff = {'sidebar_tw_only': sorted(tb - kb), 'sidebar_kw_only': sorted(kb - tb), 'hosted_tw_only': sorted(set(th) - set(kh)), 'hosted_kw_only': sorted(set(kh) - set(th)),
            'abilities_tw_only': sorted(set(ta) - set(ka)), 'abilities_kw_only': sorted(set(ka) - set(ta))}
    unlisted = {k: [s for s in v if s not in open_gaps] for k, v in diff.items()}
    stale = sorted(s for s in open_gaps if all(s not in v for v in diff.values()))
    report = {'tw_manifest': str(twm), 'kw_manifest': str(kwm), 'sidebar': {'tw': len(tb), 'kw': len(kb)}, 'hosted': {'tw': len(th), 'kw': len(kh)}, 'abilities': {'tw': len(ta), 'kw': len(ka)}, 'differences': diff,
              'open_gaps': [dict(open_gaps[s], where=[k for k, v in diff.items() if s in v]) for s in open_gaps if any(s in v for v in diff.values())],
              'stale_exceptions': stale, 'unlisted_differences': unlisted,
              'hosted_by': {'tw': {s: sorted(o) for s, o in th.items()}, 'kw': {s: sorted(o) for s, o in kh.items()}}}
    (P / '_shared/docs/spell_parity_report.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
    print('sidebar powers: TW %d, KW %d; hosted powers: TW %d, KW %d; ability buttons: TW %d, KW %d' % (len(tb), len(kb), len(th), len(kh), len(ta), len(ka)))
    for k, v in diff.items():
        for s in v: print('  %-18s %-44s %s' % (k, s, ('OPEN GAP: ' if open_gaps[s].get('kind') == 'open_gap' else 'explained, not a gap: ') + open_gaps[s]['reason'][:90] if s in open_gaps else 'UNLISTED'))
    bad = any(unlisted.values()) or bool(stale)
    if stale: print('stale exceptions (no longer a difference, remove them):', stale)
    if '--strict' in args and any(g.get('kind') == 'open_gap' for g in report['open_gaps']): bad = True
    print('FAILED: a spell is in only one game' if bad else 'PASS: %d open gaps, %d explained difference(s) that are not player spells' % (sum(g.get('kind') == 'open_gap' for g in report['open_gaps']), sum(g.get('kind') != 'open_gap' for g in report['open_gaps'])))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
