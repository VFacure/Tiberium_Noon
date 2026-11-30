# One themed uplink per side (KW 0.1.11 / 0.1.12)

Build `compile-noon-013`. Source edits: `tools/author_c46.py` (sides and unit lists in `tools/c46_sides.py`; record
`reports/c46-authoring.json`). Proof: `tools/validate_c46.py` (`reports/c46-validation.json`, runs in the build pipeline),
the pipeline's queue and parity validators (chained with `reports/command-queue-overrides-c46.json` and
`reports/c46-approved-fields.json`). **OWNER TEST** (no live testing by workers).

## What each side gets

Every one of the nine sides has ONE uplink, **$0, 1 second to research**, that gives **+10 % rate of fire and +10 % health**
(`RATE_OF_FIRE 110%`, `HEALTH_MULT 110%`, the data's multiplicative convention; the same convention as Nod's Tiberium
Infusion) to that side's units. Text of each: *"Provides faster rate of fire and increased health to <units>."*

| Side | Uplink | Units (single-model objects; a squad's members) |
|---|---|---|
| GDI | Aerial Doctrine Uplink | all aircraft: Orca, Hammerhead, FireHawk, Arcus, Hammerhead Mk.II, Hurricane, Orca Mk.II, Paladin (the aircraft), Orca Battle Fortress (and its Veteran/Elite/Heroic forms) |
| Steel Talons | Talon Armour Uplink | Predator Tank, Wolverine, Titan Walker, Falcon |
| ZOCOM | Zone Command Uplink | Shockwave, Zone Raider, Zone Trooper, Zone Enforcer, Zone Defender, Zone Lancer, Zone Commando |
| Nod | Raider Cell Uplink | Attack Bike, Raider Buggy, Scorpion Tank, Stealth Tank Mk.II |
| Black Hand | Black Hand Zeal Uplink | Militant Rifle, Militant Rocket, Black Hand Squad, Saboteur, Fanatic, Shadow, Cobra Commando |
| Marked of Kane | Cyborg Ascension Uplink | all Secret Shrine units (Cyborg Gunners, Tiberium Trooper, Pummeler, Cyborg Reaper, Cyborg Commando), Cyborg Decimator, Cyborg Obliterator, Cyborg Commando GR7, Templar |
| Scrin | Scrin Fleet Uplink | Devastator Warships, Planetary Assault Carriers, Stormriders and Drone Ships (`AlienDevastatorWarship`, `AlienPlanetaryAssaultCarrier`, `AlienStormrider`, `AlienMCV`: the Drone Ship is the Scrin MCV aircraft). Real list since earlier work (owner decision 2026-11-22). |
| Reaper-17 | Reaper Harvest Uplink | Seekers, Gun Walkers, Devourer Tanks, Corrupters, Reaper Tripods and Shard Walkers (`AlienSeekerTank`, `AlienGunWalker`, `AlienDevourerTank`, `AlienCorrupter`, `AlienAnnihilatorTripod`, `FSC_AlienShardWalker`). |
| Traveler-59 | Traveler Swarm Uplink | Buzzers, Disintegrators, Assimilators, Cultists, Mechapedes and Seekers (`AlienBuzzers`, `AlienRazorDrones` = the Disintegrators, `AlienAssimilator`, `AlienCultist`, `AlienMechapede`, `AlienSeekerTank`). |

**Why Alien* ids for the subfactions.** The Noon roster has one Scrin object set shared by all three sides; the stock Reaper17*/Traveler59* objects are not in the compile. So the Reaper-17 and Traveler-59 lists name the shared objects, each module gated by that side's marker (`RequiresAllTriggers`); the Seeker is in both lists (two modules). The Reaper Tripod is the Annihilator Tripod. Changing a list: edit `tools/c46_sides.py`, then `python tools/author_c48.py --write` (removes the three sides' modules and re-adds them; idempotent).

## The calls made where the order left a detail open

- **"Cyborg Exterminator"** does not exist in the data. The closest unit is the **Cyborg Decimator**, which is in the list. Searching every Nod infantry
  object found one more cyborg that is not on the Shrine list, the **Cyborg Commando GR7** (`FSC_NODCyborgCommando_EP1`), also in the list.
  The Nod infantry objects that exist but are not buildable in Noon (Confessor, High Confessor, Enlightened, Black Templar) are in no list.
- **Black Hand "any other non-cyborg infantry":** Fanatic Squad, Shadow Squad and the Cobra Commando (Nod Commando) were added to the four named
  units. Templar is Marked of Kane's.
- **Nod "Stealth Tank Mk II ('Diversion')":** there is no label "Diversion". The object is `FSC_NODStealthTank_EP1`, shown as "Stealth Tank Mk.II"; the
  vanilla Stealth Tank is not in the list. "Raider Buggy" is the object `NODScorpionBuggy` (shown "Raider Buggy"), "Scorpion Tank" is `NODRaiderTank`.
- **Shockwave Artillery:** the unit `FSC_GDIShockwave` ("Shockwave"). The power of the same name is not a unit.
- **GDI's Orca Battle Fortress** is an aircraft (KindOf AIRCRAFT, built in the vehicle tab), so it is in "all aircraft".
- **Scrin has no crawlers.** Its research structure is the **Signal Transmitter** (it already researches Planetary Devastation, Advanced
  Production and Overlord's Blessing), so that is where the three Scrin-family uplinks are listed.

## How it works (so a side only sees and gets its own)

Every player starts with a *faction* player upgrade (`PlayerTemplate InitialUpgrades`): the main faction's `Upgrade_<GDI|NOD|Alien>Faction`, and a
subfaction additionally has its own (`Upgrade_SteelTalonsFaction`, `Upgrade_ZOCOMFaction`, `Upgrade_BlackHandFaction`, ...). The subfactions play the main
family's crawlers and units, so these markers separate the sides:

- **The button.** Each human crawler's command set lists the main side's uplink after its other uplinks. A `CommandSetUpgrade` module per subfaction,
  triggered by that subfaction's marker, swaps in a copy of the set (`FSC_C46_<Side>_<set>`, in `kw-generated/SubfactionUpgradesC46.xml`) where the main
  uplink is replaced by the subfaction's. So a GDI player sees the Aerial Doctrine Uplink, a Steel Talons player the Talon Armour Uplink, a ZOCOM player the
  Zone Command Uplink, on all three crawlers.
- **The effect.** Each unit carries one `AttributeModifierUpgrade` per side that lists it. A subfaction's module needs BOTH the side's upgrade and the side's
  marker (`RequiresAllTriggers`); the main side's module needs its upgrade and `ConflictsWith` the family's subfaction markers. A Predator of a GDI player
  therefore ignores the Steel Talons upgrade, and a Steel Talons player's Predator takes only theirs. Promotion variants (`_Veteran`, `_Elite`, `_Heroic`) carry the
  same module.
- **The AI.** The six AI crawler sets list every uplink of their family, and each AI crawler (`FR_AI_...`) is granted all of them at creation
  (`GrantUpgradeCreate`), exactly how the Weaponized uplinks already reach the AI. Only the owner's own side's modules fire, so a Steel Talons AI
  gets only the Talon Armour effect, whatever the crawler grants. The five vanilla personalities use the same crawlers, so all of them have it. The
  Scrin-family AI has no crawler: it researches from the Signal Transmitter's command set through the upgrade's `SkirmishAIHeuristic IMPORTANT`
  (UNVERIFIED, see below).

## Files

`kw-generated/SubfactionUpgradesC46.xml` (nine `UpgradeTemplate`, nine `AttributeModifier`, nine research `LogicCommand`s with their buttons, 14 command-set copies);
the six human crawler objects, the six AI crawler objects, the Signal Transmitter and 46 unit objects (one module each) in their existing files;
13 command sets; labels in `localization-fallbacks.json`. Icons reuse the crawlers' and the Signal Transmitter's portraits.

## Owner test

1. A GDI game: research the Aerial Doctrine Uplink on any crawler (it is next to the Orbital Command uplinks, $0, 1 s): every aircraft gets +10 % health and
   fires about 10 % faster. A Steel Talons / ZOCOM game: the same crawlers show Talon Armour / Zone Command instead, and only those units change.
2. Nod, Black Hand, Marked of Kane: the three Nod crawlers show Raider Cell / Black Hand Zeal / Cyborg Ascension respectively.
3. Scrin, Reaper-17, Traveler-59: the Signal Transmitter shows only the player's own uplink; the units of that side's list (see the table) get +10% rate of fire and health. The Seeker is in both subfaction lists, each gated by its marker.
4. A Hard AI of each side: its crawler already has its uplinks (granted); its units are 10 % tougher.

**UNVERIFIED offline:** that `CommandSetUpgrade` switches the set at the moment the crawler deploys for a subfaction player, that the engine keeps
the 1-second research visible in the queue (nothing else in the data researches in 1 s except the Free Crawler tokens), and the Scrin AI research path.

## Validation

`tools/validate_c46.py` on the built stream: the nine upgrades are PLAYER, cost 0, 1 s; each modifier is exactly RATE_OF_FIRE 110 % and HEALTH_MULT 110 %;
every human crawler lists exactly one themed uplink (its main side's) and has a copy of its set per subfaction with exactly the subfaction's; every AI
crawler set lists all the family's and every AI crawler grants all of them; for every side the objects that reference its modifier are EXACTLY the
unit list (plus variants); the labels exist and carry the required wording.
