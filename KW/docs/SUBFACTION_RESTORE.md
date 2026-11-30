# Subfactions restored

## Earlier work (build `compile-noon-003`, version 0.1.1): the subfactions are selectable in the real game

### What the owner saw

`compile-noon-001`/`002` (stage B, below) loaded and played, but the skirmish Side dropdown offered only **Random, GDI,
Nod, Scrin**. Every validator had passed.

### Cause (proven in the live game)

**Kane's Wrath lists one skirmish/lobby faction per PlayerTemplate `Side`, not one per playable template.** Stage B set
all nine templates `PlayableSide = Yes`, but it also moved each subfaction onto its family's Side (`Side = GDI`, `NOD`,
`Alien`). Nine playable templates on three Sides show as three entries. The engine turns the Side name into a faction id
(`cnc3ep1.dat` 1.2, the compare chain at `0x5408F8`: GDI, SteelTalons, ZOCOM, NOD, BlackHand, MarkedOfKane, Alien,
Reaper17, Traveler59). The skirmish list, its icons and its strings key on that id.

Before stage B, the predecessor hid the subfactions only with `PlayableSide = No` on all six templates. Nothing else hid
them: no UI window, string table, map player list or engine filter. Stock KW is `PlayableSide = Yes` with the native Side.

Proof, booted with the mod really loaded (see *How the live test loads the mod*):

* `reports/live-c34/04-side-dropdown-noon002.jpg`: the deployed `compile-noon-002` shows Random, GDI, Nod, Scrin.
* `reports/live-c34/05-side-dropdown-native-sides-diag.jpg`: the same build, with a 12 KB diagnostic BIG in front
  that changes only `data/ini/playertemplate.ini` (the six subfactions back on their native Side). The dropdown shows
  all ten entries: Random, GDI, Steel Talons, ZOCOM, Nod, Black Hand, Marked of Kane, Scrin, Reaper-17, Traveler-59.
  One INI field, one variable, so this is the cause.

### Fix

1. `tools/author_kw_player_templates.py`: each subfaction **keeps its native Side**, as in stock KW. Its gameplay
   is still the family's, through the template (starting building, spellbooks, AI type, money and income rules, the
   family upgrade next to its own). The tool now asserts that the playable templates have nine distinct Sides.
2. The only side-keyed AI in this build is the skirmish personality and the opening moves it names. The Firestorm AI
   start chain (crawler dispatch, controllers, starting funds) is object-based and rides on the family's MCV/pod. A new
   pipeline step, `tools/author_subfaction_ai.py`, writes `_Build/source/kw-generated/SubfactionAI.xml`. It holds, for
   each subfaction Side, a copy of each of the family's 12 skirmish personalities (`<id>_<Subfaction>`, PersonalityType =
   id, Side = the subfaction) and of the opening moves they name. That is 72 personalities and 96 opening moves; no
   family asset changes. `compile_core.py` includes it.
3. The structure/MCV aliases are unchanged from stage B (the family's current objects). A subfaction player owns
   family-side objects the same way a player owns a captured building.

### What is proven

* `tools/validate_subfactions.py compile-noon-000.big compile-noon-003.big`: **all seven checks passed**
  (`reports/subfaction-validation.json`). The new **`side_list`** check computes what the game really shows (one
  entry per distinct engine-known Side among the playable templates) and requires all nine. `compile-noon-002` would
  fail it. **`ai`** now also requires every subfaction Side to carry the family's 12 personalities and their opening
  moves in the compiled stream. **`isolation`** allows only those additions; the string table changes only by the 96
  added opening-move names (0 removed).
* Against the deployed predecessor `compile-noon-002` (`reports/noon-003-vs-noon-002.json`): 45,263 stream assets
  equal, **0 changed**, 168 added (the subfaction-side AI). The three main factions are byte-identical.
* Every pipeline validator passes (227 queues with 0 differences; source parity 0 unexplained; campaigns; presentation;
  byte colours).
* **Live, deployed `compile-noon-003` alone** (no overlay):
  * `08-side-dropdown-noon003-deployed.jpg`: all nine factions plus Random are listed and selectable.
  * `10-ingame-steeltalons-human-start-noon003.jpg`: a Steel Talons human starts with the Firestorm deployment
    crawler, 20,000 credits and the gold Firestorm HUD. Those are Tiberium Noon-only, so the mod is loaded.
  * `11-blackhand-ai-base-built-noon003.jpg`: a Black Hand skirmish AI (allied, for shared vision) builds a full Nod
    base within about four minutes: power plants, refineries, Hand of Nod, war factory and defences.

### How the live test loads the mod

`tools/live/launch_kw.py [big ...]` writes `_Build/live_test_english_1.2.skudef`, a full config chain: each BIG as an
absolute `add-big`, then every stock `add-config` of `CNC3EP1_english_1.2.SkuDef` with absolute paths. It starts
`RetailExe/1.2/cnc3ep1.dat -config <that> -win`. A BIG listed earlier overrides a later one (the diagnostic overlay
proved this). `tools/live/screen.py` captures only the game window (`PrintWindow`) and clicks in game-client
coordinates. `tools/live/overlay_big.py` writes the small diagnostic BIGs.

### Still for the owner's live test

* The other subfaction AIs in skirmish (one of each: Steel Talons, ZOCOM, Marked of Kane, Reaper-17, Traveler-59).
  Their data is the same copy as Black Hand's.
* Campaign subfaction enemies and Global Conquest placement: unchanged by earlier work (see below and `DECISIONS.md`).
* Online/LAN lobby: same Side list code, not opened here.

---

# Stage B (build `compile-noon-001`, version 0.1.0). Superseded by earlier work for the template Side.


The six subfactions: Steel Talons and ZOCOM (GDI), Black Hand and Marked of Kane (Nod), Reaper-17 and Traveler-59
(Scrin). Their template ids are `FactionSteelTalons`, `FactionZOCOM`, `FactionBlackHand`,
`FactionMarkedOfKane`, `FactionReaper17`, `FactionTraveler59` (verified in the KW template INI).

## What was wrong (evidence)

### How the subfactions had been disabled

The data inherited from the predecessor (descending from Tiberium Resonance) treated the six subfactions as hidden story
identities. The player-template author (`tools/author_kw_player_templates.py`) did the following:

* set `PlayableSide = No` on all six, so they were not selectable;
* kept each one on its **own native side** (`Side = SteelTalons`, `ZOCOM`, ...);
* gave each the main family's starting building, spellbook, AI type and money rules, plus the main family's upgrade
  next to its own.

Separately, 119 subfaction structures and MCVs (`SteelTalonsWarFactory`, `BlackHandConstructionYard`, ...) were replaced
by **aliases of the Firestorm main-family objects** (`tools/author_campaign_structure_aliases.py`,
`source/kw-generated/CampaignStructureAliases.xml`). These keep the subfaction id and side but use the main family's
command sets. For example, `SteelTalonsWarFactory` uses `GDIWarFactoryCommandSet` and `SteelTalonsConstructionYard`
uses `GDIConstructionYardCommandSet`. Those command sets build only main-family objects, all `Side = GDI` (or NOD,
Alien).

### The campaign no-spawn (Mission 2 "Steel Talons", `cm_1_2_steel_talons`)

The map is stock. Its two enemy players are `Plyr_GDI_STL_A` and `PlyrGDI_STL_B`, both `FactionSteelTalons`.
The trace (`tools/trace_subfaction_campaign.py`, report `_Build/reports/subfaction-campaign-trace.json`) shows:

* the mission's own reinforcement teams use stock Steel Talons units (Hammerhead, Wolverine, Titan, Behemoth,
  Missile Soldiers, Combat Engineers, FireHawk). **All of them resolve in our stream**, so a missing object is not the
  cause;
* the main enemy army is not placed. It is **built by a skirmish AI**: `SpawnInGDIBase` creates
  `SteelTalonsConstructionYard` and power plants for `Plyr_GDI_STL_A`, then `TurnGDISteelTalonsOn` runs
  `SKIRMISH_AI_MAKE_BASE` on that player. The base it gets is made of our aliases (`SteelTalonsWarFactory` ×2,
  `SteelTalonsGolumCannon`, `SteelTalonsWatchTower`, `SteelTalonsAABattery`).

The AI on that player is the stock KW Steel Talons AI. Its strategic states and budgets
(`tools/trace_subfaction_ai.py`, `_Build/reports/subfaction-ai-trace.json`; 189 subfaction AI assets read from the
stock stream) ask only for Steel Talons units: Wolverine, Titan, Combat Engineer, Grenadier, APC, Behemoth, FireHawk,
Predator, Orca, Hammerhead, Mammoth, Pitbull and others. The player's factories are aliases that can build only Firestorm
GDI units, and the KW AI builds only objects of its player's side. A `Side = SteelTalons` player standing on `Side = GDI`
production therefore finds **nothing it can build**. Its base never grows and its army never appears.

That is the no-spawn. Every other campaign mission with a subfaction AI has the same shape: Rio (Black Hand),
Brother Marcion (Black Hand, Steel Talons), Tiberium Research (Steel Talons), Capture Giraud (Black Hand), MARV (ZOCOM),
Traveler-59, Tacitus A (ZOCOM, Reaper-17), Marked of Kane, Tacitus B (Marked of Kane, ZOCOM).

A second, smaller fault was found on the way. The alias file was generated before later fixes reached the main
objects, and was never regenerated. The subfaction MCVs therefore carried an older AI seed instead of the main MCV's
AI start chain (`ModuleTag_FR_AIStart*`), and the other subfaction structures missed later main-object fixes.

### Global Conquest armies outside the map

See `docs/GC_SUBFACTION_SPAWN.md` for the engine path (static disassembly of KW 1.2). The engine places armies the same
way for every side, and its only off-map placement is the world-origin fallback for a missing `Player_N_Start`
waypoint, which no stock GC map lacks. The cause above (the AI cannot build) does **not** place anything off-map, so the
two faults are **not proven to be the same**. Stage B changes what a subfaction army's player is (now its main
family's side, AI and production). It does not change GC army placement. The GC report stays open for a live test.

## What changed (stage B)

1. **Templates** (`tools/author_kw_player_templates.py`, now a pipeline step): all nine faction templates are
   selectable. Each subfaction plays its **main family's side** and keeps its own name, colours and faction upgrade.
   Everything the KW engine keys on side is therefore the main family's: skirmish AI personalities, opening plans,
   unit and base builders, crawler AI, starting building, roster and spellbook. Scripts and maps address players and
   templates by name, and those names are unchanged.
2. **Aliases regenerated** (`tools/author_campaign_structure_aliases.py`, now a pipeline step): every subfaction
   structure and MCV alias is the main family's current effective object with only `id`, `Side` and `EquivalentTo`
   changed. That includes the MCV AI start chain and every later fix to the main objects.
3. The three main factions are untouched. The isolation check proves this.

The subfactions' unique stock units are not buildable by players (the owner accepted this); story scripts that spawn
them directly still do.

## What is proven statically

Build `compile-noon-001` (SHA-256 `f1485008…ddcd4`), deployed side by side as `Mods/Tiberium_Noon`.

* Every pipeline validator passes: 227 compiled queues with 0 differences; source parity over 5,572 assets and
  1,504,165 fields with 0 unexplained changes; all campaign differential, ownership, dependency and pointer checks;
  presentation with 0 missing labels or images; byte colours with 0 failures.
* `tools/validate_subfactions.py` → `reports/subfaction-validation.json`, **all six checks passed**:
  * **templates:** all nine faction templates are selectable. Each subfaction has its family's side, starting
    building, spellbooks, AI type, money and income rules, and keeps its own upgrade. The main templates are
    byte-identical to stage A.
  * **aliases:** all 119 equal the current main objects apart from id and `EquivalentTo`. The six MCVs carry the full AI
    start chain.
  * **resolve:** every starting building, alias, prototype and command set is in the stream.
  * **ai:** each family side has 12 skirmish personalities and the crawler AI. The GDI and Nod opening plans apply too;
    Scrin has none, exactly as main Scrin.
  * **isolation:** against stage A, exactly the 119 alias objects changed: in the stream, plus one mission-local copy
    in Brother Marcion's map stream. The other **45,144 stream assets are byte-identical**, all cdata is
    byte-identical, the CSF differs only in the version label, and the template INI only in the six subfactions'
    `Side`/`PlayableSide` lines.
  * **campaign:** no spawn reference that stage A resolved is unresolved now.
* The per-change validators from earlier rounds (c25 to c31, m24, empty level-up OCL) each compare two specific
  historical builds. They are not re-run. Their subject, the main-faction objects, is byte-identical to stage A, and
  stage A is byte-identical to the build where they all passed.

## What is not proven (needs the owner's live test)

* That the KW AI builder really filters by player side. That is how a SAGE AI chooses buildable templates, and it
  matches the observed symptom, but it was inferred, not disassembled.
* Whether mission-specific AI personalities (`CM_1_2_Steel_Talons_AIP_SteelTalons_Main` and the like), which still
  prefer Steel Talons units, will build main-family units when those are all they have. The stock unit builder weighs
  preferences against what is buildable, so they should, but only a live test shows it.
* Global Conquest placement (above).

## Owner's live-test list

1. Campaign Mission 2 (Steel Talons): Steel Talons enemy units appear, their base grows, they attack.
2. A second subfaction mission, e.g. Mission 4 (MARV, ZOCOM) or Traveler-59: the enemy AI builds and attacks.
3. Global Conquest: a battle against a subfaction army on a stock map and on a custom map. Enemies are inside the map
   and the battle can be won.
4. Skirmish: each of the six subfactions can be picked in the faction list (name and icon shown), and a skirmish AI of
   each one deploys its MCV, builds and attacks like its main faction (including the opening crawler).
5. Skirmish as a human subfaction: the yard, factories, spells and crawlers are the main faction's.
6. The three main factions play exactly as before.
