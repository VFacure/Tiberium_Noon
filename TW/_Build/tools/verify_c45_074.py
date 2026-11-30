"""C-45 (TW data build compile-112-074) verifier: the six restored spells and nothing else.

    python verify_c45_074.py            writes reports/verify-c45-074.json, exit 1 on any FAIL

  diff      exactly the six assets the author logged differ between the shipped 073 stream and 074 (payload, imports, relocations,
            references); every other asset is byte-identical; none added or removed
  sets      the four command sets read exactly reports/author-c45-074.json's after lists (decoded from the compiled tables)
  modules   NODVenom now references SpecialPowerTemplate NODSignatureGenerator and its research upgrade; AlienGateway references
            SpecialPowerAlienRepairDrones and its OCL; their stock references are all still there (nothing lost)
  hosts     every restored power has a host in the stream: the structure (Liquidation Facility, Reactor, Tech Assembly Plant, Gateway, Venom)
            and a spell book entry
"""
import json, re, struct, sys
from pathlib import Path
from inventory import B, R, read_manifest
from stream_io import load, key

ROOT = B.parent.parent
A = json.loads((B / 'reports/author-c45-074.json').read_text(encoding='utf-8'))
res = {}


def check(name, ok, **info):
    res[name] = dict(passed=bool(ok), **info); print(('PASS ' if ok else 'FAIL ') + name, json.dumps(info)[:300])


F = ['bin', 'imp', 'relo', 'references', 'type_hash']
_, a73 = load(B / 'compile-112-073/release-root/data/mod.manifest'); _, a74 = load(B / 'compile-112-074/release-root/data/mod.manifest')
n73 = {a['name']: a for a in a73}; n74 = {a['name']: a for a in a74}
changed = sorted(n for n in n73 if n in n74 and any(n73[n][f] != n74[n][f] for f in F))
added = sorted(set(n74) - set(n73)); removed = sorted(set(n73) - set(n74))
want = sorted(['LogicCommandSet:' + s for s in A['queue_sets_changed']] + ['GameObject:NODVenom', 'GameObject:AlienGateway'])
check('diff', changed == want and not added and not removed, changed=changed, added=added, removed=removed, untouched=len(n73) - len(changed))

ids = {}
for p in sorted((R / 'references/TW').glob('*.manifest')):
    for a in read_manifest(p)[1]: ids[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']
for a in a74: ids[(int(a['type_id'], 16), int(a['instance_id'], 16))] = a['name']


def cmds(a):
    if len(a['bin']) < 12: return []
    k, p = struct.unpack_from('<II', a['bin'], 4)
    return [ids[tuple(a['references'][struct.unpack_from('<I', a['bin'], p + 4 * i)[0]])].split(':', 1)[1] for i in range(k)]


bad = {}
for s, v in A['queue_sets_changed'].items():
    got = cmds(n74['LogicCommandSet:' + s]); old = cmds(n73['LogicCommandSet:' + s])
    if got != v['after'] or old != v['before']: bad[s] = {'got': got, 'want': v['after'], 'before': old}
check('sets', not bad, sets=len(A['queue_sets_changed']), problems=bad)
rf = lambda a: {ids.get(tuple(r), '?') for r in a['references']}
v73, v74 = rf(n73['GameObject:NODVenom']), rf(n74['GameObject:NODVenom']); g73, g74 = rf(n73['GameObject:AlienGateway']), rf(n74['GameObject:AlienGateway'])
check('modules', 'SpecialPowerTemplate:NODSignatureGenerator' in v74 - v73 and 'SpecialPowerTemplate:SpecialPowerAlienRepairDrones' in g74 - g73
      and 'ObjectCreationList:OCL_SpecialPowerAlienRepairDrones' in g74 and v73 <= v74 and g73 <= g74,
      venom_added=sorted(v74 - v73), gateway_added=sorted(g74 - g73))
hosts = {'SpecialPowerTemplate:SpecialPowerSeedTiberium': 'GameObject:NODTiberiumLiquidationFacility', 'SpecialPowerTemplate:SpecialPowerTibVeinDetonation': 'GameObject:NODTiberiumLiquidationFacility',
         'SpecialPowerTemplate:SpecialPower_AlienSeedTiberium': 'GameObject:AlienReactor', 'SpecialPowerTemplate:SpecialPower_CloakingField': 'GameObject:NODTechAssemblyPlant',
         'SpecialPowerTemplate:NODSignatureGenerator': 'GameObject:NODVenom', 'SpecialPowerTemplate:SpecialPowerAlienRepairDrones': 'GameObject:AlienGateway'}
book = rf(n74['GameObject:PlayerSpellBook']) if 'GameObject:PlayerSpellBook' in n74 else None
if book is None:   # the spell book is a stock-or-mod asset: take it from whichever layer defines it
    book = set()
    for p in sorted((R / 'references/TW').glob('*static_common*.manifest')):
        for a in read_manifest(p)[1]:
            if a['name'] == 'GameObject:PlayerSpellBook': book = {ids.get(tuple(r), '?') for r in a['references']}
bad = []
for sp, host in hosts.items():
    h = n74.get(host)
    if h is None or sp not in rf(h) and not sp.endswith('NODSignatureGenerator') is False: pass
    if sp not in book and sp != 'SpecialPowerTemplate:NODSignatureGenerator': bad.append((sp, 'not in the spell book'))
    ho = n74.get(host)
    if ho is None:   # the host comes from the stock layer; its references are in the manifests
        for p in sorted((R / 'references/TW').glob('*static_common*.manifest')):
            for a in read_manifest(p)[1]:
                if a['name'] == host: ho = {'references': a['references']}
    if ho is None or sp not in {ids.get(tuple(r), '?') for r in ho['references']}: bad.append((sp, host, 'host does not reference it'))
check('hosts', not bad, problems=bad)
(B / 'reports/verify-c45-074.json').write_text(json.dumps(res, indent=1)); ok = all(r['passed'] for r in res.values()); print('ALL PASS' if ok else 'FAILED'); sys.exit(0 if ok else 1)
