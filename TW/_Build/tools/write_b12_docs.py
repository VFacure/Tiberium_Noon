"""Writes docs/BALANCE_0.1.10.md and docs/QUEUE_ORDER.md from reports/author-b12-072.json (B-12)."""
import json
from inventory import B
import queue_master as QM
A = json.loads((B / 'reports/author-b12-072.json').read_text(encoding='utf-8'))
I = json.loads((__import__('b12_lib').WORK / 'index.json').read_text())
LC = I['LC']
D = A['doc']
def sec(k): return '\n'.join('- ' + x for x in D.get(k, [])) + '\n'
dmg = json.loads((__import__('b12_lib').WORK / 'dmg.json').read_text())
rows = ''.join(f"| {c} | LASER {v['laser_pct']}% / BLAST {v['blast_pct']}% | {v['lancer_old_dps']} | {v['lancer_new_dps']} | " for c, v in dmg['classes'].items())
d2 = json.loads((__import__('b12_lib').WORK / 'dmg2.json').read_text())['per_class']
tab = '| Armour class | mean resistance (units the player can build) | Lancer DPS before | Lancer DPS after (x0.8) | Defender DPS after | gap |\n|---|---|---|---|---|---|\n'
for c, v in dmg['classes'].items():
    p = d2.get(c)
    tab += f"| {c} | LASER {v['laser_pct']}% / BLAST {v['blast_pct']}% | {v['lancer_old_dps']} | {v['lancer_new_dps']} | {p['defender_new_dps'] if p else 'cannot hit'} | {str(p['gap_pct'])+'%' if p else 'impossible: the Zone Defender cannot attack aircraft (AntiMask ANTI_GROUND), the Lancer can'} |\n"
bal = f"""# Balance and queue changes, TW 0.1.9 (the owner's lists of 2026-11-21; file name follows the shared 0.1.10 doc name)

Data build `compile-112-072` on top of 0.1.8 (`compile-112-071`). Every edited asset is based on the SageRecover decompile of the shipped 0.1.8 stream
(or of stock for stock assets) and the edit applied; `_Build/tools/verify_b12_072.py` decompiles shipped and new and diffs them: only the lines below differ.
Authoring: `_Build/tools/author_b12_072.py` (+ `_queues`, `_misc`, `run_b12_072.py`), build `build_b12_072.py`, log `_Build/reports/author-b12-072.txt`.

## 1 and 3. Damage types, Lancer x0.8, Defender equalised
Effective damage per second per armour class (armour templates of every unit the player can build; Zone Lancer 2 members, 4 s cycle; Zone Defender 4 members, 2.55 s cycle):

{tab}
Per-class equality is reached with mutually exclusive `DamageScalarDetails` (one base damage, one scalar per class). The calls: Defender base damage is anchored on vehicles; infantry and
structures get their own scalars; Tiberium-based targets keep the shipped 1.5x (infantry, vehicles) and 50:35 (structures) ratios. Resistances apply on top, as in the table.
{sec('B3')}
## 2. Dropship Bay = Defensive Crawler
{sec('Q2')}
## 4. GDI Barracks
`GDIBarracksCommandSet` already carried the Zone Defender and Zone Commando buttons (the Zone Commando also works: it needs the Space Command Uplink structure). The Zone Defender
was dead there because it needed a crawler-only research. Call: it now needs the Space Command Uplink structure like the Zone Commando; the crawler roster still lists it
(a crawler-only player now needs the structure too, as for the Commando). TW has no subfactions, so there are no aliases.
{sec('B4')}
## 5. Numbers
{sec('B5')}
Call: "GDI Resonator" is the Thunderhead's laser resonator weapon, the only GDI weapon the game calls a resonator.

## 6. Combat Support Airfields
NOT DONE in TW 0.1.9. See the report in `DECISIONS.md` (B-12 item 6): the KW airfield needs 323 KW-only assets (245 meshes) and two KW objects that do not compile in the TW schema.

## 7. Walls
{sec('Q7')}
## 8. Power Plant AI prop-up silos
Checked in TW: both opening OCLs (`FR_OCL_SelectInitialCrawlerGDI`, `FR_OCL_SelectInitialCrawlerNOD`, fired by the Power Plant dispatch `FR_OpeningCrawlerDispatch*` and by `FR_AIController*`) create two
silos (`GDITiberiumSilo` / `NODTiberiumSilo`) next to the crawlers (B-07). No defect in TW; nothing changed.

## 9. Construction range of the crawlers (halved)
{sec('B9')}
## 10. Mission names back to stock
{sec('B10')}
## 11. Loading screen (TW only)
`Rebuild_Tiberium_Noon.py` no longer ships the base's `data/aptui/loadscreen.*` (bin, imp, manifest, relo, version) and `data/aptui/aptsource/loadscreen.swf`, so the stock loading screen
(1.0 Apt.big, patch5 `loadscreen_5`) takes over. `loadscreencampaign.*` and `loadscreenimage.*` are untouched.

## Second list
### A. Mammoth Tank MK.II and the Eiffel
`FSC_GDIMammothTank_EP1` ("Mammoth Tank MK.II") and `FSC_NODEiffel` ("Eiffel"; there is no unit named Mammoth Mk IV or another Eiffel). Powers that deliver them: `FSC_SpecialPowerGDIRainingMammoths`
(Advanced Battle Lab) and `FSC_SpecialPowerNODDrillerPodSummonEiffel` (Temple): both wired (command, special power, OCL, object) in the data. The Uplink techs stay: other units still need each of them.
{sec('QA')}{sec('BA')}
### B. Mantis
{sec('QB')}{sec('BB')}
### C. Epics in the hubs
{sec('QC')}
### D. Scrin
{sec('QD')}{sec('BD')}
### E. Rhino and Thunderhead
{sec('QE')}{sec('BE')}
### Text
{sec('BT')}
"""
(B.parent / 'docs/BALANCE_0.1.10.md').write_text(bal, encoding='utf-8')
def u(c):
    l = LC.get(c)
    return l['obj'] if l and l['type'] == 'UNIT_BUILD' else None
q = ['# Build queue order (TW 0.1.9)', '', 'One master order per faction; every queue lists its units as a subsequence of it; vanilla (stock Tiberium Wars) units first, then ours;',
     'inside each block: infantry, vehicles light to heavy, aircraft. Validator: `tools/validate_queue_order.py` (run on the decompile of the stream by `verify_b12_072.py`).',
     'The master lists are in `_Build/tools/queue_master.py`; vanilla = `_Build/reports/b12/vanilla-units.json`.', '']
for n, lst in (('GDI', QM.GDI), ('NOD', QM.NOD), ('Scrin', QM.ALIEN), ('Mutants', QM.MUTANT)):
    q += [f'## Master order {n}', '', ', '.join(f'`{x}`' for x in lst), '']
q += ['## Before and after, every queue that changed (units only; other buttons keep their kind and order)', '']
for cs in sorted(A['queues_after']):
    b = [u(c) for c in A['queues_before'][cs] if u(c)]; a = [u(c) for c in A['queues_after'][cs] if u(c)]
    if A['queues_before'][cs] != A['queues_after'][cs]:
        q += [f'### {cs}', f'- before: {", ".join(b)}', f'- after: {", ".join(a)}', '']
(B.parent / 'docs/QUEUE_ORDER.md').write_text('\n'.join(q), encoding='utf-8')
print('docs written')
