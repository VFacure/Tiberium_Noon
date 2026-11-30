"""C-35: Tiberium Silo and Scrin Growth Accelerator balance change (the KW port of TW B-05, TW 0.1.3).

Values (before -> after), read from KW's own converted source first:
  GDITiberiumSilo, NODTiberiumSilo: BuildCost 500 -> 1000, BuildTime 5 -> 10, ActiveBody MaxHealth 3000 -> 6000,
                                    AutoDepositUpdate DepositAmount 40 -> 80 per second, MaxSimultaneousOfType 8 -> 2
  AlienSporePod (Growth Accelerator, shown as Terraforming Nexus): AutoDepositUpdate DepositAmount 80 -> 40 per second;
                                    cap stays 4; UpgradeBonusScalar 2 (Overlord's Blessing) stays, so 80 when upgraded.

KW compiles from source, so the change is made in the mapped compile inputs (`_Build/source/kw-converted/render_*.xml`),
like C-25. The frozen accepted source (`_Build/source/assets`, pinned by inputs/tw-golden-index.json) stays untouched;
`reports/balance-c35-approved-fields.json` lists exactly the reviewed field changes, and
validate_gameplay_source_parity.py accepts those and nothing else. The subfaction aliases (Steel Talons, ZOCOM, Black
Hand, Marked of Kane, Reaper-17, Traveler-59) are regenerated from these objects by author_campaign_structure_aliases.py
on every build, so they inherit the change; validate_balance_c35.py proves it in the built stream.

  python tools/author_balance_c35.py          check only (exit 1 if not applied)
  python tools/author_balance_c35.py --write  apply (idempotent; asserts the old value before each edit)
"""
from pathlib import Path
import sys, json, re, collections, xml.etree.ElementTree as E
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
N = 'uri:ea.com:eala:asset'

# object -> [(element tag, attribute, before, after)]
CHANGES = {
    'GDITiberiumSilo': [('GameObject', 'BuildCost', '500', '1000'), ('GameObject', 'BuildTime', '5', '10'),
                        ('GameObject', 'MaxSimultaneousOfType', '8', '2'), ('ActiveBody', 'MaxHealth', '3000', '6000'),
                        ('AutoDepositUpdate', 'DepositAmount', '40', '80')],
    'NODTiberiumSilo': [('GameObject', 'BuildCost', '500', '1000'), ('GameObject', 'BuildTime', '5', '10'),
                        ('GameObject', 'MaxSimultaneousOfType', '8', '2'), ('ActiveBody', 'MaxHealth', '3000', '6000'),
                        ('AutoDepositUpdate', 'DepositAmount', '40', '80')],
    'AlienSporePod': [('AutoDepositUpdate', 'DepositAmount', '80', '40')],
}
# Unchanged on purpose, asserted so a drift is caught.
KEEP = {'AlienSporePod': [('GameObject', 'MaxSimultaneousOfType', '4'), ('GameObject', 'BuildCost', '1500'),
                          ('GameObject', 'BuildTime', '15'), ('ActiveBody', 'MaxHealth', '3000'),
                          ('AutoDepositUpdate', 'UpgradeBonusScalar', '2'),
                          ('AutoDepositUpdate', 'Upgrade', 'Upgrade_OverlordsBlessing'),
                          ('GameObject', 'BuildPlacementTypeFlag', 'TIBERIUM_FIELD')]}


def flat(e, p=''):  # same flattening as validate_gameplay_source_parity.py
    out = {p + '@' + k: v for k, v in e.attrib.items()}; out[p + '#'] = (e.text or '').strip(); seen = collections.Counter()
    for c in e:
        tag = c.tag.split('}')[-1]; j = seen[tag]; seen[tag] += 1; out.update(flat(c, p + '/' + tag + '[' + str(j) + ']'))
    return out


def element(xml, obj):
    return next(e for e in E.fromstring(xml) if e.get('id') == obj)


def main(write):
    ix = json.loads((B / 'inputs/tw-golden-index.json').read_text()); cv = json.loads((B / 'reports/source-conversion-map.json').read_text())
    rows = []; state = {}
    for obj, changes in CHANGES.items():
        rel = ix['GameObject:' + obj]['file']; path = B / cv[rel]
        text = path.read_text(encoding='utf-8'); new = text
        for tag, attr, before, after in changes:
            pat = re.compile(r'(<' + tag + r'\b[^>]*?\s' + attr + r'=")([^"]*)(")')
            hits = pat.findall(new); assert len(hits) == 1, (obj, tag, attr, len(hits))
            cur = hits[0][1]; assert cur in (before, after), (obj, tag, attr, cur)
            new = pat.sub(lambda m: m[1] + after + m[3], new)
        for tag, attr, val in KEEP.get(obj, []):
            hits = re.findall(r'<' + tag + r'\b[^>]*?\s' + attr + r'="([^"]*)"', new); assert hits == [val], (obj, tag, attr, hits)
        state[obj] = 'already applied' if new == text else ('patched' if write else 'not applied')
        if write and new != text: path.write_text(new, encoding='utf-8', newline='')
        # Approved-field rows: frozen accepted source (before) against the patched compile input (after).
        a = flat(element((B / rel).read_bytes(), obj)); b = flat(element(new.encode('utf-8'), obj))
        names = {(t, at) for t, at, _, _ in changes}
        for p in sorted(a.keys() | b.keys()):
            x, y = a.get(p), b.get(p)
            if x == y: continue
            leaf = p.rsplit('/', 1)[-1]; tag = 'GameObject' if p.startswith('@') else leaf.split('[')[0]; attr = p.rsplit('@', 1)[-1]
            if (tag, attr) in names:
                rows.append({'asset': 'GameObject:' + obj, 'path': p, 'before': x, 'after': y,
                             'file': str(path.relative_to(F)), 'state': state[obj]})
    assert len(rows) == sum(len(v) for v in CHANGES.values()), rows
    rep = {'purpose': 'Reviewed C-35 balance change (KW port of TW B-05 / TW 0.1.3): GDI and Nod Tiberium Silo cost, build time, '
                      'health and income doubled, cap 8 -> 2; Scrin Growth Accelerator (AlienSporePod) income 80 -> 40 '
                      '(80 with Overlord\'s Blessing). See docs/BALANCE_CHANGES.md.', 'fields': rows}
    if write: (F / 'reports/balance-c35-approved-fields.json').write_text(json.dumps(rep, indent=1))
    print(json.dumps(state)); return all(s != 'not applied' for s in state.values())


if __name__ == '__main__':
    sys.exit(0 if main('--write' in sys.argv) else 1)
