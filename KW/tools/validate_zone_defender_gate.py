"""The Zone Defenders need what the Zone Lancers and Zone Enforcers need: the Orbital Command Uplink (Defensive), the GDI
Defensive Crawler's research (Upgrade_FSC_GDIOrbitalCommandUplink_Infantry), and no structure such as the Space Command Uplink.

Checked twice: in the authored source (each squad's GameDependency), and in the compiled candidate stream, where the gate is a
name hash inside each GameObject (the upgrade's hash present, the Space Command Uplink's absent).

    python tools/validate_zone_defender_gate.py      ->  reports/zone-defender-gate.json
"""
from pathlib import Path
import json, re, struct, sys
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]; B = F / '_Build'
sys.path.insert(0, str(F / 'tools'))
from stream_io import load_selected
from manifest import read_manifest

SQUADS = {'GDIZoneDefenderSquad': 'GameObject_GDIZoneDefenderSquad.xml',
          'FSC_GDIZoneLancerSquad': 'GameObject_GDIZoneLancerSquad.xml',
          'FSC_GDIZoneEnforcerSquad': 'GameObject_GDIZoneEnforcerSquad.xml'}
UPLINK = 'Upgrade_FSC_GDIOrbitalCommandUplink_Infantry'
STRUCTURE = 'GDISpaceCommandUplink'


def source_gate(f):
    deps = re.findall(r'<GameDependency\b[^>]*>(.*?)</GameDependency>', (B / 'source/assets' / f).read_text(encoding='utf-8'), re.S)
    assert len(deps) == 1, (f, len(deps))
    return (re.findall(r'<RequiredObject>\s*(\S+?)\s*</RequiredObject>', deps[0]),
            re.findall(r'<NeededUpgrade>\s*(\S+?)\s*</NeededUpgrade>', deps[0]))


def main():
    checks = []
    def chk(ok, what):
        checks.append(dict(passed=bool(ok), check=what)); print('PASS' if ok else 'FAIL', what)
    gates = {u: source_gate(f) for u, f in SQUADS.items()}
    chk(all(g == ([], [UPLINK]) for g in gates.values()), 'source: all three squads need only %s (%s)' % (UPLINK, gates))
    man = B / 'candidate/data/static_mod.manifest'
    ids = {}
    for p in [*sorted((B / 'reference/KW').glob('*.manifest')), man]:
        for a in read_manifest(p)[1]: ids[a['name']] = int(a['instance_id'], 16)
    up, st = struct.pack('<I', ids['UpgradeTemplate:' + UPLINK]), struct.pack('<I', ids['GameObject:' + STRUCTURE])
    _, objs = load_selected(man, lambda a: a['name'] in {'GameObject:' + u for u in SQUADS})
    found = {a['name'].split(':', 1)[1]: (a['bin'].count(up), a['bin'].count(st)) for a in objs}
    chk(set(found) == set(SQUADS), 'compiled: all three squads are in the candidate stream')
    chk(all(v == (1, 0) for v in found.values()), 'compiled: each squad holds the uplink once and the Space Command Uplink never (%s)' % found)
    passed = all(c['passed'] for c in checks)
    (F / 'reports/zone-defender-gate.json').write_text(json.dumps(dict(passed=passed, checks=checks), indent=1))
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())
