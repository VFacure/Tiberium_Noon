# Owner answers and new requests (round 3 brief)

Source: the owner's `A:` lines in `C:\Users\Vinicius Facure\Desktop\Balance Decisions - Questions and Stats.md`
(read that file for the exact words; do not edit the `A:` lines) plus the owner's message after round 2.
The owner decides every number. Survey and suggestions stay separate. Judge on the eight dimensions
(mobility, evasion and survivability beyond health, range and engagement, role, tech and access cost, utility,
counters and synergies, upgrades), never health and cost alone.

## The headline rule (Q1, Question 0, Q5, Q8, N3)

**Add BLAST and LASER (and any other missing type) resistance rows to the native Firestorm armors, similar to the
Resonance values. Nerf the imported (`FSC_`) armors' resistance percentages towards Firestorm levels, WITHOUT changing
base HP. Epics keep the Resonance values** ("Resonance values; the port is incomplete"). The two halves meet in the
middle: native units gain rows they never had, imported units lose some of the toughness Resonance gave them.
Almost every unit is therefore touched. A revamp pass is required.

## Decided so far

| Item | Owner decision |
|---|---|
| Q1 | The rule above. |
| Q2 Arcus | Keep as is (limited epic). |
| Q3 multiroles | Keep all; do not touch. |
| Q4 uplink | Keep the uplink as the gate. |
| Q5 Mammoth EP1 | Resistance rows fix most of it, AND the price rises 40%. **DECIDED by the owner: price becomes a value ending in two zeros (3,000 x 1.4 = 4,200).** Verify the current price from the data before quoting it. |
| Q6 Mastodon | Both turrets fire. High range is intended (walker). Raise its CANNON resistance and lower overall HP proportionally. |
| Q7 Flame Tank MK.II | Option A, "very important". ALSO nerf the vanilla (native) Flame Tank against vehicles: both too strong. |
| Q8 Montauk | Option A, but give it a little resistance. |
| Q9 imported defenses | Option A WITHOUT range changes. **Standing rule: never change a range unless the owner asks.** |
| Q10 Stealth Tank MK.II | Option B (see report text). |
| Q11 Bulldog | Owner rejects the framing: Predator is anti-armor, Bulldog is anti-air; do not nerf the Bulldog against aircraft relative to the Predator. Do not compare roles that differ. |
| Q12 prices | The owner chose none of them; the docs show that. |
| Q13 | Not understood: re-explain from scratch in plain words (the question wording failed). |
| Q14 retired units | Leave them out; they were deleted. |
| Q15 | Nothing abnormal seen in the game from the listed live tests (treat the tick-rate unknowns as unresolved data questions, not as game issues). |
| Q16 | Ignore veterancy. |
| N1 | If changed, make the existing Nod armor upgrade apply to the vanilla units. |
| N2 | Intended (Indra/Underminer stay on the Infantry Uplink). |
| N3 | Underminer: fix its LASER weakness to a reasonable percentage. |
| N4 | Option A (trim Shard Walker anti-air bonus), no tick test. |
| PIERCE | Do not retype Zone Enforcer PIERCE to GUN: "they're not anti-infantry". |

## New requests

1. **GDI sonic weapons**: the owner feels they are underpowered. Confirm or refute with data (Zone Shatterer, Shockwave, Juggernaut,
   Zone Trooper/Enforcer, sonic defenses, any sonic upgrade; Harmonic Resonators). Eight dimensions, upgrades included, versus native peers.
2. **Imported air units**: the owner feels HP should be lowered moderately across all imported aircraft. Test the hunch: compare imported
   aircraft with native peers on every dimension (CV, EHP with the resistance rule applied, speed, anti-air exposure, upgrades) and propose
   moderate HP trims with numbers, plus which aircraft do not need one.
3. **Question 13**: re-explain, plainly, with the actual data. Done by the merge lane.
4. **Tactical core concern, not yet addressed**: for every imported unit, which damage-resistance rows does it have compared with its closest
   native counterpart (example: does the Zone Enforcer have the same damage resistance types as the Zone Trooper, since one is Firestorm
   and one is not?). Produce a pairing table (imported unit vs native counterpart): armor template, percent per damage type, side/rear scalars,
   and whether the armor is the "same structure" or differs. Include infantry, vehicles, aircraft, structures, Scrin.
5. **Explain each damage type** in plain words with real examples from the data: what CANNON, ROCKET, GRENADE, GUN, SNIPER, FLAME, LASER, BLAST,
   PIERCE, FORCE, REFLECTED, TIBERIUM, MINE, HEALING, UNRESISTABLE are, which weapons use them, and especially the difference between BLAST and
   GRENADE (and BLAST versus CANNON/ROCKET). Name real units and numbers.
6. **Scrin**: add the Resonance damage resistance rows to Scrin armors (native Scrin armors have none for LASER/BLAST etc.); list the exact rows
   and the imported Scrin armors, and note that the unit spreadsheet found no produced Scrin units: reconcile (Shard Walker, Phantasm, Dominator
   Ravager, Demeter Tank).
7. **Rewrite the decision files** (see lane items): the owner-facing Desktop file and the project `DECISIONS.md` must record the owner's answers
   (kept verbatim) and the new rule, and the next questions must be asked in plain words tied to numbers.

## Standing constraints

Read-only survey: touch no mod files. Never change a range unless the owner asks. Unit data workbook: `_Balance\Unit_Stats.xlsx`
(and `build_unit_stats.py`) holds resolved resistances, weapons and upgrades for 199 units; reuse it. Known data gaps (tick rates, tech prerequisites,
display names) stay marked as gaps, never guessed.

## Round 3 scope (owner, latest message): PREVIEW ONLY

The owner wants to see the explanations and the Zone Enforcer pairing table FIRST, before the full re-run. So this round does only:
(a) the plain-language damage-type guide plus the re-explanation of Question 13; (b) the imported-vs-native resistance pairing table.
Do NOT start the sonic review, the air-HP review, the Scrin rows proposal or the decision-file rewrite; those wait for the owner's go-ahead.
