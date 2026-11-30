"""C-48 (TW 0.1.12, data build compile-112-075): the Battleship Bombard ability, the last open spell-parity gap (_shared/docs/SPELL_PARITY.md).

One-time authoring tool. Run from a clean source tree (`git checkout -- TW/_Build/source` restores it):

    python author_c48_075.py

What KW has and TW lacked (found by _shared/tools/validate_spell_parity.py): the ability button `Command_BattleshipBombard`, first slot of
`GDIBattleshipCommandSet`. The call in C-45's note ("the Conqueror Battleship's Bombard needs the unit ported") was wrong: the Conqueror
Battleship (AlienConquerorBattleship, its weapons, art and audio) is already in TW; the Bombard is not one of its abilities in either game
(its set, AlienBattleshipCommandSet, is identical in TW and KW). The command belongs to GDIBattleshipCommandSet, which carries the
spotter-targeted Battleship Bombard (SpecialPower_BattleshipSpotTargetBombard: present in TW and already in its player spell book). TW's copy of the set
carried only the intro variant. So no unit is ported: the command (SPECIAL_POWER, the same options as TW's Command_SpotTargetBombard) and its
button (the same targeted-power button as Command_SpotTargetBombard) are added and the command goes on GDIBattleshipCommandSet after the stance
button (additive: nothing TW had is removed).

Log: reports/author-c48-075.txt, build input: reports/author-c48-075.json.
"""
import json, re, sys
from b12_lib import *
import b12_lib as L
from inventory import B

CHANGES = {}
CMD = '''<?xml version="1.0" encoding="utf-8"?>
<AssetDeclaration xmlns="uri:ea.com:eala:asset">
	<LogicCommand
		id="Command_BattleshipBombard"
		Type="SPECIAL_POWER"
		Options="NEED_TARGET_ALLY_OBJECT">
		<SpecialPower>SpecialPower_BattleshipSpotTargetBombard</SpecialPower>
	</LogicCommand>
</AssetDeclaration>'''
BUTTON = '''      <TargetedSpecialPowerButton Id="Command_BattleshipBombard" RadiusCursor="TargetingDecalBombardSpottedTarget">
        <State Image="Button_AbilitySpotTargetBombard" Title="Name:AbilitySpotTargetBombard" Description="Desc:AbilitySpotTargetBombard" />
      </TargetedSpecialPowerButton>
'''


def main():
    r = L.git('status', '--porcelain', '--', 'TW/_Build/source'); assert r.returncode == 0 and not r.stdout.strip(), ('_Build/source is not clean:\n' + r.stdout[:400])
    t = merged_text('LogicCommandSet', 'GDIBattleshipCommandSet'); old = cs_cmds(t)
    assert 'Command_BattleshipBombard' not in old and old[0] == 'Command_StanceDrillDown', old
    new = old[:1] + ['Command_BattleshipBombard'] + old[1:]
    put('LogicCommandSet', 'GDIBattleshipCommandSet', cs_with(t, new), 'C-48 Battleship Bombard on the GDI Battleship set')
    CHANGES['GDIBattleshipCommandSet'] = {'before': old, 'after': new}
    put('LogicCommand', 'Command_BattleshipBombard', CMD, 'C-48 the KW ability command (new in TW)')
    p = SRC / 'assets/UnitAbilityButtonTemplateStore_UnitAbilityButtonTemplateStore_FS.xml'
    s = p.read_text(encoding='utf-8')
    anchor = re.search(r'[ \t]*<TargetedSpecialPowerButton Id="Command_SpotTargetBombard"[^\n]*\n.*?</TargetedSpecialPowerButton>\r?\n', s, re.S); assert anchor and 'Command_BattleshipBombard' not in s
    nl = '\r\n' if '\r\n' in anchor.group(0) else '\n'
    p.write_text(s[:anchor.end()] + BUTTON.replace('\n', nl) + s[anchor.end():], encoding='utf-8', newline='')
    L.LOG.append('UnitAbilityButtonTemplateStore:UnitAbilityButtonTemplateStore_FS rebased on the source, then edited [%s] C-48 Bombard button' % p.name)
    out = {'removed': [], 'text_edits': {}, 'text_delete': [], 'binary': [], 'queue_sets_changed': CHANGES, 'doc': L.LOG}
    (B / 'reports/author-c48-075.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
    (B / 'reports/author-c48-075.txt').write_text('\n'.join(L.LOG) + '\n', encoding='utf-8')
    print(len(L.LOG), 'source edits'); print('\n'.join(L.LOG))


if __name__ == '__main__':
    main()
