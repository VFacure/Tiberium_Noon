"""TW 1.0.2, data build compile-112-079: the Zone Defenders need the Defensive Orbital Uplink.

The owner's call: Zone Defenders (GDIZoneDefenderSquad) have the same requirement as Zone Lancers and Zone Enforcers, the
Orbital Command Uplink (Defensive), researched by the GDI Defensive Crawler (Upgrade_FSC_GDIOrbitalCommandUplink_Infantry),
instead of the Space Command Uplink structure that 0.1.10 gave them (docs/BALANCE_0.1.10.md, section 4). Only the unit's
GameDependency changes: its queues, producers, command sets, cost and everything else stay as shipped. The Kane's Wrath edition
already gates the unit this way.

One-time authoring tool, the decompile-and-recompile recipe of the earlier data builds: it decompiles the shipped copy from the
078 stream into _Build/source/assets (so the source equals what ships), compiles a CONTROL against the shipped stream, applies
the edit and compiles the NEW build. Log: reports/author-zd-079.json.
    python author_zd_079.py
"""
import json, re, shutil, subprocess
from inventory import B
from stream_io import load
from verify_b07_067 import decompile

SRC = B / 'source'
PREV = B / 'compile-112-078/release-root/data/mod.manifest'
TWBUILD = B / 'tools/runner/TwBuild.exe'
UNIT = 'GDIZoneDefenderSquad'
PEERS = ('FSC_GDIZoneLancerSquad', 'FSC_GDIZoneEnforcerSquad')
SOURCE = 'GameObject_GDIZoneDefenderSquad.xml'
OLD_GATE = 'GDISpaceCommandUplink'
NEW_GATE = 'Upgrade_FSC_GDIOrbitalCommandUplink_Infantry'
DEP = re.compile(r'(?P<indent>[ \t]*)<GameDependency\b[^>]*>(?P<body>.*?)</GameDependency>', re.S)
UNITS = [UNIT]


def gate(xml):
    """The unit's top-level GameDependency: (required objects, needed upgrades)."""
    deps = DEP.findall(xml)
    assert len(deps) == 1, ('one GameDependency expected', len(deps))
    body = deps[0][1]
    return (re.findall(r'<RequiredObject>\s*(\S+?)\s*</RequiredObject>', body),
            re.findall(r'<NeededUpgrade>\s*(\S+?)\s*</NeededUpgrade>', body))


def edit(unit, xml):
    assert unit == UNIT, unit
    assert gate(xml) == ([OLD_GATE], []), ('the shipped gate is not the Space Command Uplink', gate(xml))
    m = DEP.search(xml)
    ind = m.group('indent')
    inner = re.search(r'\n([ \t]*)<RequiredObject>', m.group('body')).group(1)
    # The same requirement the Lancer and Enforcer carry: one NeededUpgrade. The opening tag is kept as the decompiler writes
    # it (its three empty default attributes), so the source reads back exactly as compiled.
    open_tag = m.group(0)[:m.group(0).index('>') + 1]
    new = open_tag + '\n' + inner + '<NeededUpgrade>' + NEW_GATE + '</NeededUpgrade>\n' + ind + '</GameDependency>'
    xml = xml[:m.start()] + new + xml[m.end():]
    assert gate(xml) == ([], [NEW_GATE])
    return xml, dict(gate_before=dict(required_object=[OLD_GATE]), gate_after=dict(needed_upgrade=[NEW_GATE]))


def compile_(tag, out):
    mini = SRC / ('mod_zd_%s.xml' % tag)
    mini.write_text('<?xml version="1.0"?>\n<AssetDeclaration xmlns="uri:ea.com:eala:asset">\n  <Includes>\n'
                    '    <Include type="reference" source="global.xml" />\n    <Include type="reference" source="static.xml" />\n'
                    '    <Include type="all" source="assets/%s" />\n  </Includes>\n</AssetDeclaration>\n' % SOURCE, encoding='utf-8')
    try:
        if out.exists(): shutil.rmtree(out)
        out.mkdir(parents=True)
        # The shipped stream is the base manifest, so every reference resolves to its real type.
        r = subprocess.run([str(TWBUILD), str(mini), str(out), 'mod.manifest,' + str(PREV)], capture_output=True, text=True,
                           cwd=str(TWBUILD.parent), creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        (B / 'reports' / ('author-zd-079-%s.log' % tag)).write_text(r.stdout + r.stderr, encoding='utf-8')
        assert r.returncode == 0 and 'RESULT True' in r.stdout, (tag, r.stdout[-1500:], r.stderr[-800:])
    finally:
        mini.unlink(missing_ok=True)
        subprocess.run(['git', 'checkout', '-q', '--', 'tools/runner/stringhashes.xml'], cwd=str(B),
                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))


def main():
    _, a = load(PREV)
    O = {x['name']: x for x in a}
    peers = {p: gate(decompile(O['GameObject:' + p], PREV)) for p in PEERS}
    assert all(g == ([], [NEW_GATE]) for g in peers.values()), ('the Lancer and Enforcer gate changed', peers)
    orig = decompile(O['GameObject:' + UNIT], PREV)
    (SRC / 'assets' / SOURCE).write_text(orig, encoding='utf-8', newline='')
    compile_('control', B / 'compile-112-079-control')
    new, info = edit(UNIT, orig)
    (SRC / 'assets' / SOURCE).write_text(new, encoding='utf-8', newline='')
    compile_('new', B / 'compile-112-079')
    log = {UNIT: dict(info, source=SOURCE), 'peers': {p: dict(needed_upgrade=g[1]) for p, g in peers.items()}}
    (B / 'reports/author-zd-079.json').write_text(json.dumps(log, indent=2))
    print(json.dumps(log, indent=1))


if __name__ == '__main__':
    main()
