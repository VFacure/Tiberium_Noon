"""C-48 (TW data build compile-112-075) verifier: the Battleship Bombard and nothing else.

    python verify_c48_075.py            writes reports/verify-c48-075.json, exit 1 on any FAIL

  diff     exactly the assets the author logged differ between the shipped 074 stream and 075: the button store changed, the command and the
           set new; every other asset is byte-identical
  set      GDIBattleshipCommandSet reads exactly the author's after list (decoded from the compiled table), Bombard right after the stance button
  command  Command_BattleshipBombard references SpecialPowerTemplate SpecialPower_BattleshipSpotTargetBombard, which the stream (or stock) holds
"""
import json, struct, sys
from pathlib import Path
from inventory import B, R, read_manifest
from stream_io import load, key

A = json.loads((B / 'reports/author-c48-075.json').read_text(encoding='utf-8'))
res = {}


def check(name, ok, **info):
    res[name] = dict(passed=bool(ok), **info); print(('PASS ' if ok else 'FAIL ') + name, json.dumps(info)[:300])


F = ['bin', 'imp', 'relo', 'references', 'type_hash']
_, a74 = load(B / 'compile-112-074/release-root/data/mod.manifest'); _, a75 = load(B / 'compile-112-075/release-root/data/mod.manifest')
n74 = {a['name']: a for a in a74}; n75 = {a['name']: a for a in a75}
changed = sorted(n for n in n74 if n in n75 and any(n74[n][f] != n75[n][f] for f in F))
added = sorted(set(n75) - set(n74)); removed = sorted(set(n74) - set(n75))
check('diff', changed == ['UnitAbilityButtonTemplateStore:UnitAbilityButtonTemplateStore_FS'] and added == ['LogicCommand:Command_BattleshipBombard', 'LogicCommandSet:GDIBattleshipCommandSet'] and not removed,
      changed=changed, added=added, removed=removed, untouched=len(n74) - len(changed))
ids = {}
for p in sorted((R / 'references/TW').glob('*.manifest')):
    for a in read_manifest(p)[1]: ids[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
for a in a75: ids[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
a = n75['LogicCommandSet:GDIBattleshipCommandSet']
k, p = struct.unpack_from('<II', a['bin'], 4)
cmds = [ids[tuple(a['references'][struct.unpack_from('<I', a['bin'], p + 4 * i)[0]])].split(':', 1)[1] for i in range(k)]
want = A['queue_sets_changed']['GDIBattleshipCommandSet']['after']
check('set', cmds == want and cmds[1] == 'Command_BattleshipBombard', got=cmds, want=want)
refs = {ids.get(tuple(r), '?') for r in n75['LogicCommand:Command_BattleshipBombard']['references']}
known = set(ids.values())
check('command', refs == {'SpecialPowerTemplate:SpecialPower_BattleshipSpotTargetBombard'} and 'SpecialPowerTemplate:SpecialPower_BattleshipSpotTargetBombard' in known, refs=sorted(refs))
(B / 'reports/verify-c48-075.json').write_text(json.dumps(res, indent=1)); ok = all(r['passed'] for r in res.values()); print('ALL PASS' if ok else 'FAILED'); sys.exit(0 if ok else 1)
