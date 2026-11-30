# Balance report v2: upgrades included, Scrin added, all three lanes merged

Owner's report for earlier work. Part 1 is the survey, Part 2 the suggestions (separate; nothing applied or assumed accepted), Part 3 the questions. `BALANCE_REPORT.md` (v1) is untouched. **Nothing was edited, built, deployed or tested in game.**

## What this report covers, and what it does not
- **Sources, all three complete:** `r2-lane-scrin-aircraft.md` (aircraft of all factions, Scrin), `r2-lane-gdi.md` (GDI ground, GDI defenses), `r2-lane-nod.md` (Nod ground, Nod defenses, Nod infantry, Indra, Underminer, Widow, Zone Enforcer and Lancer upgrade effects). Their data passes share one extractor and the audit-1 DPS formula, so numbers are comparable except where the reconciliations below say otherwise. I read all three and edited none.
- **Every verdict rests on eight dimensions**: mobility, evasion and survivability beyond health, range and engagement, role, tech and access cost, utility, counters and synergies, upgrades. Cost-normalised power (Power = DPS x EHP / price squared, or CV on aircraft) is **one column among nine** in the matrix of section 1.3. Where a verdict leans on price alone I say so (section 1.7).
- **Not determined anywhere** (need a live test): sweep and laser tick rates (Phantasm, Shockwave, Zone Shatterer, Siren, Viper), the 0.01 s gun cadence, burn and lasso extra effects, the native Avatar beam cannon (2,091 DPS could be 2x off), shield armor behavior, whether the Multifunction Upgrade Center can be built, whether both Mastodon turrets fire, whether armor-set swaps stack with attribute modifiers, native acceleration and turn rate (mobility below is speed and locomotor type only).
- Still not extracted: Specter Artillery, Incinerator Tower and Beam Cannon damage; native Scrin air fully upgraded; costs of the native GDI tech buildings; the Juggernaut's DPS.

## Reconciliations (disagreements between lanes, settled from the data)
1. **Mastodon turret slots.** The KW maintainer found two AssBlaster turret slots (IDs 1 and 2); v1 assumed one. DPS vs vehicle is 743 base and 1,050 upgraded if both fire, 452 and 686 if one does. I carry both readings. **New this merge:** the KW maintainer notes that restoring BLAST rows on native armors (owner decision) cuts the main gun by about 65% against natives, and the imported armors already take BLAST at 25%. So "OVERPOWERED" needs two conditions at once: both slots fire, and the rows are not restored. With either condition missing it is ROLE CLASH or weaker.
2. **Sheppard: my v2 (FINE, slightly low) against the KW maintainer (UNDERPOWERED, mild).** Same numbers, different weighting. Damage: 196 vs 233 base (0.84x), 267 vs 350 researched (0.76x), 320 only with the pilot variant (0.91x). The other dimensions favour it: +15% HP, 4,941 EHP with Adaptive, stealth detection 300, Heroic self-heal, speed equal to the Predator. Settled: **UNDERPOWERED on damage alone, FINE as a whole unit**, mild either way. The verdict line below uses "FINE, slightly low" and flags the damage gap.
3. **Multifunction Upgrade Center: the KW maintainer says it separates nothing; the reviewer and the TW maintainer say it reaches imports only.** The KW maintainer read the aura text ("everything near it"). The other two checked the trigger modules: every imported vehicle, Templar, aircraft and the Scrin imports carry the four free `Upgrade_MultifunctionUpgradeCenter*` hooks, and a scan found no native unit with them (the only native object that has them is the building `SatelliteLaunchFacility` itself). Two explicit scans outweigh one reading of text. **Settled: imports only (damage x1.15, rate of fire x1.15, speed x1.15, damage taken x0.85, 60 s each, cost 0).** It is a map-control bonus, not a purchase, so it is not in any "Fully upgraded" figure. If a player holds one, imports gain about 15% damage and speed and take 15% less; natives gain nothing. Whether it can be built or captured is unknown.
4. **Electromagnetic Plating on aircraft against ground.** The reviewer reads damage taken x0.9 and EMP resistance 50% on imported Nod aircraft; the TW maintainer reads ARMOR x0.8 (EHP x1.25) and EMP immunity on imported Nod vehicles. They are different attribute modifiers on different object classes under one upgrade, so both can be true. I carry each on its own class. Not a contradiction; a live check of the aircraft value is cheap.
5. **Native Mammoth DPS.** The KW maintainer's v2 run reads 485 base and 772 upgraded (all slots, his cycle formula); v1 used 533 and 900; the TW maintainer still quotes 533 to 900 for the Eiffel comparison. The gap is the cycle formula, not the data. **I use the KW maintainer's 485 and 772 for GDI-to-GDI comparisons and say so; for the Eiffel against the Mammoth, 1,603 against 772 is 2.1x (2.3x base to 1.8x under the older yardstick).** No verdict flips between yardsticks.
6. **Mammoth MK2 (Mammoth Walker MK.II).** The KW maintainer 1,294 base and 1,746 upgraded (excluding the clip-8 gun); the TW maintainer 1,018 and 1,288. Same cycle-formula gap, 27%. Not settled and no verdict depends on it; the Montauk's DPS "equals the $5,000 Mammoth MK.II" statement in v1 holds under either.
7. **Native Nod flame and stealth tanks.** The TW maintainer's fresh extraction gives Flame Tank 234 to 346 and Stealth Tank 139 to 250, 5 to 10% above v1's 216 to 320 and 132 to 237. I use the new ones; the Flame Tank MK.II gap (4.3 to 5.4x to vehicles) is slightly smaller than v1's 4.6 to 5.9x.
8. **Researched Ripple and the Ignitor.** Researched Ripple reaches 1,650 against vehicles; the Ignitor is 1,577 with no research. v1 compared against the base Ripple (928). This moves the Ignitor down one step (section 1.3).
9. **`Upgrade_GDIHEAmmo`.** Reaches only Hammerhead_EP1 and Hurricane among imported aircraft, not the Arcus (v1 was wrong). It also changes the Wolf minigun (25 to 45) and Mastodon rotary (15 to 30), and the Zone Enforcer.
10. **Adaptive Armor differs by origin.** Imports get ARMOR x0.85 plus HP (Bulldog +250, Hunter and Sheppard +300, Wolf +200, Mammoth EP1 +500, Mastodon +1,500, Rhino and Thunderhead +1,000); natives get ARMOR x0.80 and no HP. Both lanes agree once the origin is named.
11. **Audit-1 yardstick.** All fully-upgraded Power figures count Adaptive Armor, audit 1 did not. Only the ratio to the native peer is comparable with audit 1.

## Part 1. Survey

### 1.1 What every upgrade changes, by faction
- **GDI ground.** Imported units gain more from research than the natives beside them, except the Sheppard and Hunter. Fully upgraded DPS vs vehicle: Bulldog 239 to 382 (+60%), Mammoth EP1 534 to 915 (+71%), Mastodon 743 to 1,050 (two slots) or 452 to 686 (one), Thunderhead deployed 775 to 1,150, Sheppard 196 to 267 (320 with pilot), Hunter 200 to 279; natives Predator 233 to 350 (+50%), Titan 225 to 421, Mammoth 485 to 772 (+59%), MARV 1,188 to 1,260, Mammoth MK2 1,294 to 1,746. Imports also gain HP from Adaptive; natives gain none.
- **GDI defenses.** Arbiter (933 DPS), Avalanche (273) and Arbalest (245 to 267) have **no upgrade effect**; the native Golem rises 228 to 455 with the Accelerator and the native Ripple is 1,650 researched. The imported fortresses do not scale with research; the natives do.
- **Nod ground.** The Nod research bill is about **$26,000** (Purifying Laser 2,500, EM Plating 3,000, Firestorm Ignition 3,500, Tiberium Core Missiles 2,500, Blue Tib Core 3,500, Blue Tib Catalyst 2,500, Red Tib Core 1,500, Purifying Flame 2,500, Charged Particle Beam 1,500, Cybernetic Augmentation 3,000) plus $6,000 of uplinks, spread over five buildings. Fully upgraded DPS vs vehicle: Eiffel 1,247 to 1,603, Flame Tank MK.II 1,000 to 1,875, Montauk 1,138 to 1,345, Stealth Tank MK.II 353 to 530, Centurion 608 to 976, Scorpion MK.II 207 to 284, Widow 300 to 367, Underminer 274 to 581, Indra 188 to 208; natives Raider 237 to 327, Flame Tank 234 to 346, Stealth Tank 139 to 250, Avatar 712 to 2,091 (beam tick unverified), Redeemer 438 to 667, Dark Twilight 248 to 300. Two upgrades are **import-only**: Electromagnetic Plating (EHP x1.25 plus EMP immunity) and Red Tiberium Core; no native unit has an armor upgrade.
- **Best research return per $1,000 (Nod):** Flame Tank MK.II with Purifying Flame +875 DPS for $2,500 (350 per $1,000); Centurion with Charged Particle Beam +368 for $1,500 (245); Eiffel with Blue Catalyst 123; Montauk with Purifying Laser 83; Stealth MK.II with all three cores 24; Underminer 31; Widow 27; Indra 6. The native Avatar's Beam Cannon (+1,143 for $1,400) is the biggest return in the Nod roster but is uncertain.
- **Aircraft.** Native peers gain +10% to +80% (Orca 137 to 172, Hammerhead 600 to 900 with HE, Venom 160 to 270, Mantis 298 to 447, Banshee 350 to 400, Kodiak EHP 27,000 to 33,750). Imported aircraft gain similar amounts on a larger base: Hammerhead_EP1 rockets 444 to 593, Orca_EP1 446 to 518, Salamander 558 to 907, Cobra 310 to 385, Basilisk 225 to 250.
- **Research bills.** GDI heavy aircraft fully upgraded: about $8,000 of research plus $7,500 of buildings. Scrin heavy: about $7,000 plus $5,500 of buildings. GDI heavies: Mammoth EP1 needs Railguns 4,000, Overkill 2,500, Adaptive 3,500. Imports on a $2,000 uplink pay their research on top of it.
- **Two upgrades that do less than they look:** Flame Column's Firestorm Ignition is a side-grade (341 to 329 DPS, range 675 to 600, radius 60 to 80); Hammerhead_EP1's Adaptive Armor weakens base armor (65% to 80%) while adding 1,000 HP (net +2% EHP for $3,500). Laser Range Finder reaches only native Predator, Mammoth, Titan and MARV; Composite Packs touches no imported vehicle; Cybernetic Augmentation touches no imported Nod unit; Tiberium Infusion does not touch the Templar.

### 1.2 Access: what it costs to field each unit (tech and access dimension)
- **GDI imported vehicles:** the $2,000 Vehicle Uplink and a War Factory, no tech building; a unit is possible within about 15 s of owning both. Native Mammoth needs the Armory; the Juggernaut, MARV and Mammoth MK2 are Armory or Advanced Lab units. Defenses sit behind the Space Command Uplink ($3,500 for the Arbiter).
- **Nod imported vehicles:** about **$7,200** of infrastructure via the Drop Zone (Power Plant 700, Refinery 2,500, Drop Zone 2,000, Vehicle Uplink 2,000), 57 s serial; $13,700 via the Warmech Facility. The native Avatar needs $8,700 to $11,700 (Tech Assembly Plant 4,000 gates all native heavy Nod tech). So the imports reach heavy armor roughly **$1,500 to $4,500 earlier** than natives and skip the building every native Nod upgrade is sold from. The owner decided not to add gates; this is only the measured gap.
- **Indra and Underminer:** CDM Tower $1,500 plus the **Infantry** Uplink $2,000 = about $3,500, the cheapest route to a 9,000-HP unit. Templar Squad about $3,300. Imported Nod defenses $11,700 (the Liquidation Facility chain).
- **Imported aircraft:** the $2,000 aircraft uplink; fully upgrading is the bill in 1.1.
- **Scrin imports:** Signal Transmitter $3,000, Reactor $4,000, Control Center $1,500 (about $8,500 of buildings), **no uplink**. They do not skip a ladder; the owner's uplink-gate decision does not apply to Scrin.

### 1.3 Ranking with fully upgraded values, and the eight-dimension matrix
Ordered by lead over the native peer on the metric named; this is an ordering, not a score. Confidence in brackets.

| Rank | Unit | Fully upgraded figure against its native peer | Verdict |
|---|---|---|---|
| 1 | Flame Tank MK.II | 1,875 DPS vs vehicles against the native Flame Tank's 346 (5.4x), kills a Predator in 2 to 3.5 s at range 150; best research return in the roster | ROLE CLASH, strongest case (high) |
| 2 | Hammerhead_EP1 | EHP 11,806 vs native Hammerhead about 15% better under Ceramic; rockets 593 plus gatling; native 900 with HE | OVERPOWERED (high) |
| 3 | Arcus | EHP 62,857 vs Kodiak 33,750 (1.86x); missiles 304 vs Kodiak cannons 428 each, three AA guns | OVERPOWERED vs Kodiak (high); owner keeps as is |
| 4 | Eiffel | 1,603 DPS (+336 AA) vs Mammoth 772 (2.1x) and Avatar 2,091 (0.77x on damage, 2x the EHP), 14,000 HP, fires on the move | OVERPOWERED, mild against the Nod peer (medium-high) |
| 5 | Stealth Tank MK.II | 530 DPS vs native 250 (2.1x), 1.5x HP, speed 140 vs 120, 1.25x price | OVERPOWERED (medium) |
| 6 | Hurricane | gun 1,500 to 3,000 (upper bound) for $1,500, same price as native Hammerhead | OVERPOWERED (medium) |
| 7 | Montauk | cap 1, 1,345 DPS plus 857 AA laser, EHP 87,054 cannon, the only epic with no weak family (laser 30, blast 7) | OVERPOWERED (high) |
| 8 | Salamander | 907 DPS and EHP 12,820 vs Banshee 400 (2.3x) | OVERPOWERED, moderate (medium) |
| 9 | Mammoth Tank EP1 | 915 DPS vs native Mammoth 772 (1.19x), HP 16,000 vs 11,500, speed 60 vs 45, range 350 vs 300 | OVERPOWERED, moderate (high) |
| 10 | Mastodon | 1,050 DPS (two slots) vs 772, range 425, 16,500 HP; or 686 and 0.9x with one slot | ROLE CLASH; OVERPOWERED only if both slots fire and BLAST rows stay unrestored (low-medium) |
| 11 | Bulldog | 382 vs Predator 350 (1.09x) at $800 vs $1,200, speed 125, AA 150% | OVERPOWERED (high); the gap is mostly price and role-breaking |
| 12 | Thunderhead (deployed) | AA resonator 400 plus two pods 375 each; 9,000 HP; $2,200 | likely OVERPOWERED as AA (low; native AA baseline not extracted) |
| 13 | Shard Walker | 307 to 423 GUN DPS, 614 to 846 vs air, vs Gun Walker about 160 | OVERPOWERED vs air and infantry; FINE vs vehicles (medium-low) |
| 14 | Ignitor | 1,577 DPS, no research, vs researched Ripple 1,650; splash 100 vs 8, ground and air, 4x cannon EHP | OVERPOWERED, mild (medium); **down from v1** |
| 15 | Orca_EP1 | 518 vs native Orca 172 | OVERPOWERED, mild (medium) |
| 16 | Rhino | $3,000, 8,500 HP, deployed 2,400 BLAST every 8.7 s (276 DPS), range 800, min 375 | ROLE CLASH with the Juggernaut (low) |
| 17 | Arbiter, Avalanche, Arbalest | Arbiter 933 DPS and 3x Ripple EHP, 0.57x per dollar against the researched Ripple; Avalanche range 1,000; Arbalest 50% ally aura | Arbiter and Avalanche OVERPOWERED; Arbalest ROLE CLASH, survivability OVERPOWERED (medium) |
| 18 | Zone Enforcer Squad | 333 to 697 vs vehicles (HE Ammo), PIERCE skips vehicle armor, hits air | ROLE CLASH, grows with research (medium) |
| 19 | Centurion | 976 DPS, 8,500 HP, EHP 11,806 | FINE (medium) |
| 20 | Wolf, Hunter, Cobra, Paladin, Harpy, Scorpion MK.II, Widow, Underminer, Templar Squad, Zone Lancer, Obelisk of Revelation, Trebuchet, Flame Column | see matrix | FINE (Hunter 0.72x to 0.75x the Predator but faster and longer; Widow high side; Scorpion, Underminer, Trebuchet low side) |
| 21 | Sheppard | 267 DPS (320 with pilot) vs Predator 350; 4,941 EHP vs 3,400, detection, repair | FINE, slightly low; UNDERPOWERED on damage alone (medium-low) |
| 22 | Basilisk | 250 DPS vs Banshee 400, $3,300 vs $2,300 | UNDERPOWERED on damage (medium) |
| 23 | Indra | 208 DPS for $3,000 (69 per $1,000 against 165 to 625 for every other Nod ground unit), range 1,000, deploy to fire, 2,800 HP | UNDERPOWERED on damage, unique range (low-medium) |
| not determined | Phantasm, Shockwave, Viper, Siren, Zone Shatterer | tick rates unknown (Viper equals the Venom at 10 ticks a second) | live test |

**Eight-dimension matrix, one row per unit.** Speed is the data value; "air" means a flying unit whose speed is not in the lane data. Surv = survivability beyond HP (stealth, shields, armor quirks, repair); EHP is in the ranking above. Cost = one column among nine (Power or CV against the native peer on the same row; "n/c" not computed). Counter and Upgrade cells name the single thing that matters most.

| Unit | Mobility | Surv | Range | Role | Access | Utility | Counters / synergies | Upgrades | Cost-normalised |
|---|---|---|---|---|---|---|---|---|---|
| Bulldog | 125, fastest GDI | light armor, no repair | 275, shortest | light skirmisher plus AA; breaks two roles | uplink, 8 s | transport call | beaten by any cannon at range; counters aircraft | +60% DPS, +250 HP | 1.7x Predator |
| Hunter | 90 | Adaptive +300 | 325 | anti-armor, same as Predator | uplink | none | kites Predator | +40% | 0.72x |
| Sheppard | 60 | repair, +15% HP | 325 | anti-armor | uplink + Railguns $4,000 | detection 300 | gaps on damage | +36% (Predator +61%) | 0.76x |
| Wolf | 70 | 4,000 HP per $1,000 | 275 | infantry and light AA | uplink | none | cannon, rockets | +80% minigun | 0.28 to 0.97 (unstable) |
| Shockwave | 65, no fire moving | plain | 375 | sweep (Sonic Tank twin) | uplink + $2,500 | none | n/d | reload 2.0 to 1.5 s | n/d |
| Mammoth EP1 | 60 vs 45 | +500 HP, Adaptive | 350 vs 300 | heavy, plus AA pods | uplink only (no Armory) | pods hit air | aircraft, mass cannon | +71% | 1.6x Mammoth |
| Mastodon | 35, slowest | +1,500 HP | 425, min 100 | siege and anti-blob | uplink + $2,500 | rockets hit air | speed inside min range | +41% | 1.4x (2 slots) or 0.9x (1) |
| Rhino | 60, deploys | +1,000 HP | 800, min 375 | siege | uplink + Sonic $3,000 | none | flankers | none on DPS | n/c |
| Thunderhead | 55 hover, deploys | 8,000 HP | 450 | AA platform | uplink | AA | n/d | +48% | n/c |
| Arbiter / Avalanche / Arbalest | fixed | 15,000 / 12,500 / 17,500 HP; Arbalest 50% aura | 600 / 1,000 / n/d | fortress, siege, support | Space Command Uplink | aura | native cannon 25%, rocket 15% | none | Arbiter 0.57x per $ |
| Arcus | air, slow | 22,000 HP, laser 25% | AA plus ground | flying fortress | aircraft uplink, cap | 5,000 BLAST special | nothing native cheap | +2,500 HP | 1.8x Kodiak |
| Hammerhead_EP1 | air, medium | 8,500 HP, armor 80% | rockets plus gatling | premium multirole | uplink + $8,000 research | AA built in | heavy AA | EHP +2% only | 2x price, 4.6x EHP |
| Hurricane | air, fast | 3,300 HP | gun | multirole | uplink + Medical Bay | AA | AA, interceptors | HE doubles | CV 1.87 |
| Orca_EP1 | air | 2,900 HP | rockets | anti-armor | Advanced Lab | none | standard AA | +16% | CV 0.63 |
| Paladin | air | 3,000 HP | refractions | support hybrid | uplink | n/d | n/d | +0 | FINE |
| Basilisk | air | 13,675 EHP | laser | heavy laser | aircraft uplink + Temple + EM + laser | none | low total DPS | +11% | 68 per $1,000 |
| Cobra / Harpy / Siren / Viper | air | 3,750 to 4,167 EHP / 2,000 / 2,889 / 2,444 | short | light attack | aircraft uplink | none | n/d | EM, cores | FINE |
| Salamander | air | EHP 12,820 | shortened | strike | aircraft uplink + $8,000 | none | Banshee at range | +63% | 2.3x Banshee |
| Shard Walker | 75 (Seeker 100) | 2,850 HP, shield only if wired | 300 | AA and anti-infantry | $8,500 buildings, no uplink | none | vehicles 25%, Corrupter | Blue Ichor +38% | high per $ |
| Phantasm | 50 | 7,000 HP, 29% beam duty | 375 | area laser walker | same chain | none | fast units | tick unknown | n/d |
| Eiffel | 65, fires moving | cannon 80, gun 15 | 375 | all-round heavy plus AA | $7,200 chain | AA laser | beaten by cannon, range | +29%, EM +25% EHP | 1.75x Avatar base, 0.77x upgraded |
| Flame Tank MK.II | 90, fast, fires moving | 4,000 HP, nothing else | 150 | claimed flamer, really anti-tank | $7,200 + Shrine $1,500 | none | range 275+ | **+88%** | 5.4x native |
| Montauk | 38, cannot reverse | **no weak family** | 350, no fire moving | siege plus AA | $7,200, cap 1 | AA laser | massed cannon, artillery | +18%, EM | equals the Mammoth MK.II |
| Stealth Tank MK.II | 140, cloaked | 3,000 HP | 300 | harasser plus AA | $7,200 | none | detectors | +50% ($7,500) | 2.1x native |
| Centurion | 40, no reverse | cannon 90, laser 90 | 375, no fire moving | line tank plus AA | $7,200 | AA gun | cannon, laser | +61% ($1,500) | baseline |
| Scorpion MK.II | 60, fires moving | 3,500 HP | 325 | support plus AA | $7,200 | hits air | Raider-class | +37% | 0.87x Raider |
| Widow | 55, reverses | 8,000 HP, plain armor | 375, no fire moving | cheap assault | uplink | evacuate power | flanking | +22% | Power 0.74 vs Raider 0.57 |
| Underminer | 45 | 9,000 HP, **laser 100%**, blast 35 | 500 | durable support plus AA laser | **infantry** uplink + CDM $3,500 | hits air | lasers | +112% ($13,000) | 31 per $1,000 research |
| Indra | 60, deploy to fire | 2,800 HP | **1,000**, min 400 | siege artillery | $3,500 | lasso effect n/d | any flanker | +11% ($3,500) | 63 to 69 per $1,000 |
| Ignitor (cap 2) | fixed | 15,000 HP, cannon 25 | 600, no minimum | defense, ground and air | $11,700 chain | air | range, aircraft | none | 0.95x Ripple researched |
| Obelisk of Rev. / Trebuchet / Flame Column | fixed | 12,500 / 6,000 / 11,500 HP | 450 / 375 / 675 min 300 | defenses | $11,700 chain | air for first two | Ripple, aircraft | +9% / +31% / -3% | FINE |
| Templar Squad | 65 to 70 | cannon 5% armor | 275 | anti-armor infantry | $3,300 | none | flamers, aircraft | +33% | cheap |
| Zone Enforcer / Lancer | 55 to 60 | 850 HP squad | 275 | PIERCE minigun / support | n/d | hits air (Enforcer) | grows with research | +109% (Enforcer) | n/c |

Where dimensions pull apart: the Bulldog is strong on cost and speed against weak range; the Mastodon is one-on-one mediocre against range and splash; the Flame Tank MK.II has huge damage against a tiny range and a fragile hull (the data say it is still the most efficient anti-tank unit in the Nod roster). Cost never decided a verdict alone; section 1.7 lists where it came closest.

### 1.4 Cross-faction counter web, including Scrin and Nod
Native Firestorm is a hard-counter game (v1 section 1.2 holds). The merge adds:
- **Damage families.** Every imported Nod weapon deals LASER, BLAST or CANNON; native vehicle, epic and defense armors list no LASER or BLAST row, so natives take them at 100%. Imported walkers take BLAST at 25% and LASER at 80 to 90%; the Montauk 7% and 30%. That is why nothing native answers the Montauk and why a native army beats an imported one only by range or numbers.
- **Anti-air collapse.** The Eiffel, Montauk, Underminer, Centurion, Scorpion MK.II and Stealth Tank MK.II all carry anti-air, as do the imported GDI aircraft, so an imported army needs **no** dedicated AA unit, where the native army needs Vertigo, Banshee, Rocket Bunkers or Mantis. Combined with the Flame Tank MK.II (anti-tank in one cheap unit), this pushes the imported Nod army toward "pick the imported heavy" and away from the rock-paper-scissors the native web protects. **Scrin** has its own AA specialists: native Stingray (666 to 1,000 lightning, $1,200) and Seeker and Gun Walker (160 to 200); the imported Shard Walker (307 to 423, 200% vs air) outdoes all of them.
- **Imported aircraft survive native AA better in every faction** (native AA is GUN and ROCKET against aircraft armor 100% native or 65% and 35% imported).
- **Nod internal counters.** Flame Tank MK.II (range 150) loses to anything with range it cannot close on (Raider 275, Obelisk 375, Eiffel 375). Eiffel and Centurion beat it at range. The Montauk beats everything it can reach at 350 but loses to artillery (Ripple, Indra, Dark Twilight) and to being out-flanked at speed 38.
- **Scrin heavy ground.** The Eradicator (15,000 HP, 1,936 to 2,441 DPS) and Planetary Annihilator (megalaser 3,000) are native epics, weak to LASER and BLAST (100%). Natural counters are imported laser and BLAST units: Montauk (not weak), Mastodon, Phantasm (laser sweep 115 to 175 per tick), Flame Tank MK.II.
- **Scrin shields.** Minor Forcefield (1,000 pool) and Reactor Forcefield (2,000 to 3,000 on heavies) are the only shield layer in the game; shield EHP is not quantified. Whether imported Scrin units carry the shield triggers is unverified.
- **Phantasm against Tripod.** The imported laser walker is $600 cheaper with 93% of the HP, and its LASER damage is unresisted by native armors today; restoring the rows brings it back to native scale.
- **Nod asymmetry in research.** EM Plating, Red Tiberium Core and the Multifunction aura exist only for imports; natives get cheaper per-unit upgrades (Avatar $800 to $1,400) but no armor upgrade.

### 1.5 The owner's hunches, re-answered with upgrades
- **Sheppard damage.** Base 196 vs Predator 233 (0.84x), upgraded 267 vs 350 (0.76x), 320 (0.91x) only with the Accelerator pilot variant. Price 1.08x, HP 1.15x. The hunch is right on damage; the unit has other compensations (detection, repair, EHP), so overall it is slightly low. Medium-low.
- **Mastodon too strong.** Only half supported. Two turret slots would give 743 base and 1,050 upgraded vs vehicle, range 425, 16,500 HP; one slot gives 452 to 686, 0.9x the Mammoth. And restoring BLAST rows on natives cuts the main gun against natives by about 65%. Needs the live slot test; the strength depends on a decision the owner has already made.
- **Mammoth EP1.** The native Mammoth is obsolete only if the lead stays: upgraded DPS 1.19x, HP 1.35x (about 1.5x combined EHP with Adaptive), speed 1.33x, range +50, price 1.11x, no Armory. Power 1.6x. Supported.
- **Bulldog.** Upgraded 382 vs Predator 350 (1.09x DPS) at 0.67x the price and speed 125: best value of the GDI cheap tanks; the 150% AIRCRAFT scalar and breaking two roles remain the issue. Supported.
- **Arcus vs Kodiak with Overkill.** Overkill gives the Kodiak splash only (radius 60, AA 25), not damage; Adaptive raises its EHP to 33,750. The Arcus gains Adaptive (+2,500 HP, laser armor 25%) and Overkill (missile 214 to 304). The EHP lead goes 2.06x to 1.86x. The verdict holds.

### 1.6 What changed from v1
| Unit | v1 | v2 | Why |
|---|---|---|---|
| Mastodon | ROLE CLASH, "loses duels", strong only as siege | ROLE CLASH; OVERPOWERED only if two turrets fire and BLAST rows stay unrestored | Two slots double the main-gun DPS; BLAST row restoration cuts it by about 65% against natives. |
| Sheppard | UNDERPOWERED (mild) | FINE, slightly low (damage UNDERPOWERED, mild) | Pilot variant 320 vs Predator 350, not 267 vs 379; compensations in other dimensions. |
| Salamander | OVERPOWERED (mild) | OVERPOWERED (moderate) | Tib-core tiers lift it to 907 vs Banshee 400. |
| Ignitor | OVERPOWERED | OVERPOWERED (mild) | A researched Ripple matches its single-target DPS; what remains is splash, anti-air, no minimum range and EHP. |
| Mammoth EP1 | OVERPOWERED (moderate) | OVERPOWERED (moderate), gap larger upgraded | Researched DPS 1.19x, HP 1.35x; v1 said 1.1x researched. |
| Bulldog | OVERPOWERED | OVERPOWERED, DPS gap smaller (1.09x), per-dollar gap larger | Price is the cause. |
| Flame Tank MK.II | ROLE CLASH | ROLE CLASH, strongest | Purifying Flame ($2,500) doubles DPS to 1,875; best research return in Nod. |
| Viper | OVERPOWERED (mild) | not determined | Equals the Venom at 10 ticks a second; live test. |
| Shard Walker, Phantasm, Rhino, Thunderhead, Indra, Underminer, Widow | not reviewed | new verdicts above | |
| Eiffel, Montauk, Stealth MK.II, Centurion, Scorpion MK.II, Flame Column, Obelisk of Rev., Trebuchet, Templar, Zone Enforcer, Zone Lancer, Hammerhead_EP1, Arcus, Hurricane, Orca_EP1, Paladin, Basilisk, Cobra, Harpy, Siren, Hunter, Wolf, Arbiter, Avalanche, Arbalest | | unchanged | Wolf and Mastodon confidence falls; Eiffel gap to the Avatar shrinks fully researched. |

### 1.7 Audit-1 verdicts that were mostly cost-driven, and whether they hold
The v1 ranking leaned on Power or CV (price in the denominator) for these; I checked each against the other seven dimensions.
- **Bulldog (OVERPOWERED): holds, for different reasons.** Researched DPS is only 1.09x the Predator; the lead is the $800 price. But speed 125, 150% AIRCRAFT scalar and anti-air break two roles at once, and nothing native hits its light armor cost-efficiently. Role and mobility carry the verdict.
- **Hurricane (OVERPOWERED, CV 1.87): holds, medium.** Same price as the native Hammerhead, built-in AA, fast. The DPS 1,500 to 3,000 is an upper bound; if the tick is slow the verdict weakens.
- **Orca_EP1 (OVERPOWERED, mild, CV 0.63): holds, mild.** DPS ratio 3.0x to 3.3x on a $1,300 base; the unit is a light gunship and the advantage is mostly cost.
- **Viper (OVERPOWERED, mild, CV 0.65): does not hold; not determined.** The CV rested on a one-tick-per-frame laser; at 10 ticks a second it equals the Venom.
- **Salamander (OVERPOWERED, mild, CV 0.72): rises.** The research tiers add 63% DPS and EHP 12,820; this was not just cost.
- **Mammoth EP1: holds.** Not cost-driven: HP, speed, range, the cheaper gate all add up.
- **Mastodon ("loses duels at equal spend"): does not hold.** The duel was wrong if two turrets fire.
- **Sheppard (UNDERPOWERED, 20% below Predator on Power): softens to FINE, slightly low.** Detection, repair and EHP were not in the cost metric.
- **Basilisk (UNDERPOWERED, 68 DPS per $1,000): holds.** Damage is also low in absolute terms (225 to 250 on an 8,000-HP body).
- **Hammerhead_EP1 (OVERPOWERED, 2x price): holds, firmly.** EHP 4.6x and DPS 3.2x, built-in AA. Not cost-driven; the research bill barely helps its armor.
- **Widow (new, "cheapest 8,000 HP"): FINE, not OVERPOWERED.** HP per dollar is high but damage is low and it does not fire on the move; the dimensions cancel.
- **Flame Tank MK.II, Eiffel, Montauk, Stealth MK.II:** not cost-driven; they rest on damage family, armor rows and EHP.

### 1.8 The Nod units, status
Every Nod unit in lane the TW maintainer now has an upgrade-aware audit. Verdicts base and fully upgraded:
- **Eiffel:** OVERPOWERED both, mild against the Nod native Avatar once both are researched.
- **Flame Tank MK.II:** ROLE CLASH both, worst research case.
- **Montauk:** OVERPOWERED both; EM Plating compounds the armor.
- **Stealth Tank MK.II:** OVERPOWERED both; the three cores cost $7,500 for +50%.
- **Centurion:** FINE both. **Scorpion MK.II:** FINE, low side. **Widow:** FINE, high side. **Underminer:** FINE, low side (needs a lot of research). **Indra:** UNDERPOWERED on damage, unique range.
- **Defenses:** Ignitor OVERPOWERED (mild); Flame Column FINE (research is a side-grade); Obelisk of Revelation FINE; Trebuchet FINE, low side (the cores cost $7,500 for +31%).
- **Templar Squad:** FINE (cannon armor 5%). **Zone Enforcer:** ROLE CLASH, worse with HE Ammo. **Zone Lancer:** FINE.
- **Native Nod peers on their own merit:** Raider FINE (weak); Flame Tank FINE in role, UNDERPOWERED against the MK.II; Stealth Tank UNDERPOWERED against the MK.II twin; **Avatar strong and cheap when upgraded (beam tick unverified)**; Redeemer UNDERPOWERED against the Montauk; Dark Twilight UNDERPOWERED on damage; Obelisk FINE; Cyborg Commando FINE; Attack Bike FINE with strong return.

### 1.9 Port errors and data oddities
1. `Upgrade_FSC_Ready` is granted at creation and sets WEAPON_UPGRADED_02 on imported units; it changed no weapon choice in the data run.
2. Hammerhead_EP1 Adaptive weakens base armor while adding HP (net +2% EHP).
3. `FSC_AlienDominatorRavager` and `FSC_AlienDemeterTank` are orphans (no producer); Starship and Void Column have no object; the Mothership spell was dropped from the Signal Transmitter.
4. Laser Range Finder, Composite Packs and Cybernetic Augmentation reach no imported unit; Tiberium Infusion is described for infantry that are not imports and the Templar armor is named for it with no hook.
5. Mastodon second turret slot.
6. Native Scrin armors lack LASER, BLAST and PIERCE rows exactly like the others; the imported Scrin armors carry them.
7. Flame Tank MK.II uses BLAST where the native flame is GRENADE (vehicles take 100% against 25%); carried-over Resonance assumption.
8. Charged Particle Beam sets two status bits at once on the Centurion, so the 1,800 beam tier is dead data.
9. Underminer and Indra are gated by the **Infantry** Uplink though they are vehicles.
10. `FSC_NODReaperSquad` carries the native `NODReaper` payload ($1,500 for $4,400 of units) and still has no producer.
11. Trebuchet status bits (RIDERLESS, RIDER3, RIDER4) differ from the Stealth Tank (RIDER1, 2, 3); both read the same research so the numbers are right.
12. Paladin weapon sits in slot 5.

## Part 2. Suggestions (not decisions)
Nothing is applied. All are sized to Firestorm's scale; no tech-building gates are proposed. Target numbers need a re-run of the model on reconciled native baselines before use.
1. **Decide the BLAST/LASER rows first** (already decided). It weakens Mastodon, Rhino, Arbiter, Avalanche and the Phantasm against natives without touching their stats, so judge them again after it lands. Include Scrin: `GenericVehicleArmor`, `GenericAircraftArmor`, `AlienEpicVehicleUnitArmor` at 100 for LASER and BLAST; `AlienBuzzer`, `AlienHunter`, `AlienRavager` need their own rows (they take TIBERIUM 0%).
2. **Flame Tank MK.II.** If BLAST is mapped back to GRENADE (the port-bug fix) the research-boosted DPS falls to about the native flamer's. If BLAST stays, lower Purifying Flame from 150 toward 100 per shot so the researched unit lands near 700 to 900 DPS, or shorten range below 150.
3. **Mastodon.** Wait for the BLAST decision and the live test of the second slot. If both fire, remove one or halve each; the v1 trims (range 425 to 375, splash 60 to 45) then look insufficient.
4. **Mammoth EP1.** About 1.1x the native Mammoth: HP 15,500 to 13,500, or price $3,000 to $3,300, or damage x0.85. The upgraded gap makes the price route weaker than the stat route. Consider reducing the +500 HP from Adaptive.
5. **Bulldog.** Pellet 180 to 130 and Overkill 240 to 175, or price $800 to $1,000; AIRCRAFT scalar 150% toward 100% if the AA role is not wanted.
6. **Sheppard.** Smaller lift than v1: railgun toward 780 or give it the Accelerator pilot variant as baseline; keep detection and repair.
7. **Eiffel.** Keep the unit. Lower the Blue Tiberium Catalyst boost from 925 to about 800 per blast, or raise the native Avatar so the native Nod heavy is not the weak option.
8. **Montauk.** Give it native-epic rows (laser and blast near 100) or cut the cap; consider excluding it from Electromagnetic Plating.
9. **Electromagnetic Plating and Red Tiberium Core, Multifunction aura.** Decide once whether natives get them or equivalents; a native armor research at about the same price would remove the one-sidedness.
10. **Stealth Tank MK.II.** HP to about 2,400, or a cap on its rockets; the cores already cost $7,500 for little.
11. **Salamander.** Aim at 1.3x to 1.5x the Banshee, not 2.3x (HP 6,000 or smaller tib-core gains).
12. **Shard Walker.** AIRCRAFT scalar from 200% toward 100% to 125%, or price $1,100 to $1,200; test the shot tick first.
13. **Ignitor.** Pair the cap of 2 with a minimum range (about 150) or a radius nearer 40 so researched-Ripple parity is not the only brake.
14. **Indra.** If a siege role is wanted, raise damage to about 3,000 per shell (near a researched Ripple per dollar); otherwise leave as niche.
15. **Flame Column.** Remove the Firestorm Ignition hook or add damage to it.
16. **Defenses (GDI).** Arbalest and Arbiter: raise native-family armor rows (CANNON 25 to 50, ROCKET 15 to 35), shrink the aura (ARMOR 50% toward 75%); Avalanche range 1,000 toward 800. Upgrades do not touch them.
17. **Rhino.** Keep as the siege answer; if the Juggernaut must stay relevant, shrink range 800 to 650 or lengthen deploy time.
18. **Phantasm, Shockwave, Viper, Siren:** no numbers until tick rates are measured. Thunderhead: price or HP review once native AA vehicles are compared. Wolf: re-check after the live test (autocannon reads 109 or 218).
19. **Hunter, Wolf, Centurion, Widow, Underminer, Templar, Zone Lancer, Obelisk of Revelation, Trebuchet:** no change.
20. **Port clean-ups.** Retire the Titan EP1 objects and the four retired Nod infantry; decide whether Dominator Ravager and Demeter Tank get a producer or are retired; confirm the dropped `SummonMothership`; wire Laser Range Finder, Composite Packs and Cybernetic Augmentation to imports only if the owner wants them to benefit.
21. **HE Ammo ($2,000).** Affects only two imported aircraft, the Wolf, the Mastodon rotary and the Enforcer; leave the price unless the Hurricane's 2x gain should cost more.
22. v1 unit suggestions for aircraft (v1 section 2.2) stand.

## Part 3. Questions for the owner, and how the 16 change
- **1 to 4 (answered):** unchanged. Scrin does not need a tech gate.
- **5 (Mammoth):** changes. Option A is stronger: about 1.5x EHP, 1.19x DPS, Power 1.6x.
- **6 (Mastodon):** changes. "Loses duels" is withdrawn. Recommendation A stays, but the trims may need to be larger after a live test, and may be moot once BLAST rows are restored.
- **7 (Flame Tank):** changes. The case is worse: Purifying Flame nearly doubles its DPS to 1,875 for $2,500.
- **8 (Montauk):** unchanged; EM Plating compounds the armor, add that to the question.
- **9 (Defenses):** slightly changes. Arbiter and Avalanche do not scale with research while native defenses do; the Ignitor drops to mild because a researched Ripple matches it.
- **10 (Stealth MK.II):** unchanged; the three cores are $7,500 for +50%.
- **11 (Bulldog AA):** unchanged. Researched DPS is 1.09x the Predator; per dollar about 1.6x; the AIRCRAFT scalar remains the lever.
- **12 (Prices):** a new fact: fully upgrading a GDI heavy costs about $8,000 in research, a Scrin heavy about $7,000 and the Nod roster about $26,000 plus uplinks, so "unit price plus research" is the honest figure.
- **13 (Priority):** changes. `Upgrade_GDIHEAmmo` reaches only two imported aircraft, so it matters less; the aircraft armor ladder matters more (Adaptive weakens Hammerhead_EP1's base armor).
- **14 (Retired units):** unchanged; add the two orphan Scrin units as a new item of the same kind.
- **15 (Live test):** extend the list. Besides Shockwave, Viper, Siren and Arcus: Phantasm sweep tick, Mastodon dual turrets, Zone Shatterer sweep, the 0.01 s gun cadence, the native Avatar beam tick, Wolf autocannon rate, Mammoth MK2 gun, Rhino deploy time, whether imported Scrin units get Scrin research and shields, who grants `Upgrade_CloakingFieldInvisibility`, and whether the Multifunction Upgrade Center can be built.
- **16 (Veterancy):** unchanged; all three lanes found the same shared veterancy.
- **Part C (resistance table):** add Scrin as in suggestion 1.
- **New questions from the Nod lane:** (a) Should Nod natives and imports share every upgrade, or may imports keep the import-only ones (EM Plating, Red Tiberium Core, the Multifunction aura)? (b) Is the Infantry Uplink as the Indra and Underminer gate intended? (c) Should the Underminer's LASER 100% armor weakness stay? (d) Do the owner's decision on BLAST rows and the Mastodon duel result need re-reading together before any number is chosen?
