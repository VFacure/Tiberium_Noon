# AI personalities (the earlier KW 0.1.7, the earlier KW 0.1.8)

Build `compile-noon-010` (0.1.8). Generator: `tools/author_subfaction_ai.py` (all 50 skirmish personalities, report
`_Build/reports/subfaction-ai-authoring.json`), compile filter in `tools/compile_core.py`. Proof: `tools/validate_c40.py`
(`reports/c40-validation.json`), per-phase dump `tools/dump_ai_build_c40.py` (`reports/ai-build-c40.json`).
**OWNER TEST** (live AI game; workers do not boot the game).

## What the owner saw

About a dozen skirmish personalities per faction (fixed in earlier work), and an AI that leans on epic and heavy units and does
not use the uplink roster units, while the TW AI plays well on the same data.

## The five vanilla personalities carry Firestorm's reworks

| Id (every side) | Menu name | Content |
|---|---|---|
| `1<Side>Optimal` | Balanced | Firestorm's rework of Balanced (`10<Side>Optimal_FS`) |
| `2<Side>Offensive` | Rusher | `11..._FS` |
| `3<Side>Defensive` | Turtle | `12..._FS` |
| `4<Side>Guerilla` | Guerilla | `13..._FS` |
| `5<Side>Overlord` | Steamroller | `14..._FS` |

Sides: GDI, Nod, Scrin, Random and the six subfactions (50 personalities). The vanilla ids override the stock assets of
the same id; the Random ones point at the vanilla ids; subfaction sides get the family's rework with their opening moves
copied per side. Firestorm's own skirmish personalities (10-21 ..._FS and the 72 subfaction copies) are not compiled.

## Why the AI preferred epic units (earlier work: the cause)

Checked in order; each result has its evidence.

### (a) Data: the same as TW

Decompiled with the project's SageRecover route (KW stock from `inputs/kw-runtime`, TW 1.9 stock from the installed
`Core/*/*.big`, RefPack-decoded) and compared field by field (XML parsed, attributes sorted):

| Layer | KW 0.1.7 vs TW (Firestorm) | Result |
|---|---|---|
| The 15 reworked personalities (10-14 x GDI/Nod/Scrin) | recovered-native vs `_assets/firestorm-unpacked` | identical except Nod's `SpecificUnitCap` (militants 75 -> 50, +rocket militants 50, +Specters 25) and the `_FS` siege-state renames |
| Firestorm strategic states (215 in both) | same | 208 identical; 7 differ only in siege/tripod team sizes |
| Stock states the reworks reference (112: 78 strategic, 34 budget) | KW 1.2 stock vs TW 1.9 stock | strategic: 75 identical, 3 Nod stealth-tank attack states differ; budgets (TW's binary budget records do not decode, so against TW's SDK XML): 24 identical, 0 different, 10 not in the SDK files (the shared investment/tech budgets) |
| `UnitBuilderStandardCombatUnit`, cost, `MaxSimultaneousOfType` of epics and roster units | compiled stream / sources | same as TW; MARV, Mammoth Mk II, Redeemer, Dark Twilight, Hexapod, Annihilator are not builder units in either (built only by their team states); Arcus, Montauk, Conqueror are builder units in both |
| `UnitBuilderUnitChoiceStrategy` | all reworks | Hard/Brutal `Shape="BEST" StandardDeviation="0.25"`; Easy/Medium adaptive; same in TW |
| Opening orders | `OpeningPlans.xml` | every order resolves (ids hash lower-cased, so `GDIWarfactory` = `GDIWarFactory`); the Brutal Turtle "superweapon and mega unit rush" opening orders MARV + Mammoth Mk II (Nod: Redeemer + Dark Twilight; Scrin: Hexapod + Annihilator) at 0 s, as in TW |

No data difference explains an edition difference.

### (b) The engine: KW 1.2 sorts the unit builder's candidates, TW 1.9 does not

Read-only analysis of `RetailExe\1.2\cnc3ep1.dat` against `RetailExe\1.9\cnc3game.dat` with the engine project's
`CNC3-KW_Engine_Improvements/tools/port.py` (masked comparison: layout-dependent addresses masked, everything else must
match). Anchors: the `skirmishai\AIUnitBuilder\AIUnitBuilder.cpp` source path, the RTTI vtables of `AIUnitBuilder`,
`LateGameHeuristic`, `MiddleGameHeuristic`.

- A first sweep of TW's skirmish-AI code region found 1097 of 1539 function starts with an exact KW counterpart (the
  rest include mis-split starts, so the sweep only located candidates; the tree below is the proof).
- The unit-choice call tree (KW `0x806c74`, TW `0x7db7da`), compared recursively (`tools/analyze_unit_builder_c40.py`,
  `reports/c40-engine-analysis.json`): 135 functions identical; 22 differ, of which 17 only in struct offsets (KW's
  structs are larger) or one enum bound (19 -> 25 sides), one counts squad members differently for flagged squads in the
  army-strength metric (`0x81db9b`), and these carry the real changes:
  1. **KW sorts each candidate list** right after building it (`0x806871` and `0x8069bc` end with a call to `std::sort`,
     `0x8051ff`). The comparison is an unsigned "greater" on the first field of the 0x3c-byte candidate record, which is
     the **low 32 bits of the unit's KindOf mask** (the template data's dword +4; checked against the compiled objects:
     Mammoth `0xA2`, MARV `0x80A2`, Orca `0x40A2`, Arcus `0x100040A2`). TW keeps insertion order.
  2. KW supports team requests with several unit types (`0x802dfc`); TW took the first.
  3. KW guards a zero spread before normalising scores (`0x7f3037`); TW would divide by zero.
- The candidate score (`0x7f2d2d` / TW `0x7c8c0e`, 235 instructions) and its effectiveness evaluation are identical.
  `LateGameHeuristic` (KW `0x7f0ecb`), `MiddleGameHeuristic` and `TimerHeuristic` are identical.

How the pick works (KW `0x7f985f`, the same code in TW):

1. **UnitOverride walk.** A random r in [0, 1]; the candidates are walked in list order, each adding its `UnitOverride`
   percentage (a strategic state's value is read before the personality's: `0x7e94d4`); the first whose share covers
   what is left of r is built. While the shares sum to at most 100 % this is an exact, order-independent probability.
   A negative percentage removes the unit from both steps.
2. **Shape pick** (`0x7f9208`) on the candidates' z-scores (score minus the mean, over the RMS: `0x7f3037`).
   `BEST` gives weight 1 to **the list's first candidate**, then walks on giving linear weights to the next ones while
   their z-score stays within `StandardDeviation` below the first's, and stops at the first that falls below. `WORST`
   anchors on the last; the adaptive strategy on a point between the first and the last. `MIDDLE` weighs every candidate
   by its own z-score (triangle of half-width `StandardDeviation` around the mean) and has no anchor.

So `BEST` assumes a list sorted best-first. KW's list is sorted by KindOf bits instead (bit 28 PRELOAD, 26 SIEGE_WEAPON,
23 TRANSPORT, 18 HARVESTER, 15 HUGE_VEHICLE, 14 AIRCRAFT, 10 INFANTRY, then plain vehicles). With Firestorm's Hard/Brutal
`BEST, 0.25` the KW AI therefore keeps building whatever sorts first by those bits: the heavy, siege and epic units (every
Firestorm roster unit carries PRELOAD, the Montauk and the Arcus among them), not the unit that scores best, and with a
spread of 0.25 almost nothing else gets a weight. TW never sorts, so the same `BEST` anchors on an arbitrary first unit and
the walk picks up a broad mix: Firestorm's values were tuned on that behaviour. On top of that, the epic team states
(`GDIMARV_FS` etc.) fire on `ConstantHeuristic` x `LateGameHeuristic` alone: `LateGameHeuristic` is 1 as soon as a
counter in the AI player's state is above zero (`0x7f0ecb`), with no time condition. What sets that counter was not
traced; Firestorm's openings build the tier-3 structures in the first minutes, so an early late-game phase is likely
(inference, not proven). The fix gates the epic states by time either way.

**Cause:** KW 1.2's candidate sort (an engine change against TW 1.9) turns Firestorm's Hard/Brutal "BEST 0.25" into a
fixed pick of the heaviest KindOf class, while the epic team states are ungated.

## The fix (data route, no engine hook)

The engine reads every lever the fix needs, and the levers are order-independent, so no hook is needed (route (i)).
All in `tools/author_subfaction_ai.py` (`tune()`, `tn_assets()`), applied to the 45 family personalities; the five
Random ones are unchanged.

| Change | Values | Why it works in KW |
|---|---|---|
| Hard/Brutal unit choice | `BEST 0.25` -> `MIDDLE 2` | MIDDLE has no anchor: each candidate's weight comes from its own score, so the KindOf sort cannot bias it |
| Build mix (Medium, Hard, Brutal) | `UnitOverride` per family: GDI 85 %, Nod 97 %, Scrin 66 % in total, with every uplink roster unit (GDI 18, Nod 22 entries) | step 1 of the pick: exact probabilities while the total is <= 100 %; a roster unit takes part only once its uplink is owned, the rest falls through to MIDDLE |
| Builder epic (Arcus, Montauk, Conqueror) | `-1%` in the personality; `6%` from 15:00 via the state `TN_<family>LateEpic` (`LateGameHeuristic` x `TimerHeuristic 900s`, weight 999) | a negative share excludes the unit; the state's value is read before the personality's |
| Epic team states (MARV, Mammoth Mk II, Kodiak, Redeemer, Dark Twilight, Hexapod, Annihilator, Conqueror) | `_TN` copies of the `_FS` states with `TimerHeuristic StartTime="900s"` added | the timer returns 0 before 900 s (`0x7e4720`), so the state cannot fire before 15:00; `MaxSimultaneousOfType="1"` still caps each epic at one |
| Brutal Turtle mega-rush opening | `_TN` copy without the two epic orders (and its subfaction clones) | the opening no longer orders an epic at 0 s; the superweapon rush is kept |

Easy keeps Firestorm's adaptive choice and no mix (an easy AI may build badly). Campaign personalities and the `_FS`
states they use are untouched. The mix in numbers is in `MIX` at the top of the tool; the dump shows it per personality,
difficulty and phase.

What each personality will build, per phase (`reports/ai-build-c40.json`, Hard shown; Brutal the same, Medium the same mix
with the adaptive choice):

| Phase | Before (0.1.7) | After (0.1.8) |
|---|---|---|
| Opening | crawler opening; Brutal Turtle 10 %: MARV + Mammoth Mk II (Nod: Redeemer + Dark Twilight; Scrin: Hexapod + Annihilator) ordered at 0 s | crawler opening; no epic order in any opening |
| Before 15:00 | BEST 0.25: the top KindOf class (roster units, siege, the Montauk/Arcus); epic team states live as soon as the late-game counter is set | mix: core units plus the owned uplink's roster units (GDI 9 core + 18 roster entries, Nod 14 + 22, Scrin 18); builder epic excluded; no epic team state |
| From 15:00 | the same | the same mix; builder epic at 6 %; epic team states live, one of each at a time |

## Owner test

1. Skirmish, each faction (GDI, Nod, Scrin and one subfaction), Hard or Brutal, 20+ minutes, the AI allied with you
   (bases visible): before 15:00 the AI builds a mix of its core units and, once its crawler is deployed, that crawler's
   roster units (`docs/AI_ROSTER.md`); no MARV / Mammoth Mk II / Kodiak / Redeemer / Dark Twilight / Hexapod /
   Annihilator / Conqueror / Arcus / Montauk before 15:00; after 15:00 at most one of each.
2. The AI personality list still shows five entries per faction.
3. If the AI is now too weak or builds too much of one unit, the numbers to change are `MIX` and `EPIC_GATE` in
   `tools/author_subfaction_ai.py` (one place for all 50 personalities).
