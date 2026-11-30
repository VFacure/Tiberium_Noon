# Tech coverage, implemented (KW edition, 0.1.4)

The owner approved `_shared/docs/TECH_COVERAGE_PROPOSAL.md` in full on 2026-11-19, with the recommended option wherever
it offered one. This page records what the Kane's Wrath edition now does, line by line, plus the other three parts of the
same order: text-only tech claims, the removal of Air Supremacy, and Jump Jets for more GDI infantry.

Everything was authored by one tool, `tools/author_c37.py` (asserted anchors; it refuses to edit twice), and built as
`compile-noon-006`. Its records:

| Record | What it holds |
|---|---|
| `reports/c37-authoring.json` | every edited file (old/new SHA-256) and every object edit with its proposal ID |
| `reports/c37-approved-fields.json` | every changed gameplay field, accepted by `validate_gameplay_source_parity.py` |
| `reports/command-queue-overrides-c37.json` | the two changed command queues, accepted by both queue validators |
| `tech-strings-c37.json` | 43 whole-label text edits, applied by `build_kw_localization.py` (before text asserted) |
| `_Build/source/kw-generated/TechCoverageC37.xml` | the two new weapon variants and the Zone Enforcer squad command set |
| `reports/c37-assets-mirror.json` | the same object edits on the `source/assets` duplicates (see *Proof*) |
| `reports/tech-coverage-c37-KW.json` | the shared coverage analyzer, re-run on the edited sources |

**Live testing: PENDING LIVE TEST.** The owner was using the PC; nothing here was played. What to check is at the end.

## (1) The proposal, per line

Numbers are the proposal's. The modifier or weapon pattern is the one the same tech already uses on similar units.

| ID | Unit (KW objects) | Tech added | What the unit gets | How (KW data) |
|---|---|---|---|---|
| G1 | Zone Trooper Squad (`GDIZoneTrooper`; tech row also on `GDIZoneTrooperSquad`, `_Veteran`) | Rail Accelerators (`Upgrade_GDIArmoryRailgunTechAccelerator`) | firing cycle 1.8-2.2 s -> 1.5-1.8 s, damage unchanged (210) | new weapon `FSC_C37_GDIZoneTrooperRailgunAccelerated` (copy of `GDIZoneTrooperRailgun`, firing duration only), selected by `WEAPON_UPGRADED_02`, set by a `StatusBitsUpgrade` on the research: the Predator pattern |
| G2 | Zone Defender Squad (`GDIZoneDefender`) | Resonance Amplifiers (`Upgrade_GDIEnhancedResonanceTech`) | +25% damage | `AttributeModifier_ImprovedResonanceTech` on the soldier, as on the Zone Raider soldier |
| G3 | Zone Lancer Squad (`FSC_GDIZoneLancerSquad`, `FSC_GDIZoneLancer`) | Laser Range-Finder (`Upgrade_GDILaserRangeFinderUpgrade`) | +10% range and vision: 325 -> 357 | `AttributeModifier_LaserRangeFinderMech` on the squad (its range finder) and the soldier, as Composite Packs sits |
| G4 | Commando (`GDICommando`, the ion-strike commando) | Laser Range-Finder | +10% range and vision: designator 450 -> 495 | `AttributeModifier_LaserRangeFinderMech` |
| G5 | Paladin (`FSC_GDIPaladin`) | Overkill (`Upgrade_GDIOverkill`) | laser 1000 -> 1150 damage, radius 8 -> 10 | new weapon `FSC_C37_GDIPaladinLaserEmitterOverkill` (copy, damage and radius only), selected by `WEAPON_UPGRADED_01` |
| G6 | Support Crawler (`FSC_GDISupportCrawler`, `FSC_GDISupportCrawler_StructureAircraft`, AI copy `FR_AI_FSC_GDISupportCrawler_StructureAircraft`) | Thermobaric Missiles (`Upgrade_ThermobaricMissiles`), **Option A** | Weaponized alone: base rockets (350 ground, 400 air); with Thermobaric: the `_HEATFS` rockets (650 ground, 600 air) | the `RIDER1` (mobile) / `RIDERLESS` (deployed) status that selects `_HEATFS` is now set by Thermobaric instead of Weaponized; Weaponized still sets `WEAPON_UPGRADED_01`, so both are needed. Same pattern as the Nod Support Crawler |
| N1 | Avenger, Beam Cannon, Flame Tank, Specter, Spider Drone, Vertigo | Electromagnetic Plating (`Upgrade_FSC_NODElectromagneticPlating`) | 20% less damage taken, immune to EMP | one `AttributeModifierUpgrade` with `FSC_AttributeModifier_NODEPPlatingArmorEffect` each |
| N2 | Nod Harvester, Terror Drone | Electromagnetic Plating | as N1 | as N1 |
| N3 | Nod Defensive Crawler (mobile, deployed, AI copy `FR_AI_FSC_NODDefensiveCrawler_Deployed`) | Electromagnetic Plating | as N1 | as N1 |
| N4 | Phantom (`NODPhantom`) | Electromagnetic Plating **and** Disruption Modules (`Upgrade_NODDisruptionModules`) | plating as N1; stealth while it stands still | plating as N1. Disruption: the Terror Drone's stealth module (`InvisibilityUpdate`, forbidden while moving or firing) plus a `StealthUpgrade`, as a second stealth pair next to the Phantom's Cloaking Field pair. No conflict: the Nod Defensive Crawler already carries two such pairs. It is triggered by the research directly, because the Terror Drone's route (USER_1 -> Lua -> `Upgrade_ActivateDisruptionModule`) needs a script event list the Phantom does not have. So the Dozer Blades fallback was not needed |
| N5 | Cyborg Squad, Reaper, Obliterator, Templar Squad (squad and soldier objects) | Cybernetic Augmentation (`Upgrade_CyberneticAugmentation`) | +15% speed, 15% less damage taken | `AttributeModifier_CyberneticAugmentation` on the squad and the soldier, as on the Militant Squad |
| S1 | Buzzers (`AlienBuzzers`) | Advanced Articulators (`Upgrade_AlienAdvancedArticulators`) | +50% speed | `AttributeModifier_AdvancedArticulators` |
| S2 | Mechapede (`AlienMechapede`) | Ionizing Hulls (`Upgrade_IonStormArmor`) | 15% less damage taken | `AttributeModifier_IonStormArmor`. KW's Mechapede is one object in this data (no segment objects exist), so the head is the whole unit |
| S3 | Scrin MCV | none (recommended: no change) | - | - |

Every unit also shows the new tech in its tech row (`DisplayUpgrade`) and in its "Upgrades:" text.

**Subfactions:** nothing extra. Their aliases are regenerated from these objects on every build.
**Where KW differs from TW:** in effect, nowhere. In files: KW's objects live in `kw-converted` renders, its two new
weapons and the Enforcer command set in a generated file, and KW's parity gate needs the approved-field list.

### Localization

Every unit above lists its new tech in "Upgrades:" (`<Tech> (<Building>)`, the description standard). The research
texts that name their units now name the new ones: Laser Range-Finder (+ Zone Lancers, the Zone Commando), Advanced
Articulators (+ Buzzers), Ionizing Hulls (+ Mechapedes), Disruption Modules (Phantoms, Terror Drones). The generic ones
say whom they now reach: Cybernetic Augmentation (Nod infantry, cyborgs included), Rail Accelerators (Zone Trooper
railguns), Resonance Amplifiers (Zone Defender sonic cannons), Overkill (damage and radius, the Paladin laser),
Electromagnetic Plating (every Nod vehicle and aircraft except the base roster, plus the Harvester, Terror Drone, Phantom
and Defensive Crawler), Thermobaric Missiles (Support Crawler rocket pods), Weaponized Crawlers (Support) (needs
Thermobaric for full damage). The Mechapede's text also gains Forcefield Generators, which it always had.

## (2) Text-only tech claims (owner: remove the text)

Each claim was checked against the KW data first. The owner's later decisions (below) replaced part of this list.

| Claim | KW data | Done |
|---|---|---|
| Battle Drones on the Combat Engineer | real: the Engineer spawns `GDIMRTRepairDrone`, which gets the Battle Drone gun | kept |
| HE Ammo on the Kodiak | not real: its Thunder Cannon switch is Overkill; nothing reacts to HE Ammo | **text removed** |
| Blue Tiberium Core on the Power Plant | real: its `NODPowerPlantDrone` has a `PowerUpgrade` on it | kept |
| Blue Tiberium Core on the Saboteur | model flag only | **text removed** |
| Disruption Modules on the Disruption Tower | real: stealth module on `Upgrade_ActivateDisruptionModule` | kept |
| Black Templars, Blink Packs, Stealth Generators, Sonic Weaponry | superseded by the owner's decisions | see below |

### The owner's decisions on the former "needs owner decision" list ("make them work")

| # | Item | Finding in the KW data | Done |
|---|---|---|---|
| 1 | Ionizing Atmosphere on seven Scrin structures | the seven had no storm spawner (only a dummy-drone spawner, the tech-tier marker) | **wired**: each gets the Stasis Chamber's own storm spawner (`SpawnBehavior`, `IonStorm`, triggered by the research) beside its marker |
| 2 | Blink Packs on the Explorer and the Mastermind | already real: their blink powers' `SpecialPowerTemplate` needs the research | nothing to change; the audit now follows that gate |
| 3 | Black Templars on Militant, Militant Rocket, Confessor, two Mutant units | already real: their squads gain a Black Hand Templar | nothing to change; the audit now counts the squad for its soldiers |
| 4, 5, 8, 9 | Electromagnetic Plating, Red Tiberium Core, Overlord's Blessing and Calling icons | - | kept as they are |
| 6 | Sonic Weaponry on the Rhino, Missile Battery, Ripple Rocket Battery | already real: the batteries' sonic loadout upgrade needs the research; the mobile Rhino's seismic shells come with its deployed form | nothing to change; the audit now follows both |
| 7 | Stealth Generators on the Venom | already real: the Venom's own Activate Stealth Generator purchase needs the research | nothing to change; the audit now follows that gate |

`docs/TECH_AUDIT.md` now lists no open owner decision.

## (3) Air Supremacy removed

Removed: the research button from the Airfield (`GDIAirTowerCommandSet`), the upgrade (`Upgrade_GDIAirSupremacy`) and its
purchase command (left out of the compile by `compile_core.py`'s `C37_REMOVED`), its button template, the `USER_2`
model-state module and the level-up module on the Orca, Hammerhead and Firehawk, the Airfield's hardpoint mesh module, and
the text on the Orca, Hammerhead, Firehawk and Airfield.

- The `USER_2` hooks: the only things that read them were the script event `OnAirSupremacyUpgraded` (needs `USER_2` and
  `USER_5`) on the Orca, Hammerhead and Firehawk event lists. With the modules gone it never fires. The scripts are frozen
  in the candidate and were not rebuilt; `Upgrade_AirSupremacyLevelup` stays defined (the script still names it, and an
  unknown name in `ObjectGrantUpgrade` is not worth the risk), and nothing reacts to it now.
- `Upgrade_AirSupremacyDummyUpgrade` stays: the aircraft's creation script grants it to play a short `USER_5` animation.
- The research sound and the button image stay as unused assets.
- Coverage after removal: Orca 2 (Ceramic Plating, Thermobaric), Hammerhead 2 (Ceramic Plating, HE Ammo), Firehawk 3. None fell below two.
- Proof: `grep -r Upgrade_GDIAirSupremacy` over the compiled inputs finds only the golden reference files (frozen, not
  compiled now) and the generated campaign aliases before they regenerate; the compiled stream has no such asset
  (see `reports/c37-validation.json`).

## (4) Jump Jets

| Unit | KW | Done |
|---|---|---|
| Zone Defender (`GDIZoneDefenderSquad`) | **already has them**: same squad and soldier modules as the Zone Trooper, and the Zone Trooper squad command set | nothing to change; its text already says Jump Jets |
| Zone Lancer (`FSC_GDIZoneLancerSquad`) | did not | the Zone Trooper's three soldier modules and seven squad modules, copied unchanged (same powers, cooldown, range, flight); `Command_ZoneTrooperSquadFireJumpJets` added to its command set |
| Zone Enforcer (`FSC_GDIZoneEnforcerSquad`) | did not | same modules; it shared `FSC_GenericInfantryCallForTransportCommandSet`, so it gets its own copy of that set plus the Jump Jet button (`FSC_C37_GDIZoneEnforcerSquadCommandSet`) |

**Correction (0.1.5):** in 0.1.4 the Lancer and Enforcer jump could not be used: only the chained
`Command_ZoneTrooperSquadFireJumpJets` was added, and KW has no button for it. 0.1.5 adds the clickable
`Command_ZoneTrooperSquadGetToJumpJetRange` in the stock order, plus jump draw states with the Zone Trooper's exhaust
trail. See `docs/JUMP_JET_FUMES.md`.

The Zone Trooper squads have no AI module for Jump Jets, so none was added. Transport and garrison: the squads' KindOf,
transport slots and Call for Transport are unchanged. No other GDI-side version of these units exists in KW (the
subfactions use the family objects through regenerated aliases).

## Proof

- **Build:** `compile-noon-006` (KW 0.1.4), all pipeline validators (see `STATUS.json`).
- **Decompile-and-diff:** `reports/c37-validation.json` (`tools/validate_c37.py`): compiled stream of noon-006 against
  noon-005; only the objects, weapons, command sets, upgrades and labels named above differ.
- **Coverage:** `_shared/tools/tech_coverage` re-run on the edited sources: every proposal unit at two or more
  (`reports/tech-coverage-c37-KW.json`). Still below two: the Scrin MCV (S3, no change by the recommendation) and the two
  The earlier Support Crawler order proxies (`FSC_SupportCrawlerOrder_*`, objects that replace themselves with the real unit on
  creation; not units). The analyzer reads the `source/assets` duplicates over the compiled `kw-converted` renders, so
  the same edits were mirrored onto those duplicates (`author_c37.py --mirror-assets`); the build does not read them.
- **Text and data agree:** `docs/TECH_AUDIT.md`, zero open owner decisions.

## PENDING LIVE TEST

- Zone Lancer and Zone Enforcer: the Jump Jet button works, the squad flies and lands; their models have no jump
  animation of their own, so check it looks acceptable; loading into transports and garrisons still works.
- Phantom: plating, and stealth while still after Disruption Modules; still captures and deploys.
- Support Crawler: Weaponized alone fires the base rockets; with Thermobaric the stronger ones.
- Paladin with Overkill, Zone Trooper with Rail Accelerators: fire normally.
- Ionizing Atmosphere: the seven structures get a storm after the research.
- Airfield: no Air Supremacy button; Orca, Hammerhead, Firehawk build and fly normally.
