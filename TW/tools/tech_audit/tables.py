"""Render the per-tech and per-unit tables of docs/TECH_AUDIT.md from audit.json."""
import json, sys, re
A = json.load(open(sys.argv[1])); T = A['tech']; W = json.load(open(sys.argv[2]))
rows = A['rows']
FACTION = {'GDI': 'GDI', 'NOD': 'Nod', 'Alien': 'Scrin'}
# verdicts decided in the audit (keys: tech id)
TECH_NOTE = {  # B-08: the owner decided every item the B-07 audit left open
    'Upgrade_FSC_NODElectromagneticPlating': ('icon shared (kept)', "Uses GDI's Adaptive Armor icon; the owner chose to keep it (B-08). Now on 25 Nod units (tech-coverage proposal N1-N4)."),
    'Upgrade_FSC_NODRedTiberiumCore': ('icon shared (kept)', 'Uses the Tiberium Core Missiles icon; the owner chose to keep it (B-08).'),
    'Upgrade_OverlordsBlessing': ('icon kept', 'Uses `Button_BlueTibCatalyst`; the owner chose to keep it (B-08).'),
    'Upgrade_OverlordsCalling': ('icon kept', 'Uses `Button_Upgrade_OverlordsBlessing`; the owner chose to keep it (B-08).'),
    'Upgrade_GDIArmoryRailgunTech': ('icon ok', 'Icon is the stock Rail Guns art, not the Sniper icon (B-07; `reports/b07/railgun-icons.png`).'),
    'Upgrade_NODDisruptionModules': ('ok (tower blocked)', 'B-08: real on the Harvester, Terror Drone and Phantom (stealth). The Firestorm Disruption Tower cannot be decompiled, so it is not edited and its text no longer claims the tech (DECISIONS.md).'),
    'Upgrade_NODChemicalPlantBlueTibCore': ('ok', 'B-08: removed from the Power Plant and Saboteur texts (owner decision); the Power Plant still shows the icon (icons were not in scope).'),
    'Upgrade_GDIBattleDrone': ('ok', 'Real through the repair drones; the Combat Engineer spawns the MRT drone, so its text is true (B-08; the audit now walks spawned drones).'),
    'Upgrade_GDIHEAmmo': ('ok', 'B-08: removed from the Kodiak text (owner decision); added to the Zone Commando text, where it is real.'),
}
def nm(u): return T[u]['name'] or u
def affected(u):
    return sorted(r['unit'] for r in rows if u in r['real'])
def effect_kinds(u):
    k = set()
    for r in rows:
        for e in r['real'].get(u, []):
            k.add(re.sub(r'\[.*', '', e.split('@')[0]))
    return ', '.join(sorted(k)) or '-'
out = ['| Tech | Researched at | Icon | Text (upgrade description) | Real effect (modules) | Units really affected | Verdict | Fix |', '|---|---|---|---|---|---|---|---|']
for u in sorted(T, key=lambda x: (nm(x).lower())):
    t = T[u]
    if u.startswith('Upgrade_MultifunctionUpgradeCenter'):
        continue
    imgs = sorted({b.get('image') for b in t['buttons'].values() if b and b.get('image')}) or [t['icon'] or '-']
    aff = affected(u)
    verdict, note = TECH_NOTE.get(u, ('ok' if aff else 'no unit effect (structure/power/ability tech)', ''))
    fix = '-'
    if u == 'Upgrade_FSC_NODElectromagneticPlating': fix = 'Centurion now shows its icon (was a second Charged Particle Beams).'
    if u == 'Upgrade_GDIArmoryRailgunTech': fix = 'Added "Rail Guns (Tech Center)" to 8 unit texts and to the Tech Center research list.'
    if u in ('Upgrade_ThermobaricMissiles', 'Upgrade_CeramicPlating', 'Upgrade_CeramicArmor', 'Upgrade_SonicRepulsionField'): fix = 'Texts said "(Tank Armory)"; it is researched at the Tech Center. Corrected everywhere.'
    if u == 'Upgrade_TiberiumInfusion': fix = 'Added to 9 Nod infantry texts and to the Secret Shrine research list.'
    if u == 'Upgrade_BlackHandBlackTemplarsUpgrade': fix = 'Added to the Militant, Rocket Militant and Confessor texts.'
    if u == 'Upgrade_NODDozerBlades': fix = 'Added to the Raider Tank and Reckoner texts and to the Operations Center research list.'
    if u == 'Upgrade_NODEmpBurst': fix = 'Added to the Operations Center research list.'
    if u == 'Upgrade_FirehawkStratofighterBooster': fix = 'Added to the Airfield research list.'
    desc = (t['desc'] or '-').replace('|', '/').replace('\\n', ' ')
    out.append(f"| {nm(u)} (`{u}`) | {', '.join(W.get(u, [])) or '-'} | `{', '.join(imgs)}` | {desc[:160]} | {effect_kinds(u)} | {len(aff)}: {', '.join(aff[:12])}{' ...' if len(aff) > 12 else ''} | {verdict} | {fix if fix != '-' else (note or '-')} |")
open(sys.argv[3], 'w', encoding='utf-8').write('\n'.join(out) + '\n')
# per-unit
U = ['| Unit | Side | Tech icons shown | Techs in its text | Techs with a real effect | Verdict |', '|---|---|---|---|---|---|']
for r in rows:
    real = [nm(u) for u in r['real']]
    disp = [nm(u) for u in r['display']]
    txt = [d['text'] for d in r['desc_upgrades']]
    v = []
    if len(r['display']) != len(set(r['display'])): v.append('DUPLICATE ICON (fixed)')
    bad = [nm(u) for u in r['display'] if u not in r['real']]
    if bad and not r['researches']: v.append('icon without effect on the unit: ' + ', '.join(bad))
    if not v: v.append('ok')
    U.append(f"| `{r['unit']}` | {FACTION.get(r['side'], r['side'])} | {', '.join(disp) or '-'} | {', '.join(txt) or '-'} | {', '.join(sorted(real)) or '-'} | {'; '.join(v)} |")
open(sys.argv[4], 'w', encoding='utf-8').write('\n'.join(U) + '\n')
print(len(out) - 2, 'techs;', len(U) - 2, 'units')
