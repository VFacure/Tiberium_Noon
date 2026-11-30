# Tech coverage, owner decisions, Air Supremacy, jump jets (TW 0.1.5)

Data build `compile-112-068`. Source edits: `_Build/tools/author_b08_068.py` (+ `jumpjets_b08.py`), log in
`_Build/reports/author-b08-068.txt`. Build: `_Build/tools/build_b08_068.py`. Proof: `_Build/tools/verify_b08_068.py`
(decompile-and-diff of every touched object, strings, scripts, grep; `_Build/reports/verify-b08-068.json`). Audit re-run:
`tools/tech_audit/run_audit.py` (see `docs/TECH_AUDIT.md`).

The owner approved `_shared/docs/TECH_COVERAGE_PROPOSAL.md` in full, with the recommended option wherever it offers one.
Numbers are the proposal's. **PENDING LIVE TEST** for everything below (the owner's no-live-testing order of 2026-11-19).

## Per proposal line

| ID | Unit(s) | Tech added | What the data now does | Objects |
|---|---|---|---|---|
| G1 | Zone Trooper | Rail Accelerators | `StatusBitsUpgrade` WEAPON_UPGRADED_02 selects `GDIZoneTrooperRailgunAccelerated`, a copy of its railgun with firing duration 1.8-2.2 s -> 1.5-1.8 s (damage 210 unchanged), the Predator's pattern | `GDIZoneTrooper` (member), squad icon, new weapon |
| G2 | Zone Defenders | Resonance Amplifiers | `AttributeModifier_ImprovedResonanceTech` (+25% damage) on the member, as on the Zone Raider | `GDIZoneDefender`, squad icon |
| G3 | Zone Lancer | Laser Range-Finder | `AttributeModifier_LaserRangeFinderMech` (+10% range and vision, 325 -> 357) on squad and member | `FSC_GDIZoneLancerSquad`, `FSC_GDIZoneLancer` |
| G4 | Zone Commando (`GDICommando`, ion-strike designator) | Laser Range-Finder | same modifier: designator range 450 -> 495 | `GDICommando` |
| G5 | Paladin | Overkill | WEAPON_UPGRADED_01 selects `FSC_GDIPaladinLaserEmitter_Overkill`: 1000 -> 1150 damage, radius 8 -> 10 | `FSC_GDIPaladin`, new weapon |
| G6 | GDI Support Crawler | Thermobaric Missiles (option A) | the `_HEATFS` rockets (RIDER1 on the vehicle, RIDERLESS on the deployed forms) and their upgrade sound now answer Thermobaric Missiles; Weaponized Support Crawlers alone fires the base rockets (350 ground / 400 air; 650 / 600 with Thermobaric) | `FSC_GDISupportCrawler`, `FSC_GDISupportCrawler_StructureAircraft`, `FR_AI_FSC_GDISupportCrawler_StructureAircraft` |
| N1 | Avenger, Beam Cannon, Flame Tank, Specter, Spider Drone, Vertigo | Electromagnetic Plating | `FSC_AttributeModifier_NODEPPlatingArmorEffect` (ARMOR 80%, RESIST_EMP 100%) | one module each |
| N2 | Nod Harvester (and its campaign copy), Terror Drone | Electromagnetic Plating | as N1 | `NODHarvester`, `NODHarvesterPVEGameMode`, `NODTerrorDrone` |
| N3 | Nod Defensive Crawler | Electromagnetic Plating | as N1, on the mobile and both deployed forms (player and AI) | `FSC_NODDefensiveCrawler`, `FSC_NODDefensiveCrawler_Deployed`, `FR_AI_FSC_NODDefensiveCrawler_Deployed` |
| N4 | Phantom | Electromagnetic Plating + Disruption Modules | plating as N1; Disruption Modules adds the Terror Drone's stealth pair (stealthed while not moving or firing). It sits beside the Phantom's Cloaking Field pair exactly as the Terror Drone's two pairs do, so no conflict | `NODPhantom` |
| N5 | Cyborg Gunners, Reaper, Obliterator, Templars | Cybernetic Augmentation | `AttributeModifier_CyberneticAugmentation` (SPEED 115%, ARMOR 85%) on squads and members | `NODCyborgInfantrySquad`, `NODCyborgInfantry`, `NODReaper`, `NODObliterator`, `FSC_NODTemplarSquad`, `FSC_NODTemplar` |
| S1 | Buzzers | Advanced Articulators | `AttributeModifier_AdvancedArticulators` (SPEED 150%) | `AlienBuzzers` |
| S2 | Mechapede | Ionizing Hulls | `AttributeModifier_IonStormArmor` (ARMOR 85%) on the head. The segments are stock objects outside the mod stream; the Mechapede's existing Forcefield tech also sits on the head only, so the two techs reach the same object | `AlienMechapede` |
| S3 | Scrin MCV | none (recommended: no change) | - | - |

Every new module also adds the tech's icon (`DisplayUpgrade`) on the unit.

## Owner decisions on the audit list

| # | Item | Done |
|---|---|---|
| 1-3 | Electromagnetic Plating, Red Tiberium Core, Overlord's Blessing/Calling icons | kept as they are (untouched) |
| 4 | Air Supremacy | removed entirely (below) |
| 5 | Disruption Modules | made real on the units. Harvester and Terror Drone: their stealth pair waited for `Upgrade_ActivateDisruptionModule`, which nothing grants; it now answers the researched tech (Harvester: stays stealthed while docking; Terror Drone: stealthed while stationary); the Phantom gets the same pair (N4). **Disruption Tower: not done, blocked.** The shipped stream carries Firestorm's own tower (not the stock one), and SageRecover throws on that asset (`ArgumentOutOfRangeException`); the Firestorm recovery has no source for it either. An override built from the stock tower would silently revert Firestorm's tower, so it was not shipped. The tower is untouched; its text no longer claims the tech, and the research tooltip names Phantoms, Terror Drones and Stealthed Harvesters. Open point in `DECISIONS.md` |
| 6 | Blue Tiberium Core on the Power Plant and Saboteur | text removed |
| 7 | Battle Drones on the Combat Engineer | already true: the Engineer's `SpawnBehavior` spawns `GDIMRTRepairDrone`, the MRT's drone, which carries the Battle Drones machine gun (`StatusBitsUpgrade` WEAPON_UPGRADED_01). No data change; the earlier audit missed the spawn link |
| 8 | HE Ammo on the Kodiak | text removed |

Also removed under point (2) of the item (text claims, data does not): "Sonic Weaponry" from the Guardian (Golum) Cannon and the Ripple Rocket Battery,
"Tiberium Field Suits" from the Barracks, "Blue Tiberium Core" from the campaign Nod Power Plant copy. Added where the data is real and the text
missed it: "HE Ammo" on the Zone Commando. Checked and left: Black Templars (every text that lists it has the module), Blink Packs (no TW text lists it on the
Mastermind; TW has no Explorer), Stealth Generators on the Venom (its text lists the Venom's own "Activate Stealth Generator"
purchase, which is real; only the icon is shared).

## Air Supremacy removed

The earlier audit called it inert; it was not. Lua `OnGDIAirSupremacyPurchased` (event `OnAirSupremacyUpgraded`: USER_2 from the
tech plus USER_5 from a dummy upgrade the aircraft got on creation) granted `Upgrade_AirSupremacyLevelup`, a one-level
promotion. All of it is gone:

- assets removed from the stream: `Upgrade_GDIAirSupremacy`, `Upgrade_AirSupremacyLevelup`, `Upgrade_AirSupremacyDummyUpgrade`,
  `Command_PurchaseUpgradeGDIAirSupremacy` (nothing references them; checked by the build);
- Airfield: the button and the hardpoint `SubObjectsUpgrade`; the button store entry;
- Orca, Firehawk, Hammerhead: the dummy, the USER_2 and the level-up modules; the Orca's and Firehawk's AI Lua list
  `GenericGDIAirSupremacyAircraftFunctions` (it served only this); USER_2/USER_5 are no longer set by anything Air Supremacy,
  and the removed event was the only reader of that pair;
- `data/scripts/scriptevents.xml` (event, event list, Hammerhead handler) and `scripts.lua` (two functions and the dummy
  grant in `OnGDIHammerheadCreated`, whose sub-object hiding stays);
- strings: the six Air Supremacy keys, the Airfield's Researches line, the three aircraft's Upgrades lines.

Coverage after removal: Orca (Ceramic Plating, Thermobaric Missiles), Hammerhead (Ceramic Plating, HE Ammo), Firehawk (Ceramic
Plating, Thermobaric Missiles, Stratofighter Booster) all keep at least two. The grep in `verify_b08_068.py` finds no
`AirSupremacy` in the decompiled stream, the strings, the scripts or the source.

## Jump jets (item 4)

- **Zone Defenders:** already had them: the same squad and member modules as the Zone Trooper and the same stock command set
  (`GDIZoneTrooperSquadCommandSet`). Nothing to add; the text already says "Jump Jets".
- **Zone Lancer, Zone Enforcer:** the Zone Trooper's modules copied unchanged (squad: get-to-range, dispatch, horde trigger,
  the jump weapon `ZoneTrooperFireJumpJets` and its Bezier flight; member: trigger and flight), so cooldown, range and
  behaviour are the Zone Trooper's. Buttons: the two stock Zone Trooper commands, added to `FSC_GDIZoneLancerSquadCommandSet`
  and to a new `FSC_GDIZoneEnforcerSquadCommandSet` (the shared generic infantry set plus the two buttons, so no other unit
  changes). Garrison and transport modules are untouched.
- **Animation:** neither model has the Zone Trooper's jump animations. Their draws reuse the model's own airborne
  animation (`FLYA`) for take-off and flight and, for the Enforcer, its landing animation (`JMP3`). No new art.
- **AI:** the Zone Trooper has no AI module for jump jets (its AI does not use them), so none was copied.
- TW has no subfaction versions of these units.

## Text (localization)

- Every unit above gets its new tech in its Upgrades list; the Lancer and Enforcer get "Jump Jets"; the Terror Drone, Phantom
  and Harvester say what Disruption Modules does to them. The Buzzers had no mod description (stock text, no Upgrades list): a
  mod entry now lists Ichor Plating and Advanced Articulators. The Mechapede lists Forcefield Generators and Ionizing Hulls.
- Tech tooltips name their units: Electromagnetic Plating, Cybernetic Augmentation, Rail Accelerators, Resonance Amplifiers and
  Overkill end with "Affects: ..." (the units the data really reaches); Advanced Articulators, Ionizing Hulls and Disruption
  Modules already listed units and now include the new ones.

## A finding on the way: five source files had drifted

The control compile of `GameObject_GDIAirTower.xml`, `NODAvengerTank`, `NODObliterator`, `NODSpiderDrone` and `NODTerrorDrone`
comes out with empty voice and sound lists, while the shipped objects (built by an older pipeline) have them. Editing them as
they were would have muted those units. They were rebased on the decompile of the shipped object first; the verifier shows
their voice and sound lists unchanged.

## Where the editions differ

KW implements the same proposal in its own edition. TW-specific points: the Disruption Tower could not be edited (Firestorm's tower does not decompile); the Zone Lancer and Zone Enforcer reuse their own airborne animations; the Zone Defender needed
nothing. Known differences from KW 0.1.4: in KW the Disruption Tower's Disruption Modules and the Power Plant's Blue
Tiberium Core are real in the data, so KW keeps those texts while TW removes them (TW's tower cannot be edited; TW's Power Plant
only sets a model state). KW also wired Ionizing Atmosphere on seven Scrin structures (a KW-only owner decision; the TW audit had
no such item). Details in `KW/docs/TECH_COVERAGE_IMPLEMENTED.md`.
