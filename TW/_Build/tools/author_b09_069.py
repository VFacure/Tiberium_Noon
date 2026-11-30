"""B-09 (TW 0.1.6, data build compile-112-069): the Zone Trooper jump-jet fumes on the Zone Lancer and the Zone Enforcer.

B-08 gave both units the Zone Trooper's jump jets (jumpjets_b08.py) but wrote their two jump draw states with the animation
only, so they jump without the thruster fire and the smoke trail the Zone Trooper shows. This tool adds the stock Zone Trooper
particle systems to those states, unchanged, on the matching bones of each model (no new art, no new FX):

  State_JumpJetInitiate   GDIZTJumpStartDist, GDIZTJumpStartFire                    on the thruster bone
  State_JumpJetJumping    GDIZTFireDust, GDIZTFireDist, GDIZTFireFire               on the thruster bone
                          GDIZTJumpTrailFire, GDIZTJumpTrailSmoke (the trail)       on B_SPINE2

The Zone Trooper (stock GDIZoneTrooper draw) puts these on Main_Thrstr_R/L (thrusters) and ZT_SPINE2 (trail). The Lancer's
skeleton FSC_GUS_INFANTRYT_SKL and the Enforcer's FSC_GUS_INFANTRYS_SKL have no Main_Thrstr bones; they have B_SPINE2 (the
same spine bone as ZT_SPINE2), the Lancer has its jet pack bone T_BACKPACK and the Enforcer a bone made for this, FXJUMPJET01.
One thruster bone each, so the thruster FX are attached once instead of twice (left and right).

One-time authoring tool: it edits _Build/source in place and asserts the state it starts from.
    python author_b09_069.py          # log in reports/author-b09-069.txt
Docs: docs/JUMP_JET_FUMES.md.
"""
from inventory import B

SRC = B / 'source/assets'
NL = '\n'
INITIATE = ('GDIZTJumpStartDist', 'GDIZTJumpStartFire')
THRUST = ('GDIZTFireDust', 'GDIZTFireDist', 'GDIZTFireFire')
TRAIL = ('GDIZTJumpTrailFire', 'GDIZTJumpTrailSmoke')
TRAIL_BONE = 'B_SPINE2'
UNITS = (  # (source file, object id, skeleton file, thruster bone)
    ('GameObject_GDIZoneLancer.xml', 'FSC_GDIZoneLancer', 'W3DHierarchy_GUS_INFANTRYT_SKL.xml', 'T_BACKPACK'),
    ('GameObject_GDIZoneEnforcer.xml', 'FSC_GDIZoneEnforcer', 'W3DHierarchy_GUS_INFANTRYS_SKL.xml', 'FXJUMPJET01'),
)
LOG = []


def psb(bone, fx, ind):
    return (ind + '<ParticleSysBone BoneName="%s" FXParticleSystemTemplate="%s" PersistID="0" FollowBone="True" '
            'OnlyIfOnWater="False" OnlyIfOnLand="False" />' % (bone, fx) + NL)


def add_fx(text, state, fx_bones, oid):
    k = text.index('StateName="%s"' % state)
    assert text.count('StateName="%s"' % state) == 1, (oid, state)
    a = text.rfind('<AnimationState', 0, k)
    e = text.index('</AnimationState>', k)
    assert 'ParticleSysBone' not in text[a:e], (oid, state, 'already has FX')
    ls = text.rfind(NL, 0, e) + 1           # the line of </AnimationState>
    ind = text[ls:e] + '  '
    add = ''.join(psb(b, f, ind) for b, f in fx_bones)
    LOG.append('%s %s: + %s' % (oid, state, ', '.join('%s@%s' % (f, b) for b, f in fx_bones)))
    return text[:ls] + add + text[ls:]


def main():
    for fn, oid, skl, thr in UNITS:
        bones = (SRC / skl).read_text(encoding='utf-8')
        for b in (thr, TRAIL_BONE):
            assert 'Pivot Name="%s"' % b in bones, (skl, b)
        p = SRC / fn
        t = p.read_text(encoding='utf-8')
        assert t.count('<GameObject ') == 1 and 'id="%s"' % oid in t
        t = add_fx(t, 'State_JumpJetInitiate', [(thr, f) for f in INITIATE], oid)
        t = add_fx(t, 'State_JumpJetJumping', [(thr, f) for f in THRUST] + [(TRAIL_BONE, f) for f in TRAIL], oid)
        p.write_text(t, encoding='utf-8', newline='')
    (B / 'reports/author-b09-069.txt').write_text(NL.join(LOG) + NL, encoding='utf-8')
    print(NL.join(LOG))


if __name__ == '__main__':
    main()
