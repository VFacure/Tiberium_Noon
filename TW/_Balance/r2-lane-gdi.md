# Round 2, GDI lane: upgrade-aware audit

Read-only. Nothing was edited, built, deployed or tested in game. Part 1 is survey; **every proposal is in the last section, "Suggestions (not decisions)"**. Owner decisions of 2026-11-12 are respected: imported units are judged on Firestorm's scale, Arcus stays limited, multirole stays, the $2,000 uplinks stay as the gate, no new tech gates are proposed, LASER/BLAST rows are assumed restored on native armors where a verdict depends on them, port bugs are to be fixed.

**Read this first: what is solid and what is not.**
- Solid: prices, research prices and times, HP, armor rows, upgrade effects, and the fully-upgraded DPS column (data pass of this session, same formula as audit 1, all weapon slots).
- Not solid: anything that needs a tick rate or a live test (Shockwave and Zone Shatterer sweeps, Mammoth MK2 clip-8 gun, native acceleration and turn rate, projectile travel, aim time). Verdicts that lean on them are marked low confidence.
- **Two numbers moved against audit 1 because the data pass counts more weapon slots.** Mastodon now has two AssBlaster slots (743 DPS instead of 316 vs vehicle) and Wolf autocannon reads 218 instead of 109. I could not confirm in game that both slots fire, so I show both readings where it changes a verdict. MARV reads 1,188 here against 474 in audit 1 for the same reason (all slots); I use it only as a rough yardstick.

## Method

- DPS = volley x clip / (clip x FiringDuration + ClipReload + PreAttack), against `GenericVehicleArmor`, summed over every weapon slot, from `_Build\source\assets` and `inputs\firestorm-112-source.pkl` (1.12 overrides win). Native baselines are all-slot (reconciliation note 1 of `BALANCE_REPORT.md`). The script reads Mammoth 485 where the report says 533 and Predator 233 where it says 236; the gap is the cycle formula, so I compare native to imported inside this file only.
- EHP vs CANNON = HP / armor percent. **Fully upgraded EHP** counts Adaptive Armor: imported units get +HP (Bulldog +250, Hunter and Sheppard +300, Wolf +200, Mammoth EP1 +500, Mastodon +1,500, Rhino and Thunderhead +1,000) and ARMOR x0.85; natives get ARMOR x0.80 and no HP.
- **Power** = DPS x EHP / price squared (same as audit 1). Audit 1 left Adaptive Armor out of "researched", so my fully-upgraded Power is higher for every unit, native and imported, and only the **ratio to the native peer** is comparable with audit 1.
- Research is **global** (bought once for the whole army). "Price plus research" below shows the unit's own price and the bundle it needs; the bundle is shared by every unit it touches, so charge it fairly only if the player owns one unit.

## Research bought (price / time / building)

| Research | Price / time | Building | What it touches in this lane |
|---|---|---|---|
| Vehicle Uplink (the gate) | $2,000 / 5 s | uplink | every imported GDI vehicle |
| Adaptive Armor | $3,500 / 105 s | Advanced Lab | all (imported: ARMOR x0.85 + HP; native: ARMOR x0.80) |
| Overkill | $2,500 / 35 s | Advanced Lab | Bulldog 4x180 to 4x240 and reload 3.0 to 2.5 s; Hunter 380 to 530; Mammoth EP1 and Mastodon rocket pods; Rhino/Thunderhead rockets; native Kodiak |
| Railgun Accelerator | $2,500 / 75 s | Advanced Lab | pilot variants (Sheppard +120 REFLECTED, Mammoth EP1 +260 REFLECTED); native Golem 228 to 455 |
| Railguns | $4,000 / 120 s | Armory | Sheppard 450 to 600, Mammoth EP1 600 to 1,300; native Predator, Titan, Mammoth |
| Thermobaric Missiles | $3,500 / 105 s | Armory | native Predator/Mammoth missile slots; Ripple |
| Nano-Repair | $2,500 / 75 s | Medical Bay | 30 HP per second after 3 s, all |
| HE Ammo | $2,000 / 60 s | Medical Bay | Wolf minigun 25 to 45 GUN; Mastodon rotary 15 to 30 |
| Laser Range Finder | $2,500 / 75 s | Medical Bay | RANGE, VISION, SHROUD x1.15 on native Predator, Mammoth, Titan, MARV. **No imported unit is wired to it.** |
| Enhanced Resonance | $2,500 / 75 s | Space Command Uplink | Mastodon blast 400 to 500 and radius 60 to 75; Shockwave reload 2.0 to 1.5 s; native Sonic Tank, Zone Shatterer |
| Sonic Weaponry | $3,000 / 90 s | Space Command Uplink | Wolf pilot loadout, Rhino seismic munition; no DPS change found on Rhino |
| Composite Packs | $1,500 / 45 s | Command Post | native Juggernaut rider and infantry; **no imported vehicle** |
| Ceramic Armor | $1,500 / 45 s | Armory | aircraft only |
| Weaponized (crawler) | $1,500 to $2,000 / 20 to 25 s | crawlers | crawlers only; no GDI vehicle in this lane |
| Multifunction Upgrade Center auras | building | | damage x1.15, speed x1.15, armor x0.85 to everything near it, native and imported alike, so it separates nothing |

Free state: `Upgrade_FSC_Ready` is granted at creation and sets WEAPON_UPGRADED_02 on imported units. It changed no weapon choice for Mastodon, Shockwave or Wolf in my run.

## One-page summary (Base and Fully upgraded side by side)

DPS is against `GenericVehicleArmor`, all slots. Power ratio is the unit over its native peer on the same row. "Changed" means the verdict differs from audit 1.

| Unit | Price (+ research it wants) | HP base / full | DPS base / full | Power base / full | Ratio to native peer base / full | Verdict base | Verdict full | Conf. | Changed? |
|---|---|---|---|---|---|---|---|---|---|
| Bulldog | $800 (+$2,000 uplink; Overkill $2,500, Adaptive $3,500) | 2,200 / 2,450 | 239 / 382 | 0.82 / 1.72 | 1.5x / 1.7x Predator | OVERPOWERED | OVERPOWERED | high | no; gap widens |
| Hunter Tank | $1,300 (same uplink) | 3,500 / 3,800 | 200 / 279 | 0.41 / 0.74 | 0.75x / 0.72x Predator | FINE | FINE | high | no |
| Sheppard | $1,300 (uplink; Railguns $4,000; Accelerator $2,500 for pilot) | 3,900 / 4,200 | 196 / 267 (320 with pilot) | 0.45 / 0.78 (0.94 pilot) | 0.82x / 0.76x (0.91x pilot) Predator | UNDERPOWERED (mild) | UNDERPOWERED (mild), FINE only with pilot variant | medium | base: FINE in audit 1, UNDERPOWERED after reconciliation, consistent with BALANCE_REPORT |
| Wolf | $900 (uplink; HE Ammo $2,000) | 3,600 / 3,800 | minigun 125 / 225, autocannon 109 or 218 | 0.28 to 0.97 | not stable (see unit note) | FINE | FINE | low-medium | no, but confidence falls |
| Shockwave | $1,800 (uplink; Enhanced Resonance $2,500) | 3,800 / 4,000 | not derivable | not derivable | n/a | ROLE CLASH | ROLE CLASH | low | no |
| Mammoth EP1 | $3,000 (uplink; Railguns $4,000, Overkill $2,500, Adaptive $3,500) | 15,500 / 16,000 | 534 / 915 | 1.15 / 2.39 | 1.5x / 1.6x Mammoth | OVERPOWERED | OVERPOWERED | high | no; gap widens |
| Mastodon | $3,500 (uplink; Enhanced Resonance $2,500, Overkill, Adaptive) | 15,000 / 16,500 | 743 / 1,050 (two blaster slots) or 452 / 686 (one) | 1.14 / 2.08 (two) or 0.62 / 1.36 (one) | 1.5x / 1.4x (two) or 0.8x / 0.9x (one) Mammoth | ROLE CLASH, OVERPOWERED under conditions | ROLE CLASH, OVERPOWERED (more likely) | low-medium | **yes, if both slots fire** |
| Rhino (new) | $3,000 (uplink; Sonic Weaponry $3,000) | 7,500 / 8,500 | deployed 276 / 276 | not scored (siege) | vs Juggernaut $2,500 / 5,000 HP / range 600 | ROLE CLASH, OVERPOWERED at range | same | low | new |
| Thunderhead (new) | $2,200 (uplink; Overkill $2,500) | 8,000 / 9,000 | deployed 775 / 1,150 (400 laser + two pods) | not scored | no native AA platform compared in this pass | OVERPOWERED (likely) | OVERPOWERED (likely) | low | new |
| Titan EP1 | retired | | | | | RETIRED | | high | no |
| Arbiter | $3,500 (Space Command Uplink) | 15,000 | 933 / 933 | | 3x Ripple EHP; per $ 0.57x researched Ripple | OVERPOWERED | OVERPOWERED | medium-high | no |
| Avalanche | $3,000 | 12,500 | 273 / 273 | | range 1,000 vs Ripple 700 | OVERPOWERED | OVERPOWERED | medium | no |
| Arbalest | $4,000 | 17,500 | 245 or 267 | | aura 50% to allies | ROLE CLASH, survivability OVERPOWERED | same | medium | no |
| *Native peers (all slots)* | | | | | | | | | |
| Predator | $1,200 | 3,400 / 3,400 | 233 / 350 | 0.55 / 1.03 | | | | | |
| Titan | $1,600 | 6,000 | 225 / 421 | 0.53 / 1.23 | | | | | |
| Mammoth | $2,700 | 11,500 | 485 / 772 | 0.77 / 1.52 | | | | | |
| Mammoth MK2 | $5,000 | 22,000 | 1,294 / 1,746 (excludes clip-8 gun) | | | | | | |
| MARV | $5,000 | 20,000 | 1,188 / 1,260 | | | | | | |

**What upgrades change, in one paragraph.** Upgrades do not close the gaps; they widen them for the three units that were already overpowered (Bulldog 1.5x to 1.7x the Predator, Mammoth EP1 1.5x to 1.6x the Mammoth) and keep the Sheppard just under the Predator. The reason is that Overkill and Railguns raise imported damage proportionally more than native, and imported units gain +HP from Adaptive Armor where natives gain none. Imported units that gain **nothing** from upgrades are the defenses (Arbiter, Avalanche, Arbalest) and the Rhino.

**Audit 1 verdict changes.** (1) Mastodon: if both AssBlaster slots fire it moves from "loses duels" to above the native Mammoth on Power, so the "not a duellist" conclusion may be wrong. (2) Sheppard: confirmed UNDERPOWERED in line with the report's reconciliation, and the pilot variant lifts it to 0.91x the Predator but not past it. (3) Wolf: confidence lowered because the autocannon reads 109 or 218. (4) Two units are newly judged (Rhino, Thunderhead). Nothing else changed.

## Per-unit survey

Format per unit: Base and Fully upgraded facts with file and field, then the "Roles and mobility" block, then verdict. File shorthand: GO `GameObject_<Name>.xml`, WT `WeaponTemplate_<id>.xml`, AT `ArmorTemplate_<id>.xml`, under `_Build\source\assets`.

Tech chain common to every imported vehicle (`GameDependency/NeededUpgrade`, GO): **Vehicle Uplink $2,000 / 5 s**, no tech building. Time to first unit is roughly production-building time plus 5 s plus the unit's build time (cost / 100 s). I did not extract the prices and build times of the native buildings (Armory, Advanced Lab, Command Post, Medical Bay), so "time and money to first unit" for natives is shown as building name only.

### 1. Bulldog (`FSC_GDIBulldog`)

- **Base:** $800, 8 s. HP 2,200. Native `GenericLightVehicleArmor` (CANNON 100, ROCKET 75, GRENADE 50, GUN 50; BLAST and LASER fall to 100 because native armors lack the rows). Speed 125. Four 180 CANNON pellets per 3.0 s, range 275, AIRCRAFT scalar 150%, hits air. DPS 239 vs vehicles, 360 vs aircraft.
- **Fully upgraded:** Overkill (4 x 240, reload 2.5 s, projectile speed 600, DPS 382, 574 vs aircraft). Adaptive Armor +250 HP, ARMOR x0.85, light-vehicle mirror set. Nano-Repair 30 HP/s.
- **Roles and mobility.**
  1. Mobility: wheeled, speed 125 is the fastest GDI vehicle (Pitbull 115, Predator 60). Easy retreat and kiting. Acceleration and turn rate: not found.
  2. Survivability: low health and light armor; not stealthy; no aura. Hard to hit because it is fast, but the projectile weapon has travel time.
  3. Range: 275 is short, the shortest of the cannon tanks (Predator 300, Hunter 325). It loses a range fight to any cannon tank and must close, which its speed allows.
  4. Role: light skirmisher and anti-air at $800. Native peers by role: Pitbull (light skirmisher) and Hammerhead-class AA. It clashes with the Predator as an anti-tank unit and with AA units as an anti-air unit, so it breaks two roles at once.
  5. Access: uplink $2,000, no tech building, 8 s build. First unit possible within about 15 s of owning a War Factory and the uplink.
  6. Utility: Call for Transport only.
  7. Counters: anything with CANNON counters it (100% vs light armor), but nothing native does that cost-efficiently; cheap fast units cannot catch it. Its own counters are aircraft (150% scalar) and light vehicles.
  8. Upgrades: roughly doubles its Power ratio to the Predator from 1.5x to 1.7x. Overkill is the biggest single step (+60% DPS).
- Dimensions disagree: cost-efficiency says strong, range says weak. The cost-efficiency wins here because speed removes the range handicap.
- **Verdict: OVERPOWERED (base and fully upgraded), high confidence.** Unchanged from audit 1; the gap widens with upgrades.

### 2. Hunter Tank (`FSC_GDIHunterTank`)

- **Base:** $1,300, 13 s, HP 3,500, native `GenericVehicleArmor`, speed 90, range 325, ground only, 380 CANNON per 1.9 s, DPS 200, armor-pierce modifier (ARMOR 102% for 3 s).
- **Fully upgraded:** Overkill HEATFS 530 (DPS 279), +300 HP, ARMOR x0.85, mirror set adds BLAST 35 and LASER 90.
- **Roles and mobility.** Wheeled/tracked speed 90 is 1.5x the Predator; range 325 is +25. It is a faster, longer-ranged Predator for +$100 with 80% of its Power. Role: anti-armor skirmisher; same role as the Predator, so no clash. It wins kiting fights against the Predator on range and speed, which the Power index does not capture. Counters are the same as any Firestorm tank. Access same as Bulldog.
- **Verdict: FINE (both), high confidence.** The kiting edge is real, but its raw Power is 72 to 75% of the native peer, so the two roughly cancel. Unchanged.

### 3. Sheppard Tank (`FSC_GDISheppardTank`)

- **Base:** $1,300, 13 s, HP 3,900, native vehicle armor, speed 60, range 325, ground only, 450 CANNON per 2.3 s, DPS 196. Stealth detection range 300. Nano-Repair, Heroic self-heal 200 HP/s.
- **Fully upgraded:** Railgun 600 per 2.25 s (DPS 267); with the Accelerator pilot variant +120 REFLECTED (DPS 320). Adaptive Armor +300 HP, ARMOR x0.85 (EHP 4,941).
- **Roles and mobility.** Same speed and locomotion as the Predator. Role: anti-armor tank with detection and repair. Detection is the thing no native cannon tank has, and it means it can hold ground against stealth units, but the other tanks can get detection from other sources. Weakness: lowest damage per dollar among the cannon tanks, and its rail research gives +36% against +61% (Predator) and +87% (Titan). Access: uplink $2,000 plus Railguns $4,000 at the Armory (a native-building research, so researching it makes the Sheppard depend on the Armory in practice).
- **Verdict: UNDERPOWERED (mild) base and fully upgraded, medium confidence.** The owner's hunch about "too little damage" holds on all slots, with the pilot variant bringing it to 0.91x the Predator. Detection and repair soften it but do not close it.

### 4. Wolf (`FSC_GDIWolf`)

- **Base:** $900, 9 s, HP 3,600, speed 70, range 275. Free loadout choice: minigun (25 GUN per 0.1 s, 125 DPS vs vehicles, 225 vs infantry) or autocannon (109 to 218 DPS; Enhanced Mode ARMOR 90%, SPEED 85%). Hits ground and airborne vehicles/infantry.
- **Fully upgraded:** HE Ammo (minigun 45 GUN, 225 vs vehicles); Sonic Weaponry pilot variant for the autocannon; +200 HP.
- **Roles and mobility.** Light multirole support: anti-infantry first, light anti-air second, anti-armor poorly. Slow (70) and no better armor than native tanks. Counters: cannons and rockets as for any tank; its own strength is infantry blobs and aircraft. The 4,000 HP per $1,000 is the highest of the sub-$2,000 tanks, which is its survivability edge.
- **Verdict: FINE (both), low-medium confidence** (autocannon DPS reads 109 or 218 depending on slot counting). Unchanged, but if 218 is right and it is a $900 tank doing 218 vs vehicles with 3,600 HP it would lean OVERPOWERED; needs a live check.

### 5. Shockwave (`FSC_GDIShockwave`)

- **Base:** $1,800, 18 s, HP 3,800, speed 65, range 375, cannot fire while moving. Sweep laser 65 BLAST + 65 CANNON per hit, reload 2.0 s.
- **Fully upgraded:** Enhanced Resonance (reload 1.5 s, `HarmonicResonators`).
- **Roles and mobility.** Same niche as the native Sonic Tank ($1,500, hover armor, 1,000 GRENADE per sweep hit with 150% vs vehicles and structures). The tick rate that turns this into DPS is not in the data (15x spread), so I cannot say whether it is strong or weak. Utility: none beyond the sweep. Access: uplink plus Enhanced Resonance $2,500 at the Space Command Uplink.
- **Verdict: ROLE CLASH (both), low confidence.** It costs $300 more than the Sonic Tank for a weapon whose per-hit damage is 130 against 375. Not judged further without a live test.

### 6. Mammoth Tank EP1 (`FSC_GDIMammothTank_EP1`)

- **Base:** $3,000, 30 s, HP 15,500, superheavy armor (CANNON 80, ROCKET 65, GRENADE 15, GUN 15, BLAST 25, LASER 80), speed 60, range 350. Cannon 600 CANNON x clip 2, rocket pods 4 x 120 (hit air at 150%). DPS 534, EHP vs CANNON 19,375.
- **Fully upgraded:** Railgun 1,300 per 2.5 s (DPS 915 including pods; Overkill pods 4 x 180); Adaptive +500 HP, ARMOR x0.85 (EHP 23,529); Nano-Repair; pilot variant +260 REFLECTED.
- **Roles and mobility.** Heavy tank. Speed 60 against native Mammoth 45 (1.33x), range 350 against 300. It out-ranges, out-runs, out-lasts and out-damages the native Mammoth for 11% more money, behind a cheaper gate (uplink instead of the Armory). Rocket pods add anti-air the native Mammoth only has with its own pods. Counters: nothing native hurts its 80/65 armor efficiently, so the natural counters are aircraft and massed cannon.
- **Verdict: OVERPOWERED (both), high confidence.** Upgrades widen the gap (1.5x to 1.6x).

### 7. Mastodon (`FSC_GDIMastodon`)

- **Base:** $3,500, 35 s, HP 15,000, superheavy walker armor, speed 35. Main gun `AssBlaster`: 400 BLAST x clip 4, radius 60, range 425, min 100. **Two AssBlaster turret slots** (IDs 1 and 2). Rotary GUN 15 per 0.15 s, cigarette-pack rockets 100 radius 10, `GDIWatchTowerGun`. DPS vs vehicle 743 with both slots, 452 with one (the data pass's total minus a slot).
- **Fully upgraded:** Enhanced Resonance 500 BLAST radius 75; HE Ammo rotary 30; Overkill rockets 200; Adaptive +1,500 HP and ARMOR x0.85 (EHP 24,265). DPS 1,050 (686 with one slot).
- **Roles and mobility.** Slow siege and anti-blob tank. Range 425 beats every native tank (Predator and Mammoth 300, Titan 375). Walker, speed 35, slowest in the lane, cannot escape anything; min range 100 and 75 mean a fast unit that closes inside it is safe. BLAST ignores native armor entirely until the owner restores the rows, so it is strongest against natives and weakest against imported armor (88 DPS against a Mammoth EP1 in audit 1). Utility: none beyond the rockets (hit air).
- **Dimensions disagree:** one-on-one it looks mediocre (0.8x to 0.9x the Mammoth if one slot fires), but range, splash and the BLAST gap make it dangerous in groups. If both slots fire, even one-on-one it looks stronger than the Mammoth (1.4x to 1.5x).
- **Verdict: ROLE CLASH with OVERPOWERED conditions, low-medium confidence.** Changed from audit 1: the two-slot reading removes my earlier "it loses duels" argument if it is true. **This needs a live test (do both slots fire?).** After the owner's decision to restore BLAST rows, the main gun drops by 65% to native armor, and the verdict would move to FINE or UNDERPOWERED.

### 8. Rhino (`FSC_GDIRhino`), skipped in audit 1

- **Base:** $3,000, HP 7,500, speed 60. Deploys to fire; cannot fire while moving. 2,400 BLAST radius 60, range 800, min 375, one shell per 8.7 s = 276 DPS (centre target). A 2,400 shell takes 71% of a Predator's health.
- **Fully upgraded:** +1,000 HP and ARMOR x0.85 from Adaptive; Sonic Weaponry touches the seismic munition, but I found no change to the deployed 276 DPS.
- **Roles and mobility.** Siege artillery. Native peer by role: Juggernaut ($2,500, 5,000 HP, range 600, Armory, anti-structure artillery). The Rhino costs $500 more, has 1.5x the health, 200 more range, and needs only the uplink. Its 800 range ties it with the Avalanche as the longest in the game. Weakness: must deploy, so it is vulnerable while moving or if flanked; min range 375 leaves a large blind zone.
- **Verdict: ROLE CLASH with the Juggernaut, OVERPOWERED at range through the BLAST gap, low confidence** (Juggernaut DPS was not derived, deploy time not found).

### 9. Thunderhead (`FSC_GDIThunderhead`), skipped in audit 1

- **Base:** $2,200, HP 8,000, hover armor, speed 55. Deploys as an anti-air platform: 2,400 LASER resonator (400 DPS) plus two rocket pods (187 DPS each at base, 375 fully upgraded, range 450). Total 775 base, 1,150 fully upgraded. +1,000 HP from Adaptive.
- **Roles and mobility.** Slow hover anti-air platform with a big health pool. The native AA vehicles were not compared in this pass, so I cannot say how it stacks up on role. It is a multirole premium unit by the owner's decision; the question is price, not role.
- **Verdict: likely OVERPOWERED, low confidence.** 8,000 HP at $2,200 is 3,600 HP per $1,000, above any native AA tank by my recollection of audit 1, but I did not re-extract them.

### 10. Titan EP1 (retired)

Not in any command set; native Titan took its role. No action.

### 11. Defenses (`Arbiter`, `Avalanche`, `Arbalest`) and native peers

- **Arbiter** $3,500, HP 15,000, 933 DPS, range 600, no upgrade effect; EHP 60,000 vs CANNON against the Ripple's 20,000. Against the researched Ripple (1,650 vs a vehicle, 472 per $1,000) the Arbiter is 0.57x per dollar but 3x as durable. OVERPOWERED, medium-high, unchanged.
- **Avalanche** $3,000, HP 12,500, 273 DPS, range 1,000 (+300 over the Ripple), 1,500 BLAST radius 175, no upgrade effect. OVERPOWERED, medium, unchanged.
- **Arbalest** $4,000, HP 17,500, 245 or 267 DPS, aura halves damage to allies in 250, no upgrade effect. ROLE CLASH, survivability and aura OVERPOWERED, medium.
- **Native Golem** 228 DPS, 455 with the Accelerator: the only native defense in this set that gains from upgrades.

## What I could not determine

- Whether both Mastodon AssBlaster slots fire and what Wolf autocannon really does (109 or 218): live test.
- Shockwave and Zone Shatterer sweep tick rates; Mammoth MK2 clip-8 gun timing; Zone-unit and Ripple/MK2 EHP and DPS; Juggernaut DPS.
- Native acceleration and turn rates (templates not in the pickle); Rhino deploy time; Thunderhead armor row; costs and build times of the native tech buildings.
- Not done in this pass: the eight-dimension blocks for the native peers (only imported units have them), duel R tables, per-unit EHP for epics. The numbers above are enough to rank, not to tune.

## Suggestions (not decisions)

Nothing here is applied or assumed accepted. Each is a direction in the owner's terms; target numbers need a re-run of the model on the reconciled native baselines before use.

1. **Decide the BLAST/LASER rows first** (owner already decided to restore them on native armors). It will weaken Mastodon, Rhino, Arbiter and Avalanche against natives without touching their stats, so judge them again after it lands.
2. **Bulldog.** Bring it to about Predator parity: pellet 180 to 130 and Overkill 240 to 175, or price $800 to $1,000; AIRCRAFT scalar 150% to 100% if the AA role is not wanted. Upgrades widen the gap, so an upgraded-DPS target matters more than the base one.
3. **Mammoth EP1.** Bring it to about 1.1x the native Mammoth: HP 15,500 to 13,500, or price $3,000 to $3,300, or damage x0.85. Since the owner keeps the $2,000 uplink as the gate, this is a number change, not a gate change. Consider Adaptive +500 HP removed or reduced, which alone trims 3%.
4. **Sheppard.** Lift the railgun to about 780 (Predator parity researched) or give it the Accelerator pilot variant as the baseline research; keep detection and repair.
5. **Hunter Tank, Wolf.** No change; re-check Wolf after the live test.
6. **Mastodon.** Wait for the BLAST decision and the live test of the second slot. If both slots fire, remove one or halve each.
7. **Rhino.** Keep as the siege answer, but if the owner wants the Juggernaut to stay relevant, shrink range 800 to 650 or deploy time up; BLAST rows will already cut it against natives.
8. **Thunderhead.** Price or HP review once native AA vehicles are compared; no number proposed.
9. **Defenses.** Arbalest and Arbiter: raise native-family armor rows (CANNON 25 to 50, ROCKET 15 to 35), shrink the aura (ARMOR 50% to 75%); Avalanche: range 1,000 to 800. These stay as in audit 1 because upgrades do not touch them.
10. **Port clean-ups.** Retire the leftover Titan EP1 objects. Wire Laser Range Finder, Composite Packs and the Weaponized research to imported units only if the owner wants them to benefit; today they are dead for this lane.
11. **Live tests worth asking for:** Mastodon slot count, Shockwave sweep tick, Wolf autocannon rate, Mammoth MK2 gun, Rhino deploy time.
