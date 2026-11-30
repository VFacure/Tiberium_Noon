# Spells review: Tiberium Noon (TW and KW) against vanilla

Written by the reviewer, 2026-11-21, from the final 0.1.10 data of both editions (KW noon-012, TW compile-112-073 with the earlier airfield port). Data analysis only: nothing was launched or live-tested; effect lines come from data and localisation text, so rows marked UNVERIFIED need a live check. Status words: KEPT, RETUNED, REVAMPED, MOVED, ADDED, REMOVED, RESTORABLE (a removed power that can come back; effort and risk in the row).

**Update (2026-11-22):** Seed Tiberium, Tiberium Vein Detonation, Ichor Seed, Cloaking Field, Reconstruction Drones and the Nod Signature Generator are restored in both games (`SPELL_PARITY.md`); Rift and Avatar Commandeer stay removed by the owner order.
## Summary

| Game | Vanilla sidebar powers | Noon sidebar powers | Notes |
|---|---|---|---|
| Kane's Wrath (vanilla 1.2 vs Noon KW) | 53 | 74 | Table 1A: 11 kept, 16 retuned, 3 revamped, 6 moved, 12 removed, 5 unverified. Table 1B: 12 kept, 16 retuned, 3 revamped, 1 moved, 42 added. Table 2 (unit/structure abilities, 69 grouped rows): 20 kept, 16 retuned, 2 moved, 26 added, 4 removed. |
| Tiberium Wars (vanilla 1.9 vs Noon TW) | 29 | 75 | Noon TW rows (table B): 24 kept, 24 retuned, 4 moved, 2 revamped, 92 added, 8 removed (all 8 restorable), 11 unverified. About 40 of the added rows came with the Firestorm base, not from Noon itself. |

Owner moves as the data shows them: Mammoth Mk IV (TW) and the Eiffel are obtainable only through their support powers (Raining Mammoths 6500 and Eiffel Tower 6500; KW has the Mammoth Tank MK.II via Raining Mammoths); Scrin Ichor Allocation gives +10,000 (GDI and Nod +5,000); crawler call-ins cost 4500 with a 240 s recharge, free crawler choice costs 0 with 120 s; the MARV, Mammoth Walker, Redeemer and Dark Twilight epics and the Rhino and Thunderhead are queue moves (hubs), not powers, and are listed in the balance docs. Bloodhounds became Paladin Onslaught in TW (Armory, $5500, 480 s).

## What I would restore (owner shortlist, both games)

1. KW: ZOCOM and Steel Talons Bloodhounds and ZOCOM Airborne (highest value, subfaction identity).
2. KW: Marked of Kane Cloaking Field (90 s) and Magnetic Mines; Reaper-17 free Vibration Scan; Traveler-59 120 s Wormhole.
3. TW: re-add the dropped buttons Seed Tiberium, Tiberium Vein Detonation, Ichor Seed and Cloaking Field (modules are still on the structures: low effort, low risk; the reason they went is undocumented).
4. TW: Rift, Reconstruction Drones, Signature Generator and Avatar Commandeer only if wanted: Firestorm removed the modules, so it means editing Firestorm objects (some not decompilable by SageRecover, see DECISIONS.md earlier work).
5. Not worth restoring without a reason: KW Tiberium Hive, Railgun Accelerator, Decoy Temple.
Full shortlists with reasoning are at the end of each half.

---

## Spells review, Kane's Wrath half (2026-11-21)

Scope: every sidebar (player) power, structure/crawler power and unit ability for GDI, Nod, Scrin and the six subfactions.
Read-only analysis; nothing in the build was changed; no game launch.

**Sources.** Vanilla KW 1.2 = the official KW Mod SDK XML (`Documents\Codex\2026-09-13\...\KanesWrath-MODSDK-2020\KanesWrathXMLFiles`: `GlobalData/SpecialPowerTemplates.xml`, `System/PlayerSpellBook.xml`, structure and unit XML, `cnc3.str`). Noon KW 0.1.10 = the compile inputs (`KW/_Build/inputs/tw-golden` through `reports/source-conversion-map.json` to `source/kw-converted`, plus `source/kw-generated`, on top of the stock KW objects not overridden), the spell book (`kw-converted/GameObject_PlayerSpellBook.xml`), the player templates (`candidate/data/ini/playertemplate.ini`), and the docs `BALANCE_0.1.10.md`, `SUBFACTION_RESTORE.md`, `TECH_AUDIT.md`, `TECH_COVERAGE_IMPLEMENTED.md`, `JUMP_JET_FUMES.md`. Names and texts come from the Firestorm localisation source (`inputs/tw-final-r6-localization.str`) over `cnc3.str`; the shipped KW CSF may word them slightly differently.

**How powers work (both versions).** A power is a `SpecialPowerTemplate` (cost = `Money`, recharge = `ReloadTime`) hosted by an `OCLSpecialPower`-type module on a structure. Owning that structure grants the button; the spell book (`PlayerPowerManager` list) shows it in the sidebar. So "granted by" is the host structure. In Noon each subfaction uses an alias of the family structure. Cost is what the player pays on use; "0" means free (recharge only).

**Reading note.** Differences that are only compile defaults (`MaxCastRange`, `RestrictionType`, `IGNORE_MAP_EXTENTS`) are not counted as retunes. Noon values are Firestorm 1.12 values because Noon KW carries the Firestorm roster and powers.

### Counts

- Table 1A, vanilla sidebar powers, fate in Noon: 53 rows: KEPT 11, MOVED 6, REMOVED 12, RETUNED 16, REVAMPED 3, UNVERIFIED 5
- Table 1B, Noon sidebar powers, status vs vanilla: 74 rows: ADDED 42, KEPT 12, MOVED 1, RETUNED 16, REVAMPED 3
- Table 2, unit and structure abilities (grouped rows, vanilla vs Noon): 69 rows: ADDED 26, KEPT 20, MOVED 2, REMOVED 4, RETUNED 16, UNVERIFIED 1
- Status is the first word of the last column; a trailing note (for example 'REMOVED, RESTORABLE') is not counted separately. The Global Conquest metagame row (28 ops) counts as one UNVERIFIED row.

### Table 1A: Vanilla Kane's Wrath 1.2 sidebar powers and what Noon did with them

| Name | Faction | Granted by | Cost / recharge | Effect | Status in Noon |
|---|---|---|---|---|---|
| EMP | Neutral | EMP Control Center (map) | 0 / 180s | Disables mechanical units and structures in radius 200 | RETUNED: radius 125 ("EMP Strike") |
| Radar Scan | GDI/ZOCOM | Command Post | 300 / 120s | Removes shroud, reveals stealth, radius 200 | RETUNED: "Satellite Recon", 500 / 120s, radius 400, also reveals structures |
| Orca Strike | GDI | Air Tower | 500 / 90s | Orca bombing run | MOVED: same numbers, Command Post now also hosts it |
| GDI Airborne | GDI | Medical Bay | 1500 / 120s | Veteran rifle and missile squads by air | RETUNED: 2600, 2 Grenadier + 2 Missile squads; Air Tower also hosts |
| Bloodhounds | GDI | Air Tower | 3000 / 180s | Veteran Pitbulls and APCs | REVAMPED: same template id is now Paladin Onslaught, 5500 / 480s, three Laser Paladins; hosts Air Tower, Armory |
| Sharpshooter Team | GDI | Armory | 3500 / 240s | Veteran Sniper teams | RETUNED: 3600, 3 squads; Medical Bay also hosts |
| Zone Trooper Drop Pod | GDI | Space Command Uplink | 4500 / 120s | Veteran Zone Trooper squads | RETUNED: "Zone Army Drop Pod" 4100, 1 Raider + 2 Trooper squads |
| Shockwave Artillery | GDI | Space Command Uplink | 2000 / 180s | Sonic shell barrage | KEPT (radius 110 to 150 only) |
| Ion Cannon | GDI | Ion Cannon Control | 0 / 420s | Superweapon | RETUNED: 480s, radius 300 to 250 |
| Mjolnir Strike (no button text in stock; stub) | GDI | Space Command Uplink | 3000 / 420s | Orbital slugs | UNVERIFIED in vanilla (hidden stub); Noon makes it a real power ("Orbital Bombardment"), Advanced Battle Lab also hosts |
| Supersonic Air Attack (stub) | GDI | Space Command Uplink | 2000 / 300s | Fighters hit aircraft | UNVERIFIED in vanilla (stub); Noon makes it real, Advanced Battle Lab also hosts |
| Sonic Repulsion Field (stub) | GDI | Command Post | 500 / 15s | Armor buff | MOVED: now the research `Upgrade_SonicRepulsionField`, not a sidebar power |
| Railgun Accelerator (stub) | Steel Talons | ST Tech Center | 500 / 210s | Rail rate of fire | REMOVED as a power (the research Rail Accelerators exists in the Advanced Battle Lab) |
| ZOCOM Raider Drop Pod | ZOCOM | ZOCOM Uplink | 4500 / 120s | Raiders by pod | MOVED: merged into the GDI-family "Zone Raider Drop Pod" |
| ZOCOM Airborne | ZOCOM | ZOCOM Medical Bay | 1500 / 120s | As GDI Airborne | REMOVED (family GDI Airborne instead) |
| ZOCOM Bloodhounds | ZOCOM | ZOCOM Air Tower | 3000 / 180s | Pitbulls and APCs | REMOVED, RESTORABLE (see shortlist) |
| Steel Talons Bloodhounds | Steel Talons | ST Air Tower | 3500 / 180s | Pitbulls and Wolverines | REMOVED, RESTORABLE (see shortlist) |
| ZOCOM Bombing Run | ZOCOM | ZOCOM Power Store | 500 / 90s | Orca Strike copy | REMOVED (duplicate of the GDI power) |
| ZOCOM Hunter-Killer | ZOCOM | ZOCOM Power Store | 3500 / 240s | Sniper teams | REMOVED (duplicate of the GDI power) |
| Nuclear Missile | Nod | Temple of Nod | 0 / 420s | Superweapon | RETUNED: 480s |
| Decoy Army (Select + Spawn) | Nod | Operations Center | 500 / var | Visual cloned army | RETUNED: "Holographic Decoy", 500 / 60s |
| Radar Jamming Missile | Nod | Operations Center | 300 / 60s | Radars off | RETUNED: 500, 15 s stated |
| Catalyst Missile | Nod | Catalyst Research Center / Liquidation Facility | 2000 / 300s | Tiberium chain reaction | KEPT (radius 100 to 120) |
| Mine Drop | Nod | Hangar | 1500 / 180s | Stealth minefield | KEPT (now delivered by an aircraft; same numbers) |
| Seed Tiberium | Nod | Tiberium Liquidation Facility | 500 / 240s | Accelerate growth | RETUNED: 1000, aircraft delivery RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Tiberium Vapor Bomb | Nod | Liquidation Facility | 3500 / 300s | Vapor bomb | KEPT (Temple of Nod also hosts) |
| Shadow Strike Team | Nod | Secret Shrine | 2000 / 180s | Veteran Shadows | KEPT (2 squads stated, radius 30 to 40) |
| Cloaking Field | Nod | Operations Center | 3000 / 120s | Stealth vehicles, kills infantry | RETUNED: Tech Assembly Plant also hosts; now cloaks Cyborgs too RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Tiberium Vein Detonation | Nod | Liquidation Facility | 4000 / 420s | Blow up a field | RETUNED: 3000 / 240s RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Master Computer Countermeasures | Nod | Temple of Nod | 0 / 30s | Restores radar and EMP victims | RETUNED: 150s, now flagged as a player power |
| Redemption | Marked of Kane | Tech Assembly Plant | 750 / 140s | Militants become Awakened | REVAMPED: now Redemption Burrow Pod, 3600 / 150s, 3 Pummeler squads, Tech Assembly Plant and Temple host it (all Nod) |
| Cloaking Field (MoK) | Marked of Kane | MoK Ops Center | 3000 / 90s | Cloak with shorter recharge | REMOVED (family Cloaking Field, 120s) |
| Magnetic Mines (stub) | Marked of Kane | MoK Hangar | 1500 / 180s | Mines, no text | REMOVED (UNVERIFIED that it worked in stock) |
| Decoy Temple + fake nuke timer | Black Hand | BH Tech Assembly Plant / Decoy Temple | 500 / 300s | Fake temple | REMOVED (hard to restore: needs the BH decoy structure) |
| Power Signature Scan (stub) | Black Hand | BH Ops Center | 300 / 60s | Power scan | REMOVED |
| Laser Fencing (stub) | Nod | Ops Center, Tech Assembly Plant | 500 / 15s | Armor buff | MOVED: research `Upgrade_LaserFencing` |
| Reconstruction Drones | Scrin | Gateway | 1500 / 90s | Heals units | KEPT RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Tiberium Vibration Scan | Scrin | Control Center | 300 / 60s | Reveals fields and harvesters | RETUNED: "Ichor Vibration Scan", 250, 15 s |
| Reaper-17 Vibration Scan | Reaper-17 | R17 Control Center | 0 / 60s | Free scan | MOVED: merged into the family scan (250) |
| Lightning Spike | Scrin | Control Center | 1500 / 120s | Defence tower | KEPT |
| Swarm | Scrin | Control Center | 1500 / 150s | Buzzers | RETUNED: 1200 |
| Mothership | Scrin | Signal Transmitter | 5000 / 150s | Summon Mothership | KEPT |
| Rift | Scrin | Rift Generator | 0 / 420s | Rift superweapon | KEPT |
| Stasis Shield | Scrin | Stasis Chamber | 2000 / 360s | Stasis dome | KEPT |
| Phase Field | Scrin | Reactor | 1500 / 180s | Phase vehicles | KEPT (text now says invulnerable, speed -10 %) |
| Wormhole | Scrin / Reaper-17 | Signal Transmitter | 2000 / 240s | Two portals | RETUNED: 3500 |
| Traveler-59 Wormhole | Traveler-59 | T59 Signal Transmitter | 2000 / 120s | Faster wormhole | MOVED: merged into the family Wormhole (240s) |
| Temporal Wormhole (stub) | Traveler-59 | T59 Reactor | 1200 / 360s | Slows an area | UNVERIFIED in vanilla (stub); Noon: real power, 2500, family-wide |
| Alien Seed Tiberium (stub) | Scrin | Control Center | 1000 / 200s | Mini field | UNVERIFIED in vanilla (stub); Noon: real "Ichor Seed", 240s |
| Shock Trooper Pods | Reaper-17 | R17 Transmitter | 3000 / 90s | Pods (stub) | REMOVED (family has Blink Trooper Pods) |
| Summon Tiberium Hive (stub) | Scrin | Control Center | 1000 / 120s | Hive | REMOVED |
| Overlord's Wrath (stub) | Scrin | Signal Transmitter | 4000 / 420s | Asteroids | REVAMPED: Noon version is on the Rift Generator, 0 / 480s |
| Global Conquest metagame ops (28: Rise Insurrection, Friends of Nod, Ion Blast, State of Emergency, Plague, Eradicate, ...) | all | metagame stores | n/a | GC strategic ops | UNVERIFIED: out of the sidebar book in Noon; stock objects untouched; GC not live-checked |

### Table 1B: Tiberium Noon KW 0.1.10 sidebar powers

Hosts are the main-family structures; each subfaction uses the aliased copy (Steel Talons and ZOCOM = GDI, Black Hand and Marked of Kane = Nod, Reaper-17 and Traveler-59 = Scrin). Status is versus vanilla KW.

| Name | Faction | Granted by | Cost / recharge | Effect | Status vs vanilla |
|---|---|---|---|---|---|
| EMP Strike | all | EMP Control Center (map) | 0 / 180s | Disables mechanical units in radius 125 | RETUNED |
| Bombard Spotted Target | all | spotter units | 0 / 20s | Artillery on a spotted target (Cobra, Shadow beacon, Sniper, Zone units, Mothership) | KEPT (more spotters) |
| Satellite Recon | GDI | Command Post | 500 / 120s | Shroud, stealth and structures, radius 400 | RETUNED |
| Orca Strike | GDI | Air Tower, Command Post | 500 / 90s | Orca bombing run | MOVED (host added) |
| GDI Airborne | GDI | Air Tower, Medical Bay | 2600 / 120s | 2 Grenadier + 2 Missile vet squads | RETUNED |
| Paladin Onslaught | GDI | Air Tower, Armory | 5500 / 480s | Three Laser Paladins | REVAMPED (was Bloodhounds) |
| Sharpshooter Team | GDI | Armory, Medical Bay | 3600 / 240s | 3 vet Sniper squads | RETUNED |
| Medic Support Team | GDI | Medical Bay | 2400 / 240s | 3 heroic Combat Medic squads | ADDED |
| Colossus Retribution | GDI | Armory | 6000 / 370s | Three Colossi | ADDED |
| Zone Army Drop Pod | GDI | Space Command Uplink | 4100 / 120s | 1 Raider + 2 Trooper vet squads | RETUNED |
| Zone Raider Drop Pod | GDI | Space Command Uplink | 4500 / 120s | Raider squads by pod | ADDED (the ZOCOM one, now GDI-wide) |
| Shockwave Artillery | GDI | Space Command Uplink | 2000 / 180s | Sonic barrage | KEPT |
| Kodiak Battlecruiser | GDI | Space Command Uplink | 4000 / 150s | Calls one Kodiak | ADDED |
| Supersonic Air Attack | GDI | Advanced Battle Lab, Uplink | 2000 / 300s | Fighters hit aircraft | ADDED (stub made real) |
| Orbital Bombardment | GDI | Advanced Battle Lab, Uplink | 3000 / 420s | Orbital slugs | ADDED (stub made real) |
| Ion Cannon | GDI | Ion Cannon Control | 0 / 480s | Superweapon | RETUNED |
| Wave Force | GDI | Armory | 4500 / 350s | Two vet Zone Shatterers | ADDED |
| Raining Mammoths | GDI | Advanced Battle Lab | 6500 / 380s | Two Mammoth Tank MK.II by drop pod; the only way to get that unit (no queue). KW has no Mammoth Mk IV | ADDED (owner move) |
| Juggernaut Delivery | GDI | Advanced Battle Lab | 6000 / 380s | Two Juggernaut Mk.IVs | ADDED |
| GDI Offensive Crawler | GDI | Space Command Uplink | 4500 / 240s | Paid crawler dropped at the target | ADDED |
| GDI Defensive Crawler | GDI | Space Command Uplink | 4500 / 240s | Paid crawler drop | ADDED |
| GDI Support Crawler | GDI | Space Command Uplink | 4500 / 240s | Paid crawler drop | ADDED |
| Orbital Offensive Crawler Deployment | GDI | free provider object (not a structure) | 0 / 120s | Free crawler drop | ADDED |
| Orbital Defensive Crawler Deployment | GDI | free provider object | 0 / 120s | Free crawler drop | ADDED |
| Orbital Support Crawler Deployment | GDI | free provider object | 0 / 120s | Free crawler drop | ADDED |
| InOps OpStart | GDI | requisitions provider | 0 / 300s | +$5,000 starting funds | ADDED (UNVERIFIED that this button is the "Supply Requisition" the owner means) |
| Holographic Decoy | Nod | Ops Center | 500 / 60s | Visual army clone (Select then Spawn) | RETUNED |
| Radar Jamming Missile | Nod | Ops Center | 500 / 60s | Radars off 15 s | RETUNED |
| Spy Plane | Nod | Hangar | 500 / 120s | Reveals shroud, stealth, structures | ADDED |
| Black Disciple Support | Nod | Hangar | 2400 / 180s | 3 vet Black Hand squads | ADDED |
| Mine Drop | Nod | Hangar | 1500 / 180s | Aircraft lays stealth mines | KEPT |
| Shadow Strike Team | Nod | Secret Shrine | 2000 / 180s | 2 vet Shadow squads | KEPT |
| Cloaking Field | Nod | Ops Center, Tech Assembly Plant | 3000 / 120s | Stealths vehicles and Cyborgs, hurts infantry | RETUNED RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Phantom Army | Nod | Tech Assembly Plant | 4800 / 180s | 3 vet Stealth Tanks | ADDED |
| Catalyst Missile | Nod | Catalyst Research / Liquidation Facility | 2000 / 300s | Chain reaction | KEPT |
| Seed Tiberium | Nod | Liquidation Facility | 1000 / 240s | Aircraft sprays liquid Tiberium | RETUNED RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Tiberium Vein Detonation | Nod | Liquidation Facility | 3000 / 240s | Blow up a field | RETUNED RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Tiberium Vapor Bomb | Nod | Liquidation Facility, Temple | 3500 / 300s | Vapor bomb | KEPT |
| Leviathan Airship | Nod | Temple | 4000 / 150s | Calls one Leviathan | ADDED |
| Redemption Burrow Pod | Nod | Tech Assembly Plant, Temple | 3600 / 150s | 3 Pummeler squads | REVAMPED (was Redemption) |
| Master Computer Countermeasures | Nod | Temple | 0 / 150s | Restores radar and EMP victims | RETUNED |
| Nuclear Missile | Nod | Temple of Nod | 0 / 480s | Superweapon | RETUNED |
| Eiffel Tower | Nod | Temple | 6500 / 380s | Two Eiffels by drill pod; the only way to get that (Nod) unit | ADDED (owner move) |
| Frontline Furnace | Nod | Temple | 6000 / 320s | Three Flame Tank Mk.IIs | ADDED |
| Prowling Artists | Nod | Temple | 6000 / 300s | Three Stealth Tank Mk.IIs | ADDED |
| Faithful Liberators | Nod | Tech Assembly Plant | 2500 / 260s | 2 Black Hand + 2 Tiberium Trooper squads | ADDED |
| Purifier Surprise | Nod | Tech Assembly Plant | 6000 / 320s | Three Purifiers | ADDED |
| Praying Mantis | Nod | Liquidation Facility | 5000 / 300s | Four ground Mantis AA vehicles (the aerial Mantis was deleted in earlier work) | ADDED |
| Nod Offensive Crawler | Nod | Liquidation Facility | 4500 / 240s | Paid crawler drop | ADDED |
| Nod Defensive Crawler | Nod | Liquidation Facility | 4500 / 240s | Paid crawler drop | ADDED |
| Nod Support Crawler | Nod | Liquidation Facility | 4500 / 240s | Paid crawler drop | ADDED |
| Subterranean Offensive Crawler Deployment | Nod | free provider | 0 / 120s | Free crawler drop | ADDED |
| Subterranean Defensive Crawler Deployment | Nod | free provider | 0 / 120s | Free crawler drop | ADDED |
| Subterranean Support Crawler Deployment | Nod | free provider | 0 / 120s | Free crawler drop | ADDED |
| Kane's Blessing | Nod | requisitions provider | 0 / 300s | +$5,000 funds | ADDED (UNVERIFIED mapping, as above) |
| Reconstruction Drones | Scrin | Gateway | 1500 / 90s | Heals allies | KEPT RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Infestation Spore Pod | Scrin | Gateway | 1500 / 90s | Pod with ichor radiation | ADDED |
| Spectral Scan | Scrin | Control Center | 250 / 60s | Reveals enemy tech structures 15 s | ADDED |
| Ichor Vibration Scan | Scrin | Control Center | 250 / 60s | Reveals fields and harvesters 15 s | RETUNED |
| The Swarm | Scrin | Control Center | 1200 / 150s | Buzzer swarm | RETUNED |
| Lightning Spike | Scrin | Control Center | 1500 / 120s | Defence tower | KEPT |
| Ichor Seed | Scrin | Control Center, Reactor | 1000 / 240s | Mini Ichor field | ADDED (stub made real) RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Stasis Shield | Scrin | Stasis Chamber | 2000 / 360s | Stasis dome | KEPT |
| Phase Field | Scrin | Reactor | 1500 / 180s | Phase vehicles | KEPT |
| Wormhole | Scrin | Signal Transmitter | 3500 / 240s | Two portals | RETUNED |
| Temporal Wormhole | Scrin | Signal Transmitter, T59 Reactor | 2500 / 360s | Slows area and production | ADDED (stub made real) |
| Mothership | Scrin | Signal Transmitter | 5000 / 150s | Summon one Mothership | KEPT |
| Blink Trooper Pods | Scrin | Signal Transmitter | 2600 / 90s | 3 vet Shock Trooper squads | ADDED |
| Subterranean Ichor Pods | Scrin | Signal Transmitter | 2700 / 120s | 3 vet Ravager squads at an Ichor field | ADDED |
| Orbital Ion Storm | Scrin | Storm Obelisk | 2000 / 240s | Several ion storms | ADDED |
| Overlord's Wrath | Scrin | Rift Generator | 0 / 480s | Asteroid rift | REVAMPED (was a 4000 stub on the Transmitter) |
| Rift | Scrin | Rift Generator | 0 / 420s | Rift superweapon | KEPT |
| Teleport Mobile Warp Beacon Armada | Scrin | free provider | 0 / 99999s | Three Mobile Warp Beacons (opening only) | ADDED |
| Ichor Allocation | Scrin | requisitions provider | 0 / 300s | Scrin starting money; owner's the earlier raise to +$10,000 (`FSC_C43_SupplyClickMoneyAlien`; GDI and Nod stay +$5,000) | ADDED (owner move; exact button mapping UNVERIFIED) |

Not on the sidebar but changed in 0.1.10: Mammoth Mk IV does not exist in KW, so its role (power-only delivery) is the Mammoth Tank MK.II via Raining Mammoths. The MK.II and the Eiffel lost their queue and uplink prerequisite; Rhino and Thunderhead moved to the Reclamator Hub only. Crawler powers are the owner's free and paid crawler delivery.

### Table 2: unit and structure abilities (vanilla vs Noon)

Helper variants (Dispatch, Trigger, GetInRange, Select) are grouped under one row. Subfaction-only units are not buildable in Noon (accepted by the owner), so their abilities are REMOVED from play though the stock data is still shipped.

| Ability | Unit / structure | Vanilla | Noon | Status |
|---|---|---|---|---|
| Jump Jets (Get to range + Fire) | Zone Trooper, Raider, Defender | 10s | 8s | RETUNED (Firestorm 8s) |
| Jump Jets | Zone Lancer, Zone Enforcer | not present | 8s, copied modules | ADDED (fumes earlier work) |
| Jump Jets + satchel | Zone Commando | 10s satchel combo | 15s satchel combo | RETUNED |
| Jump Jets | GDI Wolverine | not present | 15s | ADDED |
| Call for Transport | GDI units | 200 / 120s | 250 / 120s | RETUNED |
| Call for Transport | Nod units | 200 / 120s | 250 / 120s | RETUNED |
| Call for Transport | Mutants | not present | 250 / 120s | ADDED |
| Call for Transport | ZOCOM / Steel Talons units | 200 | not on roster (ZOCOM one stays on Zone Shatterer) | REMOVED |
| Drop off (evacuate) | APC, Hammerhead, Carryall, transports | 0s | 0s | KEPT |
| Dig In | Rifle, Missile soldiers | 60s | 60s | KEPT |
| Lay Minefield | GDI APC | 300 / 60s | Engineer "Lay Mines" 20s instead | MOVED (UNVERIFIED) |
| EMP Grenades | Grenadier | 30s | 30s | KEPT |
| Charge Defenses / Reflector | Beam Cannon | 20s | 20s | KEPT |
| Charge Defenses | Spider Drone, Stingray, Shock Trooper | not present | 0-20s | ADDED |
| Targeted Repair (vehicle, structure, aircraft, unit) | War Factory, Battle Base, Orca Fortress, Engineer, MRT | 1s | 0s on more hosts | RETUNED |
| Glider (lift off, land) | Shadow squads | 0 | 0 | KEPT |
| Explosive Charge / Satchel | Commando, Shadow | 30s | 30s | KEPT |
| Booby Trap | Saboteur | 100 / 20s | tech building 250 | RETUNED |
| Stratofighter | FireHawk | 20s | 20s | KEPT |
| Recall all Aircraft | Air Tower, Hangar, Airfield, Warp Beacon | 0 | 0 | KEPT |
| Sensor Pod | Orca | 60s, var cost | 500 / 60s, plus Allies variant | RETUNED |
| Pulse Scan | Orca | 60s | 60s | KEPT |
| Call Airstrike | Sniper | 300s | 300s | KEPT |
| Signature Generator | Venom | 1s | 1s | KEPT RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| EMP Burst | Scorpion Buggy | 10s | not on the Noon roster | REMOVED |
| EMP Blast | Cyborgs, Pummeler | 30s, radius 30 | 30s, radius 50 | RETUNED |
| EMP Blast | Cyborg Commando | not present | 60s | ADDED |
| EMP Blast improved | Marked of Kane cyborgs | 30s | on Enlightened | MOVED |
| Deploy Artillery Beacon | Shadow squad | 60s | 30s | RETUNED |
| Spot Beacon Bombard | Specter / Mobile Artillery | 20s, range 50000, min 300 | range 999999, min 150, radius 100 | RETUNED |
| Spot Target Bombard | Juggernaut | 20s | 20s, upgraded variant | RETUNED |
| Rage Generator | Redeemer | 60s | 75s | RETUNED |
| Avatar commandeer set (about 18 powers) | Avatar, Harbinger | none | same | KEPT |
| Disruption Pod | Vertigo | var cost / 60s | 250 / 60s | RETUNED |
| Mind Control | Mastermind | 30s | 30s | KEPT |
| Mind Control | Cultist | 20s, range 200 | 30s, range unlimited | RETUNED |
| Mind Control | Eradicator, Mechapede, Mastermind (structures) | not present | 30-60s | ADDED |
| Teleport Units | Mastermind | 20s | select 0s | RETUNED |
| Blink Pack | Shock Trooper | 30s | 30s (needs Blink Packs research) | KEPT |
| Blink Pack | Reaver, Eradicator, Conqueror | not present | 30-60s | ADDED |
| Tiberium / Ichor Agitation | Stalker (vanilla) / Ravager | 45s | 45s | KEPT |
| Ichor Agitation Blue | Contaminator | not present | 45s | ADDED |
| Conversion Beam | Devourer | 10s | 5s, also Annihilator, Guardian | RETUNED |
| Combine / Uncombine Buzzers | Buzzers and vehicles | 0 | 0 | KEPT |
| Ion Storm | Planetary Assault Carrier | 60s | 60s | KEPT |
| Ion Storm | Conqueror Battleship | not present | 60s | ADDED |
| Teleport | Eradicator Hexapod | 30s | 30s | KEPT |
| Corrosive Ichor Field | Irradiator | none | Green / Blue deploy | ADDED |
| Ground / water mode toggle | Scrin hover vehicles | none | 0s | ADDED |
| Phase Barrier toggle | Assimilator | none | 60s | ADDED |
| Return to Producer / Refinery | aircraft / Harvesters | 0 | 0 | KEPT |
| Mechapede add modules (4) | Mechapede | 100 / 1s | same | KEPT (UNVERIFIED: host object is stock `AlienCustomizableVehicle`) |
| Overload Beam (self-stun) | ST / ZOCOM Improved Sonic Tank | 0s | not on roster | REMOVED |
| Adaptive Armor | Titan, Mammoth, Predator (ST) | 10s | not on roster | REMOVED |
| Disguise, Capture Control Point, dummy triggers | various | n/a | n/a | UNVERIFIED (engine helpers) |
| Helldive | Eiffel | none | 100s | ADDED |
| Stinging Scorpions | Montauk | none | 240s | ADDED |
| Devils Greeting | Montauk | none | 240s | ADDED |
| Link Up | Obelisk of Revelation | none | 30s | ADDED |
| EMP Resonator | Arbiter | none | 180s | ADDED |
| Full Sender | Hammerhead EP1 | none | 60s | ADDED |
| Global Stealth Scan | Spy Satellite, ASAT Defense, Control Node | none | 2000 / 120s | ADDED (UNVERIFIED that these hosts are buildable in Noon KW) |
| Unpack Crawler (aircraft form) | Support Crawlers | none | 0s | ADDED |
| Phase Shield | Phase Generator | none | 240s | ADDED |
| Subterranean Move | Toxin Tank | none | 30s | ADDED |
| Deploy Combat Medic Team | Medic squad | none | 8s | ADDED |
| Disable Flight Mode | Razorback | none | 10s | ADDED |
| Dig In | Avenger, Beam Cannon | none | 0s | ADDED |
| AI deploy and opening powers (`SpecialPower_FR_AI*`) | AI controllers | none | 1s-300s | ADDED (AI only, invisible to players) |

### Subfactions, summary

- All six are playable in Noon and use their family's spell book (`playertemplate.ini`: SpellBook = PlayerSpellBook; starting building = the family deployment beacon).
- Every subfaction-only power in stock (ZOCOM Airborne, two Bloodhounds, Bombing Run, Raider pods; Marked of Kane Cloaking and Magnetic Mines; Black Hand Decoy Temple and Power Signature Scan; Reaper-17 Shock Pods and Vibration Scan; Traveler-59 Wormhole; Steel Talons Railgun Accelerator) is gone from play. The data is still inside the stock stream under the mod.
- Global Conquest subfaction armies: see `GC_SUBFACTION_SPAWN.md` (no cause proven).

### What I would restore (KW shortlist)

1. **ZOCOM and Steel Talons Bloodhounds, ZOCOM Airborne.** Low effort, low-medium risk. Stock data is intact; add a `PlayerPowerManager` entry and a host module on the aliased Air Tower and Medical Bay. Catch: `author_campaign_structure_aliases.py` regenerates every alias from the family object, so the host change has to live in the generator or behind a faction gate.
2. **Marked of Kane 90s Cloaking Field and Magnetic Mines.** Low-medium effort. They were stubs with no UI text, so they need button and strings. Fits "subfaction signature extras" (DECISIONS item 1, still unanswered).
3. **Reaper-17 free Vibration Scan and Traveler-59 120s Wormhole.** Low effort numbers on the family powers behind the faction upgrades; they went away because merging was the simplest route to one spell book. Medium risk (faction gate).
4. **Tiberium Hive summon and Railgun Accelerator.** Both were unlabeled stubs; whether they ever worked in stock is unknown. High effort, unclear gain. Do not restore blindly.
5. **Sonic Repulsion Field and Laser Fencing as sidebar powers.** They are researches by design (TECH_AUDIT); leave as is.
6. **Decoy Temple (Black Hand).** Hard: needs the stock decoy structure and its fake nuke timer. Skip unless asked.
7. **Original Redemption (militants become Awakened).** The Burrow Pod reuses the id, so a restore needs a new id; low value.

### Open items (UNVERIFIED)

- Whether the Noon "InOps OpStart / Kane's Blessing / Ichor Allocation" buttons are the ones the owner calls Supply Requisition. The earlier text names `FSC_C43_SupplyClickMoney[Alien]`; the provider powers found are `SpecialPower_FSC_EmergencyRequisitions*`.
- The stock stub powers (Mjolnir, Supersonic, Temporal Wormhole, Ichor Seed, Hive, Railgun Accelerator, Magnetic Mines, Power Signature Scan) were hidden or unlabeled in stock; whether stock players could use them was not tested.
- Global Conquest metagame ops after the spell-book rewrite.
- All of this is data analysis; no live game test was made.


---

## Spells review, Tiberium Wars half (Tiberium Noon TW 0.1.10 against vanilla Tiberium Wars 1.9)

Written by the reviewer, read-only analysis, 2026-11-21. Not committed. The parent merges this into `SPELLS_REVIEW.md`.

### Counts

Tiberium Noon TW rows (table B): **154** powers/abilities; vanilla 1.9 rows (table A): **59** (26 sidebar powers, the rest unit and structure abilities). Vanilla 1.9 has **29** sidebar powers in `PlayerSpellBook`; the Firestorm base makes it 49; Noon makes it 75 (`GameObject:PlayerSpellBook`, three layers decompiled).

| Status (final state vs vanilla 1.9) | Rows |
|---|---|
| KEPT | 24 |
| RETUNED | 24 |
| MOVED | 4 |
| REVAMPED | 2 |
| ADDED | 92 |
| REMOVED | 8 |
| RESTORABLE (subset of REMOVED, with effort/risk) | 8 |
| rows carrying an UNVERIFIED mark | 11 |

How the status was decided: all three layers were decompiled with the project's SageRecover (stock 1.9 streams `static_common` to `_9` read from the game install; Firestorm 1.12 base `_Build/decompiled/base112.zip`; the Noon data stream `compile-112-073`) and every SpecialPowerTemplate, its LogicCommand, the provider object modules and the OCL were compared field by field. "Firestorm" in a status means the change already exists in the Firestorm 1.12 base; "Noon" means the Noon/Resonance data stream changed it on top. Where a row has several moves the primary status is the first word; REMOVED rows that Noon removed after Firestorm added them count as REMOVED. Sidebar powers are those listed in `PlayerSpellBook`; costs are the template `Money` (negative = price), recharge is `ReloadTime`.

Facts that matter before reading the tables:

- Many rows added by "Firestorm base" are Kane's Wrath-style powers and units that the Firestorm mod brought into the TW roster (Medic Team, Spy Plane, Mjolnir, Leviathan, Kodiak, Temporal Wormhole, Ravager Pods and so on). They are ADDED against vanilla 1.9 even though they are not Noon's own work.
- `GDIPowerStore`, `NODPowerStore` and `AlienPowerStore` are hidden monitor objects (Eva "ready" announcements and recharge monitors); they are not the grantor of any power. `FSC_CampaignSpellBook*` objects only expose the campaign spellbook. Both are left out of the "granted by" column.
- The owner's "Mammoth Mk IV" is the unit `FSC_GDIMammothTank_EP1`, shown in game as "Mammoth Tank Mk.II" (`TW/SESSION_STATE.md`); there is no unit named Mammoth Mk IV. The Juggernaut Mk.IV is a different unit, also delivered only by a power.
- Live behaviour of anything here was not tested (no game boot by order); every effect line is read from data and strings.

### Owner's recent moves, as they show in the spells

| Move | What the data says |
|---|---|
| Mammoth Tank Mk.II and the Eiffel only through their support powers | `FSC_SpecialPowerGDIRainingMammoths` (Advanced Battle Lab, $6500, 380 s, two tanks) and `FSC_SpecialPowerNODDrillerPodSummonEiffel` (Temple, $6500, 380 s, two Eiffels) are the only sources; both units were removed from every War Factory, Reclamator Hub, Drop Zone, Warmech Facility and crawler queue and lost their Uplink prerequisite (`BALANCE_0.1.10.md` second list, A). |
| Scrin starting-money power +$10,000 | `SpecialPower_FSC_EmergencyRequisitionsAlien` ("Ichor Allocation") now creates `FSC_SupplyClickMoneyAlien` (`AutoDepositUpdate DepositAmount` 10000); GDI "InOps OpStart" and Nod "Kane's Blessing" stay at $5,000. One use per game, 300 s template recharge, provider created by the MCV / Construction Yard. |
| MARV, Mammoth Walker (MK2), Redeemer, Dark Twilight epics | Taken out of the Offensive Crawlers (player and AI copies); they stay in the Reclamator Hub (GDI) and Warmech Facility (Nod). Queue change, not a power. |
| Rhino and Thunderhead | Removed from the Defensive Crawler and the Dropship Bay, added to the Reclamator Hub; prerequisite changed from the crawler uplink to the Advanced Battle Lab. |
| Crawler call-ins | Six paid call-ins (`SpecialPower_FSC_Spawn{GDI,NOD}{Defensive,Offensive,Support}Crawler`, $4500, 240 s, GDI needs the Space Command Uplink, Nod the Tiberium Liquidation Facility) and the one-per-game free choice (`SpecialPower_FSC_Free*Crawler`, plus the Scrin Mobile Warp Beacon armada) are sidebar powers in the Noon spellbook. Crawler construction radius was halved in 0.1.10. |
| Combat Support Airfield / Air Support Tower | Not spells themselves: they repair and rearm aircraft on four pads and carry the stock Recall all Aircraft command; built from the Support Crawler structure tab. Shown in the Recall row below. |

### Table A. Tiberium Wars 1.9 vanilla

Last column: what became of the row in Noon TW (full wording in table B).

| Name | Faction | Granted by | Cost / recharge | Effect | Noon fate |
|---|---|---|---|---|---|
| Bloodhounds | GDI | GDIAirTower | $3000 / 180s | Deploys several Veteran Pitbulls and Veteran APCs to the battlefield \n \n | REVAMPED + MOVED + RETUNED: now "Paladin Onslaught", three Laser Paladin tanks (was Veteran Pitbulls + APCs); Air Tower -> Armory; $3000/180s -> $5500/480s (Firestorm first moved cost to $3600, Noon made the rest) |
| GDI Airborne | GDI | GDIMedicalBay | $1500 / 120s | Deploys several Veteran Rifleman and Missile Squads to the battlefield \n \n | MOVED Medical Bay -> Air Tower (Firestorm); REVAMPED payload 2 Grenadier + 2 Missile squads (was Rifle + Missile); cost $1500 -> $2600 (Firestorm) |
| Ion Cannon | GDI | GDIIonCannonControl | free / 420s | Fire the devastating Ion Cannon at any location on the battlefield \n \n | RETUNED recharge 420 s -> 480 s (Firestorm); target now spawns a shroud revealer instead of the civilian-destroy object |
| Orca Strike | GDI | GDIAirTower | $500 / 300s | Orders several Orca Attack Aircraft to bombard a location on the battlefield \n \n | MOVED Air Tower -> Command Post (Firestorm); RETUNED recharge 300 s -> 90 s; Orca strike OCL changed (exact change UNVERIFIED), cost unchanged $500 |
| Radar Scan | GDI | GDICommandPost | $300 / 120s | Removes the shroud and reveals stealthed units for a short period of time \n \n | RETUNED cost $300 -> $500 (Firestorm); renamed "Radar Scan" -> "Satellite Recon" |
| Sharpshooter Team | GDI | GDIArmory | $3500 / 240s | Deploys several Veteran Sniper Teams to the battlefield \n \n | MOVED Armory -> Medical Bay (Firestorm); RETUNED $3500 -> $3600, now 3 Sniper squads |
| Shockwave Artillery | GDI | GDISpaceCommandUplink | $2000 / 180s | Sonic Artillery shells bombard an area for Blast and EMP damage \n \n | KEPT |
| Zone Trooper Drop Pods | GDI | GDISpaceCommandUplink | $4500 / 120s | Launches Zone Troopers into orbit, allowing them to be deployed anywhere on the battlefield | RETUNED cost $4500 -> $4100 (Firestorm); renamed "Zone Trooper Drop Pods" -> "Zone Army Drop Pod" |
| Catalyst Missile | Nod | NODTiberiumLiquidationFacility | $2000 / 300s | Launches a Catalyst Missile that causes a destructive chain reaction when contacting Tiberium \n \n | KEPT |
| Cloaking Field | Nod | NODOperationsCenter | $3000 / 120s | Stealths allied vehicles in the target area \n Causes devastating damage to allied and enemy infantry \n \n | MOVED Operations Center -> Tech Assembly Plant (Firestorm), then REMOVED by Noon (Tech Assembly Plant command set has no button; module kept). RESTORABLE, effort low / risk low: the structure still carries the module and the command exists; re-add the Command_* to the structure command set (one LogicCommandSet recompile, build_b12 pattern); check free button slots. Reason UNVERIFIED RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Decoy Army | Nod | NODOperationsCenter | $500 / 60s | Creates a purely visual cloned army of units \n Can only be used on ground units \n \n | RETUNED renamed "Decoy Army" -> "Holographic Decoy" |
| Mine Drop | Nod | NODHangar | $1500 / 180s | Places a stealthed minefield on the battlefield \n \n | KEPT (text reworded only) |
| Nuclear Missile | Nod | NODTempleOfNOD | free / 420s | Launches a Nuclear Missile from the Temple of Nod \n \n | RETUNED recharge 420 s -> 480 s (Firestorm); same shroud-revealer swap as the Ion Cannon |
| Radar Jamming Missile | Nod | NODOperationsCenter | $750 / 60s |  | RETUNED cost $750 -> $500 (Firestorm) |
| Seed Tiberium | Nod | NODTiberiumLiquidationFacility | $500 / 240s | Sprays an area with Liquid Tiberium, accelerating the rate of Tiberium growth \n \n | REMOVED from the player (Noon): the Liquidation Facility keeps the dispatch module but its command set no longer has the button; had been $500 -> $1000 (Firestorm). RESTORABLE, effort low / risk low: the structure still carries the module and the command exists; re-add the Command_* to the structure command set (one LogicCommandSet recompile, build_b12 pattern); check free button slots. Reason UNVERIFIED (no doc; likely button slots taken by the crawler call-ins and Mantis) RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Shadow Strike Team | Nod | NODSecretShrine | $1600 / 180s | Deploys several squads of Veteran Shadows to the battlefield \n \n | RETUNED $1600 -> $2000 (Firestorm); now 2 squads of Veteran Shadows |
| Tiberium Vapor Bomb | Nod | NODTiberiumLiquidationFacility | $3500 / 300s | An aircraft drops a vapor bomb on the battlefield \n \n | MOVED NODTiberiumLiquidationFacility -> NODTemple (Firestorm) |
| Lightning Spike | Scrin | AlienControlCenter | $1000 / 120s | Creates a Lightning Spike defense tower at the desired location \n \n | RETUNED cost $1000 -> $1500 (Firestorm) |
| Phase Field | Scrin | AlienReactor | $1500 / 180s | Phases vehicles so they are partially in another dimension and cannot attack \n Armor of phased units increased substantially \n \n | KEPT (text reworded only) |
| Reconstruction Drones | Scrin | AlienGateway, AlienSignalTransmitter | $1500 / 90s | Repairs units over time around the target location \n \n | REMOVED by Firestorm (Gateway and Signal Transmitter carry neither module nor command). RESTORABLE, effort medium / risk medium: edits to two Firestorm structure objects, some of which SageRecover cannot decompile (DECISIONS earlier work); template, command and OCL still exist RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Rift | Scrin | AlienRiftGenerator | free / 420s | Opens a Rift that damages everything over time in a large radius \n \n | REMOVED by Firestorm (the Rift Generator now fires Overlord's Wrath; module and command gone). RESTORABLE, effort medium / risk medium (object edit); two superweapons on one structure, UI fit UNVERIFIED |
| Stasis Shield | Scrin | AlienStatisChamber | $2000 / 360s | Creates a shield over an area that disables and protects any units inside \n \n | REVAMPED (Firestorm): effect object swapped from AlienCrystalShield to AlienCrystalShieldDummyObject (new behaviour UNVERIFIED) |
| Summon Mothership | Scrin | AlienSignalTransmitter | $5000 / 150s |  | RETUNED: OCL data changed (Firestorm; what changed UNVERIFIED) |
| The Swarm | Scrin | AlienControlCenter | $1500 / 150s | Spawns a swarm of Buzzers that engulfs the targeted area \n \n | RETUNED cost $1500 -> $1200 (Firestorm) |
| Tiberium Vibration Scan | Scrin | AlienControlCenter | $500 / 60s |  | RETUNED cost $500 -> $250 (Firestorm) |
| Wormhole | Scrin | AlienSignalTransmitter | $2000 / 240s | Creates two portals on the battlefield \n Both allied and enemy units can travel instantly between the two portals \n \n | RETUNED cost $2000 -> $3500 (Firestorm); wormhole OCL data changed (UNVERIFIED what) |
| Drop off | All | GDIAPC, GDIV35Ox, GDIV35Ox_CallSupportBloodhound, GDIV35Ox_CallSupportBloodhound_APC (+8) | free / 0s | Drop off all garrisoned units at a selected location \n \n | KEPT (text reworded only) |
| Unpack Drone Ship | All | AlienExplorer, AlienMCV, AlienMCVUnpacking, CivilianTransport (+6) | free / 0s | Unpack the Drone Ship into a Drone Platform \n \n | KEPT |
| Bombard Spotted Target | GDI | GDIJuggernaught | free / 20s | Launches a volley of fire near a Sniper Team's vision radius \n \n | RETUNED (Firestorm): split into Dispatch + Dummy templates; min range 300 -> 150, max range 50000 -> 999999, radius 50 -> 100 |
| Call for Transport | GDI | GDIAPC, GDICommando, GDIEngineer, GDIGrenadeSoldierSquad (+7) | $500 / 120s | Calls a V-35 Ox to immediately pick up the Infantry \n The Infantry can then be transported anywhere on the battlefield \n \n Requires Airfield \n | RETUNED cost $500 -> $250 (Firestorm); providers widened to the Firestorm/Resonance GDI roster |
| Deploy Sensor Pod | GDI | GDIOrca, GDIOrca_Airstrike, GDIOrca_BombingRun | $200 / 60s | Launch a sensor that reveals the nearby shroud and stealth \n Can also be attached to enemy vehicles or structures \n \n | RETUNED cost $200 -> $500 (Firestorm) |
| Dig In | GDI | GDIRifleSoldierSquad | free / 60s | The Riflemen create a sandbag bunker for stationary protection \n \n | KEPT |
| Jump Jets | GDI | GDIZoneTrooperSquad | free / 10s | Use Jump Jets to rapidly launch to a nearby location \n \n | RETUNED recharge 10 s -> 8 s (Firestorm); providers widened from Zone Trooper to Zone Defender, Raider, Lancer, Enforcer |
| Jump Jets | GDI | GDICommando | free / 0s | Use Jump Jets to rapidly launch to a nearby location \n Can be used to divebomb Structures or Walkers \n \n | KEPT (text reworded only) |
| Lay Minefield | GDI | GDIAPC | $500 / 60s | The APC lays a stealthed minefield at the target location \n \n | RETUNED cost $500 -> $250 (Firestorm); recharge 60s -> 45s (Firestorm) |
| Pulse Scan | GDI | GDIOrca, GDIOrca_Airstrike, GDIOrca_BombingRun | free / 60s | Reveals nearby stealthed units \n \n | RETUNED renamed "Pulse Scan" -> "Activate Pulse Scan" |
| Stratofighter | GDI | GDIFireHawk | free / 20s | Quickly move to any location on the battlefield \n \n | KEPT |
| Recall all Aircraft | GDI/Nod/Scrin | AlienWarpBeacon, GDIAirTower, NODHangar | free / 0s | Order all aircraft associated with this structure to return to base \n \n | KEPT command; ADDED providers GDIAirSupport "Combat Support Airfield" and NODAirSupport "Air Support Tower" (the earlier KW port, 0.1.10; built from the Support Crawler; also repair and rearm on 4 pads) |
| Repair Vehicle | GDI/Nod/Scrin | AlienGateway, GDIBattleBase, GDIWarFactory, NODDropZone | free / 1s | Order drones to repair a specific nearby vehicle \n \n | RETUNED recharge 1s -> 0s (Firestorm); renamed "Repair Vehicle" -> "Targeted Repair" |
| Return to Airfield | GDI/Nod/Scrin | AlienStormrider, GDIFireHawk, GDIOrca, GDIOrca_Airstrike (+2) | free / 0s | Land at the aircraft's associated Airfield \n \n | KEPT |
| Return to Extractor | GDI/Nod/Scrin | AlienHarvester, GDIHarvester, NODHarvester | free / 0s | Return to the Extractor and drop off resources | KEPT (text reworded only) |
| Activate Glider | Nod | NODShadowSquad | free / 0s | Spreads the Glider wings allowing the Shadow to fly \n \n | KEPT (text reworded only) |
| Booby Trap | Nod | NODSaboteur | $200 / 0s | Places an explosive charge on a neutral structure or bridge \n Explodes when an enemy moves into the structure or over the bridge \n \n | RETUNED cost $200 -> $100 (Firestorm); renamed "Booby Trap" -> "Place Booby Trap" |
| Call for Transport | Nod | NODAttackBike, NODBeamCannon, NODBlackHandSquad, NODCommando (+7) | $500 / 120s | Calls a Carryall to immediately pick up the Infantry \n The Infantry can then be transported anywhere on the battlefield \n \n Requires Air Tower \n | RETUNED cost $500 -> $250 (Firestorm); providers widened to the Firestorm/Resonance Nod roster |
| Charge Defenses | Nod | NODBeamCannon | free / 20s | Focuses the beam on an Obelisk of Light \n Increases Obelisk's rate of fire \n Increases Obelisk's range \n \n | KEPT |
| EMP Burst | Nod | NODScorpionBuggy | free / 10s | Causes all nearby mechanical units and structures to become temporarily disabled \n \n | KEPT (text reworded only) |
| Explosive Charge | Nod | NODShadow, NODShadowSquad | free / 30s | The Shadows plant an explosive charge near a structure causing blast damage \n Can only be used when on foot \n \n | KEPT (text reworded only) |
| Land | Nod | NODShadowSquad | free / 0s | Stop flying and land at desired location \n \n | KEPT (text reworded only) |
| Master Computer Countermeasures | Nod | NODTempleOfNOD | free / 30s | The radar and all EMP affected buildings are returned to normal status \n \n | RETUNED recharge 30s -> 150s (Firestorm) |
| Reflector Beam | Nod | NODBeamCannon | free / 0s | Bombards an area by reflecting the beam off a Venom \n \n | KEPT (text reworded only) |
| Blink Packs | Scrin | AlienShockTrooperSquad | free / 30s | Teleport the Shock Troopers to a location on the battlefield \n \n | KEPT (text reworded only) |
| Combine with Vehicle | Scrin | AlienBuzzers | free / 0s | Combine the Buzzers with an allied vehicle \n The Buzzers will automatically attack enemy units within the vehicle's range \n \n | KEPT (text reworded only) |
| Conversion Beam | Scrin | AlienDevourerTank | free / 10s | Absorb Tiberium from the environment or Resource Structures to supercharge the tank's primary laser \n A supercharged laser will deal extra damage \n  | RETUNED recharge 10s -> 5s (Firestorm) |
| Ion Storm | Scrin | AlienPlanetaryAssaultCarrier | free / 60s | Create an Ion Storm at the Warship's current location \n Strong vs. Structures and Vehicles \n \n | KEPT (text reworded only) |
| Manipulator Device | Scrin | AlienMastermind | free / 30s | The Mastermind takes control of an enemy unit or structure \n Can only control one unit or structure at a time \n Excludes certain high tech units or  | KEPT |
| Teleport Units | Scrin | AlienMastermind | free / 10s | Teleport allied units to a nearby location on the battlefield \n | RETUNED recharge 10s -> 20s (Firestorm) |
| Uncombine with Buzzers | Scrin | AlienAnnihilatorTripod, AlienCorrupter, AlienDevourerTank, AlienGunWalker (+1) | free / 0s | Detach the Buzzers from this unit \n \n | KEPT |
| Signature Generator | Nod | NODVenom (research at Tech Assembly Plant) | free / 1 s | Makes the Venom appear as several units on the enemy radar | REMOVED by Firestorm (Venom lost the RadarHack module and command; the tech text remains). RESTORABLE, effort medium / risk medium: Venom object edit (Firestorm lineage), low value RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Commandeer Technology (Avatar) | Nod | NODAvatar | free | Avatar paralyses a Bike, Flame, Stealth or Beam Cannon and absorbs its weapon | REMOVED by Firestorm (Avatar lost the commandeer modules and commands). RESTORABLE, effort high / risk medium: Avatar object edit plus four sub-powers; how the Firestorm Avatar differs UNVERIFIED |

Not listed in A (internal or too small): the capture, dispatch and trigger helper templates (Jump Jet trigger, Dig In order, Glider helpers, Mastermind select, Commandeer sub-powers), neutral map powers (EMP Control Center, campaign Battleship bombard), and objects missing from the 1.9 streams (stock decompile holds 661 GameObjects). Vanilla Hunter-Killer, Firehawk airstrike and `SpecialPowerCallAirstrike` exist only as campaign or unreachable templates.

### Table B. Tiberium Noon TW (repo state, 0.1.10)

"Granted by" lists real structures and units (first four, then a count). Sidebar rows are in the Noon `PlayerSpellBook`. Factions: Forgotten = Mutant roster the Firestorm base brings in.

| Name | Faction | Kind | Granted by | Cost / recharge | Effect | STATUS vs vanilla |
|---|---|---|---|---|---|---|
| Colossus Retribution | GDI | Sidebar | GDIArmory | $6000 / 370s | Deploys three Colossus walkers. | ADDED (Firestorm base) |
| GDI Airborne | GDI | Sidebar | GDIAirTower | $2600 / 120s | Deploys 2 Veteran Grenadier and 2 Veteran Missile Squads to the battlefield\n\n | MOVED Medical Bay -> Air Tower (Firestorm); REVAMPED payload 2 Grenadier + 2 Missile squads (was Rifle + Missile); cost $1500 -> $2600 (Firestorm) |
| GDI Defensive Crawler | GDI | Sidebar | GDISpaceCommandUplink | $4500 / 240s | Deploys a defensive crawler at the selected location. | ADDED (Resonance/Noon) |
| GDI Offensive Crawler | GDI | Sidebar | GDISpaceCommandUplink | $4500 / 240s | Deploys an offensive crawler at the selected location. | ADDED (Resonance/Noon) |
| GDI Support Crawler | GDI | Sidebar | GDISpaceCommandUplink | $4500 / 240s | Deploys a support crawler at the selected location. | ADDED (Resonance/Noon) |
| InOps OpStart | GDI | Sidebar | FSC_EmergencyRequisitionsProviderGDI | free / 300s | Provides $5,000 in starting funds. | ADDED (Resonance/Noon) |
| Ion Cannon | GDI | Sidebar | GDIIonCannonControl | free / 480s | Fire the devastating Ion Cannon at any location on the battlefield \n \n | RETUNED recharge 420 s -> 480 s (Firestorm); target now spawns a shroud revealer instead of the civilian-destroy object |
| Juggernaut Delivery | GDI | Sidebar | GDIAdvancedLab | $6000 / 380s | Deploys two Juggernaut Mk.IVs. | ADDED (Resonance/Noon) |
| Kodiak Battlecruiser | GDI | Sidebar | GDISpaceCommandUplink | $4000 / 150s | Calls in a Kodiak Battlecruiser. Only one may be deployed at a time. | ADDED (Firestorm base) |
| Medic Support Team | GDI | Sidebar | GDIMedicalBay | $2400 / 240s | Deploys 3 squads of Heroic Combat Medics to the battlefield\n\n | ADDED (Firestorm base) |
| Orbital Bombardment | GDI | Sidebar | GDIAdvancedLab | $3000 / 420s | Launches a series of highly destructive slugs from an orbital platform\n\n | ADDED (Firestorm base) |
| Orbital Defensive Crawler Deployment | GDI | Sidebar | FSC_FreeCrawlerProviderGDI, GDIMCV | free / 120s | Deploys a defensive crawler. | ADDED (Resonance/Noon) |
| Orbital Offensive Crawler Deployment | GDI | Sidebar | FSC_FreeCrawlerProviderGDI, GDIMCV | free / 120s | Deploys a offensive crawler. | ADDED (Resonance/Noon) |
| Orbital Support Crawler Deployment | GDI | Sidebar | FSC_FreeCrawlerProviderGDI, GDIMCV | free / 120s | Deploys a support crawler. | ADDED (Resonance/Noon) |
| Orca Strike | GDI | Sidebar | GDICommandPost | $500 / 90s | Orders several Orca Attack Aircraft to bombard a location on the battlefield \n \n | MOVED Air Tower -> Command Post (Firestorm); RETUNED recharge 300 s -> 90 s; Orca strike OCL changed (exact change UNVERIFIED), cost unchanged $500 |
| Paladin Onslaught | GDI | Sidebar | GDIArmory | $5500 / 480s | Deploys three Laser Paladin tanks. | REVAMPED + MOVED + RETUNED: now "Paladin Onslaught", three Laser Paladin tanks (was Veteran Pitbulls + APCs); Air Tower -> Armory; $3000/180s -> $5500/480s (Firestorm first moved cost to $3600, Noon made the rest) |
| Raining Mammoths | GDI | Sidebar | GDIAdvancedLab | $6500 / 380s | Deploys two Mammoth Tank Mk.IIs. | ADDED (Resonance). Owner 2026-11-21: the ONLY source of the Mammoth Tank Mk.II (FSC_GDIMammothTank_EP1, the owner's Mammoth Mk IV): removed from War Factory, Reclamator Hub and crawler queues, Uplink prerequisite deleted |
| Satellite Recon | GDI | Sidebar | GDICommandPost | $500 / 120s | Removes the shroud and reveals stealthed units and Structures for a short period of time in the target area\n\n | RETUNED cost $300 -> $500 (Firestorm); renamed "Radar Scan" -> "Satellite Recon" |
| Sharpshooter Team | GDI | Sidebar | GDIMedicalBay | $3600 / 240s | Deploys 3 squads of Veteran Sniper Teams to the battlefield\n\n | MOVED Armory -> Medical Bay (Firestorm); RETUNED $3500 -> $3600, now 3 Sniper squads |
| Shockwave Artillery | GDI | Sidebar | GDISpaceCommandUplink | $2000 / 180s | Sonic Artillery shells bombard an area for Blast and EMP damage \n \n | KEPT |
| Supersonic Air Attack | GDI | Sidebar | GDIAdvancedLab | $2000 / 300s | Orders Supersonic fighters to damage all Aircraft in the target area\n\n | ADDED (Firestorm base) |
| Wave Force | GDI | Sidebar | GDIArmory | $4500 / 350s | Deploys two veteran Zone Shatterers. | ADDED (Resonance/Noon) |
| Zone Army Drop Pod | GDI | Sidebar | GDISpaceCommandUplink | $4100 / 120s | Launches Zone Troopers into orbit, allowing them to be deployed anywhere on the battlefield | RETUNED cost $4500 -> $4100 (Firestorm); renamed "Zone Trooper Drop Pods" -> "Zone Army Drop Pod" |
| Zone Raider Drop Pod | GDI | Sidebar | GDISpaceCommandUplink | $4500 / 120s | Deploys Zone Raider squads by drop pod. | ADDED (Resonance/Noon) |
| Air Dispersion Bomb | Nod | Sidebar | NODTemple | $3500 / 300s | Calls in an Aircraft that drops a devastating vapor bomb in the target area\n\n | MOVED NODTiberiumLiquidationFacility -> NODTemple (Firestorm) |
| Black Disciple Support | Nod | Sidebar | NODHangar | $2400 / 180s | Deploys 3 squads of Veteran Black Hand Squads to the battlefield\n\n | ADDED (Firestorm base) |
| Catalyst Missile | Nod | Sidebar | NODTiberiumLiquidationFacility | $2000 / 300s | Launches a Catalyst Missile that causes a destructive chain reaction when contacting Tiberium \n \n | KEPT |
| Cloaking Field | Nod | Sidebar | (campaign spellbook only) | $3000 / 120s | Stealths allied Vehicles and Cyborgs in the target area\nDeals devastating damage to allied and enemy Infantry\n\n | MOVED Operations Center -> Tech Assembly Plant (Firestorm), then REMOVED by Noon (Tech Assembly Plant command set has no button; module kept). RESTORABLE, effort low / risk low: the structure still carries the module and the command exists; re-add the Command_* to the structure command set (one LogicCommandSet recompile, build_b12 pattern); check free button slots. Reason UNVERIFIED RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Eiffel Tower | Nod | Sidebar | NODTemple | $6500 / 380s | Deploys two Eiffels by subterranean drill. | ADDED (Resonance). Owner 2026-11-21: the ONLY source of the Eiffel (FSC_NODEiffel): removed from Drop Zone, Warmech Facility and crawler queues, Uplink prerequisite deleted |
| Faithful Liberators | Nod | Sidebar | NODTechAssemblyPlant | $2500 / 260s | Deploys two Black Hand squads and two Tiberium Trooper squads. | ADDED (Resonance/Noon) |
| Frontline Furnace | Nod | Sidebar | NODTemple | $6000 / 320s | Deploys three Flame Tank Mk.IIs. | ADDED (Resonance/Noon) |
| Holographic Decoy | Nod | Sidebar | NODOperationsCenter | $500 / 60s | Creates a purely visual cloned army of units \n Can only be used on ground units \n \n | RETUNED renamed "Decoy Army" -> "Holographic Decoy" |
| Kane's Blessing | Nod | Sidebar | FSC_EmergencyRequisitionsProviderNOD | free / 300s | Provides $5,000 in starting funds. | ADDED (Resonance/Noon) |
| Leviathan Airship | Nod | Sidebar | NODTemple | $4000 / 150s | Calls in a Leviathan Airship. Only one may be deployed at a time. | ADDED (Firestorm base) |
| Master Computer Countermeasures | Nod | Sidebar | NODTemple | free / 150s | The Radar and all EMP affected units and Structures for all allies are returned to normal status\n\n | RETUNED recharge 30s -> 150s (Firestorm) |
| Mine Drop | Nod | Sidebar | NODHangar | $1500 / 180s | Calls in an Aircraft that places a stealthed minefield in the target area\n\n | KEPT (text reworded only) |
| Nod Defensive Crawler | Nod | Sidebar | NODTiberiumLiquidationFacility | $4500 / 240s | Deploys a defensive crawler at the selected location. | ADDED (Resonance/Noon) |
| Nod Offensive Crawler | Nod | Sidebar | NODTiberiumLiquidationFacility | $4500 / 240s | Deploys an offensive crawler at the selected location. | ADDED (Resonance/Noon) |
| Nod Support Crawler | Nod | Sidebar | NODTiberiumLiquidationFacility | $4500 / 240s | Deploys a support crawler at the selected location. | ADDED (Resonance/Noon) |
| Nuclear Missile | Nod | Sidebar | NODTempleOfNOD | free / 480s | Launches the Nuclear Missile from the Temple of Nod\n\n | RETUNED recharge 420 s -> 480 s (Firestorm); same shroud-revealer swap as the Ion Cannon |
| Phantom Army | Nod | Sidebar | NODTechAssemblyPlant | $4800 / 180s | Deploys 3 Veteran Stealth Tanks to the battlefield\n\n | ADDED (Firestorm base) |
| Praying Mantis | Nod | Sidebar | NODTiberiumLiquidationFacility | $5000 / 300s | Deploys four Mantis anti-air vehicles. | ADDED (Resonance); delivers four ground Mantis (FSC_NODMantis, now needs the Defensive Uplink to build); the aerial NODMantis unit was deleted in 0.1.10 |
| Prowling Artists | Nod | Sidebar | NODTemple | $6000 / 300s | Deploys three Stealth Tank Mk.IIs. | ADDED (Resonance/Noon) |
| Purifier Surprise | Nod | Sidebar | NODTechAssemblyPlant | $6000 / 320s | Deploys three Purifiers. | ADDED (Resonance/Noon) |
| Radar Jamming Missile | Nod | Sidebar | NODOperationsCenter | $500 / 60s |  | RETUNED cost $750 -> $500 (Firestorm) |
| Redemption Burrow Pod | Nod | Sidebar | NODTemple | $3600 / 150s | Deploys 3 squads of Cyborg Pummelers to the battlefield\nDamages all enemy units in the dropzone area\n\n | ADDED (Firestorm base) |
| Seed Tiberium | Nod | Sidebar | (campaign spellbook only) | $1000 / 240s | Calls in an Aircraft that sprays Liquid Tiberium in the target area, accelerating the rate of Tiberium growth\n\n | REMOVED from the player (Noon): the Liquidation Facility keeps the dispatch module but its command set no longer has the button; had been $500 -> $1000 (Firestorm). RESTORABLE, effort low / risk low: the structure still carries the module and the command exists; re-add the Command_* to the structure command set (one LogicCommandSet recompile, build_b12 pattern); check free button slots. Reason UNVERIFIED (no doc; likely button slots taken by the crawler call-ins and Mantis) RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Shadow Strike Team | Nod | Sidebar | NODSecretShrine | $2000 / 180s | Deploys 2 squads of Veteran Shadow Teams to the battlefield\n\n | RETUNED $1600 -> $2000 (Firestorm); now 2 squads of Veteran Shadows |
| Spy Plane | Nod | Sidebar | NODHangar | $500 / 120s | Calls in a Spy Plane that removes the shroud and reveals stealthed units and Structures for a short period of time in the target area\n\n | ADDED (Firestorm base) |
| Subterranean Defensive Crawler Deployment | Nod | Sidebar | FSC_FreeCrawlerProviderNOD, NODMCV, NULTTransport | free / 120s | Deploys a defensive crawler. | ADDED (Resonance/Noon) |
| Subterranean Offensive Crawler Deployment | Nod | Sidebar | FSC_FreeCrawlerProviderNOD, NODMCV, NULTTransport | free / 120s | Deploys a offensive crawler. | ADDED (Resonance/Noon) |
| Subterranean Support Crawler Deployment | Nod | Sidebar | FSC_FreeCrawlerProviderNOD, NODMCV, NULTTransport | free / 120s | Deploys a support crawler. | ADDED (Resonance/Noon) |
| Tiberium Vein Detonation | Nod | Sidebar | (campaign spellbook only) | $3000 / 240s | Blows up a subterranean Tiberium deposit at a Tiberium Field\n\n | ADDED by Firestorm ($3000/240 s), then REMOVED from the player by Noon (command dropped from the Liquidation Facility). RESTORABLE, effort low / risk low: the structure still carries the module and the command exists; re-add the Command_* to the structure command set (one LogicCommandSet recompile, build_b12 pattern); check free button slots. Reason UNVERIFIED RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Blink Trooper Pods | Scrin | Sidebar | AlienSignalTransmitter | $2600 / 90s | Spawns 3 squads of veteran Shock Troopers onto the battlefield\n\n | ADDED (Firestorm base) |
| Ichor Allocation | Scrin | Sidebar | FSC_EmergencyRequisitionsProviderAlien | free / 300s | Provides $10,000 in starting funds. | ADDED (Noon). Owner 2026-11-21: Scrin starting-money power now +$10,000 (GDI and Nod stay $5,000), new object FSC_SupplyClickMoneyAlien. Provider is created by MCV / Construction Yard; one use per game; docs call it campaign-oriented, skirmish availability UNVERIFIED |
| Ichor Seed | Scrin | Sidebar | (campaign spellbook only) | $1000 / 240s | Creates a miniature Ichor field in the targeted area\n\n | ADDED by Firestorm (Reactor, Ichor Seed $1000/240 s), then REMOVED by Noon (command dropped, module kept). RESTORABLE, effort low / risk low: the structure still carries the module and the command exists; re-add the Command_* to the structure command set (one LogicCommandSet recompile, build_b12 pattern); check free button slots. Reason UNVERIFIED RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Infestation Spore Pod | Scrin | Sidebar | AlienGateway | $1500 / 90s | Summons an Infestation Pod on the targeted area\nAttacks nearby enemy units and Structures\nProvides Ichor Radiation which damages nearby enemy human  | ADDED (Firestorm base) |
| Lightning Spike | Scrin | Sidebar | AlienControlCenter | $1500 / 120s | Creates a Lightning Spike defense tower at the desired location \n \n | RETUNED cost $1000 -> $1500 (Firestorm) |
| Orbital Ion storm | Scrin | Sidebar | AlienStormObelisk | $2000 / 240s | Summons several Ion Storms above the target location\n\n | ADDED (Firestorm base) |
| Overlord's Wrath | Scrin | Sidebar | AlienRiftGenerator | free / 480s | Opens up a Rift in Orbit, Hurling devastating Ichor-saturated asteroids into the target area\n\n | ADDED (Firestorm base) |
| Phase Field | Scrin | Sidebar | AlienReactor | $1500 / 180s | Phases Vehicles so they are partially in another dimension\nPhased units are invulnerable and cannot attack. However, their Movement Speed is reduced  | KEPT (text reworded only) |
| Reconstruction Drones | Scrin | Sidebar | (campaign spellbook only) | $1500 / 90s | Repairs allied units around the target location\n\n | REMOVED by Firestorm (Gateway and Signal Transmitter carry neither module nor command). RESTORABLE, effort medium / risk medium: edits to two Firestorm structure objects, some of which SageRecover cannot decompile (DECISIONS earlier work); template, command and OCL still exist RESTORED in earlier work (KW 0.1.11 and TW 0.1.11): the stock structure button or module is back in both games, docs/SPELL_PARITY.md. |
| Rift | Scrin | Sidebar | (campaign spellbook only) | free / 420s | Opens a Rift that damages everything over time in a large radius \n \n | REMOVED by Firestorm (the Rift Generator now fires Overlord's Wrath; module and command gone). RESTORABLE, effort medium / risk medium (object edit); two superweapons on one structure, UI fit UNVERIFIED |
| Spectral Scan | Scrin | Sidebar | AlienControlCenter | $250 / 60s | Reveals enemy tech structures for 15 seconds. | ADDED (Firestorm base) |
| Stasis Shield | Scrin | Sidebar | AlienStatisChamber | $2000 / 360s | Creates a shield over an area that disables and protects any units inside \n \n | REVAMPED (Firestorm): effect object swapped from AlienCrystalShield to AlienCrystalShieldDummyObject (new behaviour UNVERIFIED) |
| Subterranean Ichor Pods | Scrin | Sidebar | AlienSignalTransmitter | $2700 / 120s | Spawns 3 squads of veteran Ravagers at an Ichor Field\n\n | ADDED (Firestorm base) |
| Summon Mothership | Scrin | Sidebar | AlienSignalTransmitter | $5000 / 150s |  | RETUNED: OCL data changed (Firestorm; what changed UNVERIFIED) |
| Teleport Mobile Warp Beacon Armada | Scrin | Sidebar | FSC_FreeCrawlerProviderAlien | free / 99999s | Teleports in three Mobile Warp Beacons. | ADDED (Resonance/Noon) |
| Temporal Wormhole | Scrin | Sidebar | AlienSignalTransmitter | $2500 / 360s | Significantly reduces the Rate-of-Fire and Movement Speed of all units, and reduces the production rate of all Production Centers within the targeted  | ADDED (Firestorm base) |
| The Swarm | Scrin | Sidebar | AlienControlCenter | $1200 / 150s | Spawns a swarm of Buzzers that engulf the targeted area\n\n | RETUNED cost $1500 -> $1200 (Firestorm) |
| Tiberium Vibration Scan | Scrin | Sidebar | AlienControlCenter | $250 / 60s |  | RETUNED cost $500 -> $250 (Firestorm) |
| Wormhole | Scrin | Sidebar | AlienSignalTransmitter | $3500 / 240s | Creates two portals on the battlefield \n Both allied and enemy units can travel instantly between the two portals \n \n | RETUNED cost $2000 -> $3500 (Firestorm); wormhole OCL data changed (UNVERIFIED what) |
| Drop off | All | Unit/structure | AlienScourgeGunship, FSC_GDIHunterTank, FSC_NODWidow, GDIArmadillo (+23) | free / 0s | Drop off all garrisoned units at a selected location\n | KEPT (text reworded only) |
| Unpack Drone Ship | All | Unit/structure | AlienExplorer, AlienMCV, FSC_GDIDefensiveCrawler, FSC_GDIDefensiveCrawler_TransformingToVehicle (+19) | free / 0s | Unpack the Drone Ship into a Drone Platform \n \n | KEPT |
| Call for Transport | Forgotten | Unit/structure | MutantFiendSquad, MutantGhostStalker, MutantHumvee, MutantMarauderSquad (+4) | $250 / 120s | Calls in a Harrier Transport to immediately pick up the Vehicle\nThe Vehicle can then be transported anywhere on the battlefield\n\n | ADDED (Firestorm base) |
| Fire EMP Mortar | Forgotten | Unit/structure | MutantPitbull | free / 30s | Fires an EMP Mortar shell at a specified target\nCauses all mechanical units and Structures in the target area to become temporarily disabled\n\n | ADDED (Firestorm base) |
| Activate Pulse Scan | GDI | Unit/structure | GDIOrca, GDIOrca_Airstrike | free / 60s | Reveals the shroud and nearby enemy stealthed units and Structures\n\n | RETUNED renamed "Pulse Scan" -> "Activate Pulse Scan" |
| Bombard Spotted Target | GDI | Unit/structure | GDIJuggernaught | free / 20s | Launches an artillery shell near a Cobra Commando or a Shadow Team's deployed Beacon, or near a Sniper Team's / Zone Trooper's / Zone Raider's / Zone  | RETUNED (Firestorm): vanilla Juggernaut ability, split into Dispatch + Dummy templates; min range 300 -> 150, max range 50000 -> 999999, radius 50 -> 100 |
| Call for Transport | GDI | Unit/structure | FSC_GDIAAScout, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDISheppardTank (+28) | $250 / 120s | Calls in a Condor Carryall to immediately pick up the Infantry unit\nThe Infantry unit can then be transported anywhere on the battlefield\n\n | RETUNED cost $500 -> $250 (Firestorm); providers widened to the Firestorm/Resonance GDI roster |
| Deploy Combat Medic Team | GDI | Unit/structure | GDIMedicSquad | free / 8s | Deploy the Combat Medic Team into a Combat Support Hospital\n Combat Support Hospital Heals nearby allied Infantry\n Combat Support Hospital replenish | ADDED (Firestorm base) |
| Deploy Sensor Pod | GDI | Unit/structure | GDIOrca, GDIOrca_Airstrike | $500 / 60s | Launch a sensor pod that reveals the nearby shroud and stealth\nCan also be attached to Vehicles or Structures\nPod remains for a limited time\n\n | RETUNED cost $200 -> $500 (Firestorm) |
| Dig In | GDI | Unit/structure | GDIMissileSoldierSquad, GDIRifleSoldierSquad | free / 60s | The Riflemen create a sandbag bunker for stationary protection \n \n | KEPT |
| EMP Resonator | GDI | Unit/structure | FSC_GDIArbiter | free / 180s | Fires an EMP Blast from its current position that shutsdown enemy vehicles or structures caught in the ring\n\n | ADDED (Resonance/Noon) |
| Fire EMP Grenades | GDI | Unit/structure | GDIGrenadeSoldierSquad | free / 30s | Fires a volley of EMP grenades at a specified target\nCauses all mechanical units and Structures in the target area to become temporarily disabled\n\n | ADDED (Firestorm base) |
| Full Sender | GDI | Unit/structure | FSC_GDIHammerhead_EP1 | free / 60s | Activate Full-Sender\n Increases rate of fire\n Decreases reload time\n\n | ADDED (Resonance/Noon) |
| Jump Jets | GDI | Unit/structure | FSC_GDIZoneEnforcerSquad, FSC_GDIZoneLancerSquad, GDIZoneDefenderSquad, GDIZoneRaiderSquad (+1) | free / 8s | Use Jump Jets to rapidly launch to a nearby location \n \n | RETUNED recharge 10 s -> 8 s (Firestorm); providers widened from Zone Trooper to Zone Defender, Raider, Lancer, Enforcer |
| Jump Jets | GDI | Unit/structure | GDICommando_EA | free / 0s | Use Jump Jets to rapidly launch to a nearby location\nCan be used to divebomb Structures or Vehicles\n\n | KEPT (text reworded only) |
| Lay Minefield | GDI | Unit/structure | GDIAPC, GDIMRT | $250 / 45s | The APC lays a stealthed minefield at the target location\n\n | RETUNED cost $500 -> $250 (Firestorm); recharge 60s -> 45s (Firestorm) |
| Lay Mines | GDI | Unit/structure | GDIEngineer | free / 20s | The Combat Engineer lays a few stealthed mines at the target location\n\n | ADDED (Firestorm base) |
| Lone Harbinger | GDI | Unit/structure | FSC_GDIArcus | free / 240s | Fires two Lithium-6 Tipped nuclear warheads at the targeted location.\n \n | ADDED (Resonance/Noon) |
| Overload Beam | GDI | Unit/structure | FSC_GDIZoneShatterer | free / 0s | Fires an overloaded sonic beam. Temporarily disables this vehicle. | ADDED (Noon port/mod) |
| Sticky Bombs | GDI | Unit/structure | FSC_GDIJuggernaught_EP1 | free / 150s | Launches cluster mines at the selected location. | ADDED (Resonance/Noon) |
| Stratofighter | GDI | Unit/structure | GDIFireHawk | free / 20s | Quickly move to any location on the battlefield \n \n | KEPT |
| Targeted Repair | GDI/Nod | Unit/structure | GDIAirTower, GDIOrcaBattleFortress, NODHangar | free / 0s | Order drones to repair a specific nearby Aircraft unit\n\n | ADDED (Firestorm base) |
| Targeted Repair | GDI/Nod | Unit/structure | GDIMedicalBay, GDIMiniMCVOutpost, GDIOrcaBattleFortressDeployed, GDIReclamatorHub (+3) | free / 0s | Order drones to repair a specific nearby Vehicle or Cyborg unit\n\n | RETUNED recharge 1s -> 0s (Firestorm); renamed "Repair Vehicle" -> "Targeted Repair" |
| Targeted Repair | GDI/Nod/Forgotten | Unit/structure | GDIEngineer, GDIMRT, MutantHumvee, NODSaboteur | free / 0s | Order drones to repair a specific nearby Vehicle or Cyborg unit, or Structure\n\n | ADDED (Firestorm base) |
| Global Stealth Scan | GDI/Nod/Scrin | Unit/structure | Alien_ControlNode, GDI_ASATDefense, NODSpySatellite | $2000 / 120s | Reveals all stealthed units and Structures for a short period of time across the entire map\n\n | ADDED (Firestorm base) |
| Recall all Aircraft | GDI/Nod/Scrin | Unit/structure | AlienWarpBeacon, GDIAirSupport, GDIAirTower, NODAirSupport (+1) | free / 0s | Order all aircraft associated with this structure to return to base \n \n | KEPT command; ADDED providers GDIAirSupport "Combat Support Airfield" and NODAirSupport "Air Support Tower" (the earlier KW port, 0.1.10; built from the Support Crawler; also repair and rearm on 4 pads) |
| Return to Airfield | GDI/Nod/Scrin | Unit/structure | AlienStormrider, GDIFireHawk, GDIOrca, GDIOrca_Airstrike (+2) | free / 0s | Land at the aircraft's associated Airfield \n \n | KEPT |
| Return to Extractor | GDI/Nod/Scrin | Unit/structure | AlienHarvester, GDIHarvester, NODHarvester | free / 0s | Return to the Ichor Extractor to drop off resources\n | KEPT (text reworded only) |
| Pack Up Drone Platform | GDI/Nod/Scrin/Forgotten | Unit/structure | AlienCrystalShieldDummyVehicleBlocker, AlienDronePlatform, AlienMiniMCVOutpost, FR_AI_FSC_GDIDefensiveCrawler_Deployed (+20) | free / 0s | Pack up the Drone Platform into a Drone Ship \n \n | KEPT |
| Activate Glider | Nod | Unit/structure | NODShadowSquad | free / 0s | Spreads the Glider wings allowing the Shadow Team to fly\n\n | KEPT (text reworded only) |
| Bombard Spotted Target | Nod | Unit/structure | NODSpecterArtillery | free / 20s | Launches an artillery shell near a Cobra Commando or a Shadow Team's deployed Beacon, or near a Sniper Team's / Zone Trooper's / Zone Raider's / Zone  | ADDED (Firestorm base) |
| Call for Transport | Nod | Unit/structure | FSC_NODCyborgCommando_EP1, FSC_NODEnlightened, FSC_NODEnlightenedSquad, FSC_NODHighConfessor (+31) | $250 / 120s | Calls in a Nightwind Transport to immediately pick up the Infantry unit\nThe Infantry unit can then be transported anywhere on the battlefield\n\n | RETUNED cost $500 -> $250 (Firestorm); providers widened to the Firestorm/Resonance Nod roster |
| Charge Defenses | Nod | Unit/structure | NODBeamCannon, NODSpiderDrone | free / 20s | Focuses the beam on an Obelisk of Light \n Increases Obelisk's rate of fire \n Increases Obelisk's range \n \n | KEPT |
| Deploy Artillery Beacon | Nod | Unit/structure | NODShadowSquad | free / 30s | The Cobra Commando deploys a beacon, allowing Specter Artilleries or GDI Behemoth Walkers to Bombard the nearby area\n\n | ADDED (Firestorm base) |
| Deploy Artillery Beacon | Nod | Unit/structure | NODCommando, NODShadow, NODShadowSquad | free / 30s | The Cobra Commando deploys a beacon, allowing Specter Artilleries or GDI Behemoth Walkers to Bombard the nearby area\n\n | ADDED (Firestorm base) |
| Deploy Disruption Pod | Nod | Unit/structure | NODVertigo | $250 / 60s | Launch a Disruption Pod that provides Stealth to allied units and Structures within its radius\nCan also be attached to Vehicles or Structures\nPod re | ADDED (Firestorm base) |
| Devils Greeting | Nod | Unit/structure | FSC_NODMontauk | free / 240s | Summons three Devils Tongue at the designated location\n\n | ADDED (Resonance/Noon) |
| Dig In | Nod | Unit/structure | NODAvengerTank, NODBeamCannon | free / 0s | Orders the Avenger Tank to dig into the ground, making it immobile and temporarily turning it into a stationary turret\nGrants an armor bonus and impr | ADDED (Firestorm base) |
| Dig Out | Nod | Unit/structure | NODAvengerTank, NODBeamCannon | free / 0s | Orders the Avenger Tank to dig out of the ground, making it mobile again\nRemoves the armor bonus and the improved crush resistance\n\n | ADDED (Firestorm base) |
| EMP Blast | Nod | Unit/structure | NODPummelerSquad | free / 30s | Causes all mechanical units and Structures in the target area to become temporarily disabled\n\n | ADDED (Firestorm base) |
| EMP Blast | Nod | Unit/structure | FSC_NODEnlightened, FSC_NODEnlightenedSquad | free / 30s | Causes all mechanical units and Structures in the target area to become temporarily disabled\n\n | ADDED (Noon port/mod) |
| EMP Blast | Nod | Unit/structure | NODCyborgCommando | free / 60s | Causes all mechanical units and Structures in the target area to become temporarily disabled\n\n | ADDED (Firestorm base) |
| EMP Burst | Nod | Unit/structure | NODScorpionBuggy | free / 10s | Causes all mechanical units and Structures in the target area to become temporarily disabled\n\n | KEPT (text reworded only) |
| Explosive Charge | Nod | Unit/structure | NODShadow, NODShadowSquad | free / 30s | The Shadow Team plants an explosive charge near a structure or on a vehicle causing blast damage\nCan only be used when on foot\n\n | KEPT (text reworded only) |
| Helldive | Nod | Unit/structure | FSC_NODEiffel | free / 100s | Activates Helldive\n Increases speed\n Increases armor\n\n | ADDED (Resonance/Noon) |
| Land | Nod | Unit/structure | NODShadowSquad | free / 0s | Stop flying and land at the desired location\n\n | KEPT (text reworded only) |
| Link Up | Nod | Unit/structure | FSC_NODObeliskOfRevelation | free / 30s | Links the Obelisk Of Revelation\n Increases Obelisk's damage\n Increases Obelisk's range \nStacks up to 2 times\n \n | ADDED (Resonance/Noon) |
| Rage Generator | Nod | Unit/structure | NODRedeemer | free / 75s | Causes nearby enemies in the Area-of-Effect to attack their own allies\nAffected enemies Rate-Of-Fire also gets reduced by 25%\n\n | ADDED (Firestorm base) |
| Reflector Beam | Nod | Unit/structure | NODBeamCannon, NODSpiderDrone | free / 0s | Bombards a target by reflecting the laser beam off a Venom\n\n | KEPT (text reworded only) |
| Stinging Scorpions | Nod | Unit/structure | FSC_NODMontauk | free / 240s | Summons three Scorpion Tank MK.IV at the designated location\n\n | ADDED (Resonance/Noon) |
| Subterranean Move | Nod | Unit/structure | NODToxinTank | free / 30s | The Liquefier Tank executes a subterranean movement and emerges at the desired location\n\n | ADDED (Firestorm base) |
| Ultimate Defence | Nod | Unit/structure | FSC_NODMontauk | free / 80s | Activates Ultimate Defence\n Increases armor and resilience\n Immune to EMP during this state\n Cannont move during this state\n\n | ADDED (Resonance/Noon) |
| Place Booby Trap | Nod/Forgotten | Unit/structure | MutantSalvager, NODSaboteur | $100 / 0s | Places an explosive charge on a neutral structure or bridge \n Explodes when an enemy moves into the structure or over the bridge \n \n | RETUNED cost $200 -> $100 (Firestorm); renamed "Booby Trap" -> "Place Booby Trap" |
| Activate Flight Mode | Scrin | Unit/structure | AlienRazorback, AlienRazorback_Flying | free / 10s | Transforms the Razorback into an air unit\n\n | ADDED (Firestorm base) |
| Activate Phase Shield | Scrin | Unit/structure | AlienPhaseGenerator | free / 240s | A Powerful Shield that provides damage invulnerability to all allied units and Structures inside of it\nAll units and Structures in the shield receive | ADDED (Firestorm base) |
| Blink Packs | Scrin | Unit/structure | AlienExplorer, AlienReaver, AlienShockTrooperSquad | free / 30s | Teleport the Shock Troopers to a location on the battlefield\n\n | KEPT (text reworded only) |
| Blink Packs | Scrin | Unit/structure | AlienConquerorBattleship, AlienEradicatorHexapod | free / 60s | Teleport the Eradicator Hexapod to a location on the battlefield\n\n | ADDED (Firestorm base) |
| Blink Packs | Scrin | Unit/structure | AlienMastermind | free / 45s | Teleport the Mastermind to a location on the battlefield\n\n | ADDED (Firestorm base) |
| Bombard Spotted Target | Scrin | Unit/structure | AlienDevastatorWarship | free / 20s | Launches a plasma bolt near a Cobra Commando or a Shadow Team's deployed Beacon, or near a Sniper Team's / Zone Trooper's / Zone Raider's / Zone Comma | ADDED (Firestorm base) |
| Charge Defenses | Scrin | Unit/structure | AlienShockTrooperSquad | free / 0s | Focuses the Ion Weapon on a Storm Column\n Increases Storm Column's damage\n\n | ADDED (Firestorm base) |
| Charge Defenses | Scrin | Unit/structure | AlienStingray | free / 0s | Focuses the Ion Weapon on a Storm Column\n Increases Storm Column's damage\n\n | ADDED (Firestorm base) |
| Combine with Vehicle | Scrin | Unit/structure | AlienBuzzers | free / 0s | Combine the Buzzers with an allied Scrin Vehicle\nThe Buzzers will automatically attack enemy units within the vehicle's range\n\n | KEPT (text reworded only) |
| Conversion Beam | Scrin | Unit/structure | AlienAnnihilatorTripod, AlienDevourerTank, AlienGuardianTank, AlienPhotonCannon | free / 5s | Absorbs Ichor from the environment or Resource Structures to supercharge the Devourer Tank's primary laser\nA supercharged laser deals extra damage an | RETUNED recharge 10s -> 5s (Firestorm) |
| Deploy Corrosive Ichor Field | Scrin | Unit/structure | AlienIrradiator | free / 0s | The Ichor Irradiator deploys a Corrosive Ichor Field\nDamages enemy units and turns enemy human Infantry into Visceroids\nHeals allied Tiberium-Based  | ADDED (Firestorm base) |
| Deploy Corrosive Ichor Field | Scrin | Unit/structure | AlienIrradiator | free / 0s | The Ichor Irradiator deploys a Corrosive Ichor Field\nDamages enemy units and turns enemy human Infantry into Visceroids\nHeals allied Tiberium-Based  | ADDED (Firestorm base) |
| Disable Flight Mode | Scrin | Unit/structure | AlienRazorback, AlienRazorback_Flying | free / 10s | Transforms the Razorback back into a ground unit\n\n | ADDED (Firestorm base) |
| Ichor Agitation | Scrin | Unit/structure | AlienContaminator, AlienRavagerSquad | free / 45s | Order the Ichor Contaminator to detonate Ichor contained within any unit or structure\n\nLeft-Click icon then left-click on target unit or structure | ADDED (Firestorm base) |
| Ion Storm | Scrin | Unit/structure | AlienConquerorBattleship, AlienPlanetaryAssaultCarrier | free / 60s | Create an Ion Storm at the Aircraft's current location\nIon Storm destroys incoming missile and plasma disc projectiles, attacks nearby enemies, and h | KEPT (text reworded only) |
| Leech Beam | Scrin | Unit/structure | AlienPlanetaryAnnihilator | free / 45s | Orders the Planetary Annihilator to detonate any Ichor-based structure with an enhanced Ichor infused laser, draining a portion of the structure's hea | ADDED (Firestorm base) |
| Manipulator Device | Scrin | Unit/structure | AlienEradicatorHexapod | free / 60s | The Eradicator Hexapod takes control of an enemy unit\nCan only control one unit at a time\nExcludes certain high tech units\n\n | ADDED (Firestorm base) |
| Manipulator Device | Scrin | Unit/structure | AlienCultistSquad | free / 30s | The Cultist Horde takes control of an enemy unit\nCan only control one unit at a time\nExcludes certain high tech units\n\n | ADDED (Firestorm base) |
| Manipulator Device | Scrin | Unit/structure | AlienMastermind | free / 30s | The Mastermind takes control of an enemy unit or structure \n Can only control one unit or structure at a time \n Excludes certain high tech units or  | KEPT |
| Manipulator Device | Scrin | Unit/structure | AlienMechapede | free / 30s | The Mechapede takes control of an enemy unit\nCan only control one unit at a time\nExcludes certain high tech units\n\n | ADDED (Firestorm base) |
| Start Tunneling | Scrin | Unit/structure | AlienCorrupter, AlienIrradiator, AlienRavagerSquad | free / 10s | The Ichor Irradiator executes a subterranean movement at an Ichor Field and emerges at another Ichor Field, creating a Tunnel Network between the 2\n\ | ADDED (Firestorm base) |
| Teleport Units | Scrin | Unit/structure | AlienMastermind | free / 20s | Teleport allied units to a nearby location on the battlefield\nExcludes certain high tech units\n\n | RETUNED recharge 10s -> 20s (Firestorm) |
| Toggle Phase Barrier | Scrin | Unit/structure | AlienAssimilator | free / 60s | Phases the Assimilator so it is partially in another dimension\nThe Assimilator becomes invulnerable for a short while but cannot capture or repair bu | ADDED (Firestorm base) |
| Uncombine with Buzzers | Scrin | Unit/structure | AlienAnnihilatorTripod, AlienContaminator, AlienDevourerTank, AlienEradicatorHexapod (+11) | free / 0s | Detach the Buzzers from this unit \n \n | KEPT |
| Toggle Amphibious Mode | Scrin (+GDI hover) | Unit/structure | AlienDevourerTank, AlienExplorer, AlienGuardianTank, AlienHarvester (+6) | free / 0s | Allows the unit to traverse both ground terrain and water bodies at the expense of movement speed\n\n | ADDED (Firestorm base) |
| Toggle Ground Mode | Scrin (+GDI hover) | Unit/structure | AlienDevourerTank, AlienExplorer, AlienGuardianTank, AlienHarvester (+6) | free / 0s | Allows the unit to only traverse ground terrain but regains the lost movement speed\n\n | ADDED (Firestorm base) |
| Dominators Descent | Shared | Unit/structure | (none) | free / 180s | Calls a meteor to the designated area and spawns 3 Demeter Tanks\n\n | ADDED (Resonance/Noon) |

Vanilla rows with no Noon equivalent (REMOVED, not in B because nothing grants them any more) are the last two rows of table A.

### What I would restore for TW (shortlist)

Ranked by value for effort. All are data-only and need an owner decision on the first line of each.

1. **Seed Tiberium, Tiberium Vein Detonation (Nod) and Ichor Seed (Scrin).** Effort low, risk low. The modules are still on the Liquidation Facility and the Reactor; only the command buttons were dropped from the Noon command sets. Re-add `Command_TiberiumFacilitySeedTiberium`, `Command_ChemicalPlantTibVeinDetonation`, `Command_AlienSeedTiberium` to the three command sets. Risk: free button slots (check before) and the economy effect (Seed Tiberium was $500, Firestorm made it $1000).
2. **Cloaking Field (Nod).** Effort low, risk low, same cause (button dropped from the Tech Assembly Plant). The Firestorm text says it also damages allied infantry, which matters for balance; restore with that known.
3. **Rift (Scrin) and Reconstruction Drones (Scrin).** Effort medium, risk medium: Firestorm removed module and command from the structures, so Firestorm structure objects must be edited and some cannot be decompiled (`DECISIONS.md` Earlier work). Reconstruction Drones is the cleaner of the two; Rift competes with Overlord's Wrath on the same building.
4. **Signature Generator (Nod Venom) and Avatar Commandeer.** Effort medium to high, low value; the techs still show in the tech list while the effect is gone. Better to remove the tech text than to restore (consistent with the owner's "text claims, data does not: remove the text" rule).
5. **Not removals, but worth an owner look:** Vanilla Bloodhounds (Pitbull and APC reinforcements, $3000/180 s from the Air Tower) no longer exist; the slot is now Paladin Onslaught at $5500/480 s. If the cheap early reinforcement is missed, a second power could be restored from the vanilla template and OCL, which still exist in the 1.9 stream (effort low if a new id is authored, risk low).

Method files: `TW/_Build/decompiled/base112.zip`, `TW/_Build/compile-112-073/release-root/data/mod.manifest`, `TW/tools/tech_audit/run_audit.py` (decompile pipeline reused), docs `BALANCE_0.1.10.md`, `BALANCE_CHANGES.md`, `CRAWLERS_AND_SILOS_B07.md`, `TECH_AUDIT.md`, `DECISIONS.md`.

