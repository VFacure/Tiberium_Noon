"""B-08 item 4 (used by author_b08_068.py): jump jets for the Zone Lancer and the Zone Enforcer.

The Zone Defender already has the Zone Trooper's jump jets (the same squad and member modules and the same stock command set,
GDIZoneTrooperSquadCommandSet), so it needs nothing. The Zone Lancer and Zone Enforcer get the same modules, copied unchanged
from the shipped Zone Trooper (same special powers, same jump weapon ZoneTrooperFireJumpJets, same timings), and the same two
stock buttons. Neither model has the Zone Trooper's jump animations, so their member draws reuse the model's own airborne
(FLYA) animation and, for the Enforcer, its landing (JMP3) animation; no new art.
"""
import re

NL = chr(10)
TAB = chr(9)
JJ_SQUAD = ('6BCF5013', '31CCCE23', 'C2EE2FDA', '7216D329', 'E4FE2772', '747D3711', '3F02602F')  # GDIZoneTrooperSquad modules
JJ_MEMBER = ('6BCF5013', '31CCCE23', '3F02602F')  # GDIZoneTrooper modules
JJ_CMDS = ('Command_ZoneTrooperSquadGetToJumpJetRange', 'Command_ZoneTrooperSquadFireJumpJets')  # the stock Zone Trooper buttons


def zt_modules(work, oid, ids):
    t = (work / 'x067/GameObject' / (oid + '.xml')).read_text(encoding='utf-8')
    a = t.index('<Behaviors>') + len('<Behaviors>')
    beh = t[a:t.index(NL + TAB * 2 + '</Behaviors>')]
    i3 = TAB * 3
    got = {}
    for b in re.finditer('(?m)^' + i3 + r'<(\w+)\b.*?(?:/>|>.*?^' + i3 + r'</\1>)', beh, re.S):
        i = re.search(r'id="([^"]+)"', b.group(0)).group(1)
        if i in ids:
            assert i not in got, (oid, i)
            got[i] = b.group(0)
    assert set(got) == set(ids), (oid, set(ids) - set(got))
    return [got[i] for i in ids]


def anim_state(name, cond, anim, mode, ind):
    return (ind + '<AnimationState ParseCondStateType="PARSE_NORMAL" ConditionsYes="%s" StateName="%s" EnteringStateFX="" '
            'FrameForPristineBonePositions="0" ShareAnimation="False" AllowRepeatInRandomPick="False" SimilarRestart="False">' % (cond, name) + NL +
            ind + '  <Animation AnimationName="%s" AnimationMode="%s" Distance="0" AnimationBlendTime="5" AnimationSpeedFactorMin="1" '
            'AnimationSpeedFactorMax="1" WeaponTimingOrdering="PRIMARY_WEAPON" WeaponTimingSlotID="1" AnimationPriority="1" FadeBeginFrame="-1" '
            'FadeEndFrame="-1" AnimationMustCompleteBlend="False" UseWeaponTiming="False" FadingIn="False" />' % (anim, mode) + NL +
            ind + '</AnimationState>' + NL)


def main(Obj, LOG, WORK, SRC, find_def):
    sq, mem = zt_modules(WORK, 'GDIZoneTrooperSquad', JJ_SQUAD), zt_modules(WORK, 'GDIZoneTrooper', JJ_MEMBER)
    for squad, member, fly, land in (('FSC_GDIZoneLancerSquad', 'FSC_GDIZoneLancer', 'FSC_GUS_INFANTRYT_FLYA', None),
                                     ('FSC_GDIZoneEnforcerSquad', 'FSC_GDIZoneEnforcer', 'FSC_GUS_INFANTRYS_FLYA', 'FSC_GUS_INFANTRYS_JMP3')):
        o = Obj('GameObject', squad)
        for i in JJ_SQUAD:
            assert 'id="%s"' % i not in o.blk, (squad, i)
        assert 'JumpJet' not in o.blk
        o.add_behaviors(NL.join(sq), 'the Zone Trooper squad jump-jet modules ' + ' '.join(JJ_SQUAD))
        if squad == 'FSC_GDIZoneEnforcerSquad':
            o.sub('CommandSet="FSC_GenericInfantryCallForTransportCommandSet"', 'CommandSet="FSC_GDIZoneEnforcerSquadCommandSet"', 1,
                  'CommandSet -> FSC_GDIZoneEnforcerSquadCommandSet (new: the generic set plus the jump-jet buttons)')
        o.save()
        o = Obj('GameObject', member)
        for i in JJ_MEMBER:
            assert 'id="%s"' % i not in o.blk, (member, i)
        o.add_behaviors(NL.join(mem), 'the Zone Trooper member jump-jet modules ' + ' '.join(JJ_MEMBER))
        k = o.blk.index('StateName="STATE_stunned_flailing"')
        a = o.blk.rfind('<AnimationState', 0, k)
        ls = o.blk.rfind(NL, 0, a) + 1
        ind = o.blk[ls:a]
        st = anim_state('State_JumpJetInitiate', 'SPECIAL_WEAPON_ONE UNPACKING', fly, 'ONCE', ind) + anim_state('State_JumpJetJumping', 'SPECIAL_WEAPON_ONE PACKING', fly, 'LOOP', ind)
        if land:
            st += anim_state('State_AboutToLand', 'ABOUT_TO_HIT', land, 'ONCE', ind)
        o.blk = o.blk[:ls] + st + o.blk[ls:]
        o.log('draw: jump-jet animation states (%s%s)' % (fly, ', ' + land if land else ''))
        o.save()
    o = Obj('LogicCommandSet', 'FSC_GDIZoneLancerSquadCommandSet')
    first = '<Cmd>Command_GDICallForTransportInfantry</Cmd>'
    o.sub(first, first + ''.join(NL + '    <Cmd>%s</Cmd>' % c for c in JJ_CMDS), 1, 'Cmds + ' + ', '.join(JJ_CMDS))
    o.save()
    p = SRC / 'assets/LogicCommandSet_FSC_GDIZoneEnforcerSquadCommandSet.xml'
    assert not p.exists() and not find_def('LogicCommandSet', 'FSC_GDIZoneEnforcerSquadCommandSet')
    cmds = ['Command_GDICallForTransportInfantry'] + list(JJ_CMDS) + ['Command_Stop', 'Command_AttackMove']
    p.write_text("<?xml version='1.0' encoding='utf-8'?>" + NL + '<AssetDeclaration xmlns="uri:ea.com:eala:asset">' + NL +
                 '  <LogicCommandSet id="FSC_GDIZoneEnforcerSquadCommandSet">' + NL + ''.join('    <Cmd>%s</Cmd>' % c + NL for c in cmds) +
                 '  </LogicCommandSet>' + NL + '</AssetDeclaration>' + NL, encoding='utf-8', newline='')
    mod = SRC / 'mod.xml'
    mt = mod.read_text(encoding='utf-8')
    anchor = '    <Include type="all" source="assets/LogicCommandSet_GDIZoneLancerSquadCommandSet.xml" />' + NL
    assert anchor in mt
    mod.write_text(mt.replace(anchor, anchor + '    <Include type="all" source="assets/LogicCommandSet_FSC_GDIZoneEnforcerSquadCommandSet.xml" />' + NL), encoding='utf-8', newline='')
    LOG.append('LogicCommandSet FSC_GDIZoneEnforcerSquadCommandSet created (FSC_GenericInfantryCallForTransportCommandSet plus %s)' % ', '.join(JJ_CMDS))
