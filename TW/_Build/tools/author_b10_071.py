"""B-10 (TW 0.1.8, data build compile-112-071): jump-jet fumes for the WHOLE flight.

The shipped Zone Trooper jump particle systems stop long before the unit lands:

  GDIZTJumpTrailFire, GDIZTJumpTrailSmoke   SystemLifetime 45 frames (1.5 s at 30 fps)   -> trail lasts 1.5 s
  GDIZTFireDust, GDIZTFireDist, GDIZTFireFire  SystemLifetime 1 frame, BurstDelay 0     -> ONE burst, then nothing

The units attach them with FollowBone in State_JumpJetJumping, so the emitters die by themselves while the unit is still in the
air. This tool overrides those five stock templates (same ids, so every unit that uses them gets the fix: Zone Trooper, Zone
Defender, Zone Lancer, Zone Enforcer, Commando) with the same art and shaders and a longer emission:

  trail (Fire, Smoke)   SystemLifetime 45 -> 270 (x6, 9 s); emission per frame is unchanged
  thrusters (3)         SystemLifetime 1 -> 270 and BurstDelay 0 -> 8 frames, so the one burst repeats about every quarter second

State_JumpJetInitiate systems (GDIZTJumpStart*) are the take-off burst and stay as shipped. The draw states, bones and the
GameObjects are not touched. Emission ends with the draw state: the bone-attached systems are destroyed when the unit leaves
State_JumpJetJumping, so the 270 is a ceiling and not a fixed trail time.

One-time authoring tool. It decompiles the five stock templates from the shipped 070 stream, writes them to
_Build/source/assets as FXParticleSystemTemplate_<id>.xml (unedited) and compiles a CONTROL, then applies the edit and compiles
the NEW build. mod.xml gets the five Include lines. Log: reports/author-b10-071.json.
    python author_b10_071.py
"""
import json, re, shutil, subprocess, sys
from inventory import B
from stream_io import load
from verify_b07_067 import decompile

SRC = B / 'source'
PREV = B / 'compile-112-070/release-root/data/mod.manifest'
IDS = ['GDIZTJumpTrailFire', 'GDIZTJumpTrailSmoke', 'GDIZTFireDust', 'GDIZTFireDist', 'GDIZTFireFire']
TRAIL = IDS[:2]
TRAIL_LIFE = 270   # 45 x 6
THRUST_LIFE = 270
THRUST_BURST_DELAY = 8
TWBUILD = B / 'tools/runner/TwBuild.exe'
BASELINE = B / 'baseline/data/mod.manifest'


def edit(i, xml):
    new, n = re.subn(r'SystemLifetime="\d+"', 'SystemLifetime="%d"' % (TRAIL_LIFE if i in TRAIL else THRUST_LIFE), xml)
    assert n == 1, i
    if i not in TRAIL:
        new, n = re.subn(r'(<BurstDelay\s+Type=")CONSTANT("\s+Low=")0("\s+High=")0(")', r'\g<1>CONSTANT\g<2>%d\g<3>%d\g<4>' % (
            THRUST_BURST_DELAY, THRUST_BURST_DELAY), new)
        assert n == 1, (i, 'BurstDelay')
    return new


def compile_(tag, out):
    mini = SRC / ('mod_b10_%s.xml' % tag)
    inc = ''.join('    <Include type="all" source="assets/FXParticleSystemTemplate_%s.xml" />\n' % i for i in IDS)
    mini.write_text('<?xml version="1.0"?>\n<AssetDeclaration xmlns="uri:ea.com:eala:asset">\n  <Includes>\n'
                    '    <Include type="reference" source="global.xml" />\n    <Include type="reference" source="static.xml" />\n'
                    + inc + '  </Includes>\n</AssetDeclaration>\n', encoding='utf-8')
    try:
        if out.exists(): shutil.rmtree(out)
        out.mkdir(parents=True)
        r = subprocess.run([str(TWBUILD), str(mini), str(out), 'mod.manifest,' + str(BASELINE)], capture_output=True, text=True, cwd=str(TWBUILD.parent))
        (B / 'reports' / ('author-b10-071-%s.log' % tag)).write_text(r.stdout + r.stderr, encoding='utf-8')
        assert r.returncode == 0, (tag, r.stdout[-800:], r.stderr[-800:])
    finally:
        mini.unlink(missing_ok=True)


def main():
    _, a = load(PREV)
    O = {x['name']: x for x in a}
    orig = {}
    for i in IDS:
        t = decompile(O['FXParticleSystemTemplate:' + i], PREV)
        orig[i] = t
        (SRC / 'assets' / ('FXParticleSystemTemplate_%s.xml' % i)).write_text(t, encoding='utf-8', newline='')
    compile_('control', B / 'compile-112-071-control')
    log = {}
    for i in IDS:
        new = edit(i, orig[i])
        (SRC / 'assets' / ('FXParticleSystemTemplate_%s.xml' % i)).write_text(new, encoding='utf-8', newline='')
        log[i] = {'SystemLifetime': (re.search(r'SystemLifetime="(\d+)"', orig[i]).group(1), re.search(r'SystemLifetime="(\d+)"', new).group(1)),
                  'BurstDelay': ('0', str(THRUST_BURST_DELAY)) if i not in TRAIL else 'unchanged'}
    mod = SRC / 'mod.xml'
    mt = mod.read_text(encoding='utf-8')
    anchor = '    <Include type="all" source="assets/GameObject_GDIZoneLancer.xml" />\n'
    assert mt.count(anchor) == 1 and 'FXParticleSystemTemplate_GDIZT' not in mt
    mod.write_text(mt.replace(anchor, anchor + ''.join('    <Include type="all" source="assets/FXParticleSystemTemplate_%s.xml" />\n' % i for i in IDS)), encoding='utf-8', newline='')
    compile_('new', B / 'compile-112-071')
    (B / 'reports/author-b10-071.json').write_text(json.dumps(log, indent=2))
    print(json.dumps(log, indent=1))


if __name__ == '__main__':
    main()
