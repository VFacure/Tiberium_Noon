# Jump-jet fumes for the whole flight, and the Lancer "disc" (KW 0.1.7)

Build `compile-noon-009`. Source edits: `tools/author_c39.py`. Proof: `tools/validate_c39.py` (`jump`). **OWNER TEST.**

## The report (KW 0.1.6)

The jump animation is good and stays. But on the Zone Lancer a strange disc appears under the unit instead of fumes, and
The Zone Enforcer has neither fumes nor the disc. TW had fumes, only too short (the TW maintainer's earlier work).

## What was different from TW

An earlier change appended the Lancer's and Enforcer's jump states at the very end of their draw, after the draw's `PARSE_TRANSITION`
states (`TRANS_IdleToSelected`, `TRANS_SelectedToIdle`). The stock Zone Trooper draw keeps its jump states among the normal
states, before the stunned, crushed and moving states, and TW's the earlier inserts them in the same place (before
`STATE_stunned_flailing`); in TW the fumes play. KW's states sat after the transitions, where the effects the owner saw
(only a take-off effect on the Lancer, nothing on the Enforcer) are what you'd expect from states that do not take over
cleanly during the jump.

## The fix

1. **State position.** The jump states move, unchanged, to just before `STATE_stunned_flailing`, in the stock Zone Trooper
   order: `State_JumpJetInitiate` (take-off), `State_AboutToLand` (Enforcer only, its JMP3 landing), `State_JumpJetJumping`,
   and the in-flight `THROWN_PROJECTILE` state. Animations stay as in 0.1.6 (FLYA; JMP3 landing on the Enforcer), so the
   jump looks the same. Proof: the compiled draws reference exactly the same particle systems and animations as 0.1.6,
   and `State_JumpJetInitiate` now comes before `STATE_stunned_flailing` in the payload (it came after it before).
2. **Whole flight (same as TW).** The five stock jump particle templates are overridden by their own ids, which KW
   already compiles from `_Build/recovered-native/FXParticleSystemTemplate`: `SystemLifetime` 270 on all five (trail was
   45, thrusters 1) and `BurstDelay` 8 frames on the three thruster ones (was 0). Art, shaders, sizes, colours and per-particle
   life are unchanged. The systems follow the bone and end with the state when the unit lands, so 270 is a ceiling, not a
   trail time. Proof: in each compiled template only those fields differ.

| Template | `SystemLifetime` | `BurstDelay` |
|---|---|---|
| `GDIZTJumpTrailFire`, `GDIZTJumpTrailSmoke` | 45 -> 270 | unchanged |
| `GDIZTFireDust`, `GDIZTFireDist`, `GDIZTFireFire` | 1 -> 270 | 0 -> 8 |

Because the ids are the stock ones, every unit with the Zone Trooper jump gets the longer fumes: Zone Trooper, Zone
Defender, Zone Raider, Zone Lancer, Zone Enforcer (and their Steel Talons / ZOCOM players, who build these same objects).

## The disc

The disc is the take-off effect (`GDIZTJumpStartDist`, a heat-haze burst, plus `GDIZTJumpStartFire`) playing on its own,
because the airborne state that follows it did not take over. With the states back in the stock position the take-off burst
is followed by the flight effects as on the Zone Trooper and in TW. If the owner still sees a disc on the Lancer after this,
the next step is to drop `GDIZTJumpStartDist` from the Lancer's take-off state only (TW keeps it; one line in
`author_c39.py`).

## Where the editions differ

- Same particle systems, same bones (`B_SPINE2` trail; jet `T_BACKPACK` on the Lancer, `FXJUMPJET01` on the Enforcer),
  same lifetime override as TW.
- KW also keeps the in-flight `THROWN_PROJECTILE` state with the trail, as the stock Zone Trooper draw does; TW has none.

## Owner test

1. Zone Lancer and Zone Enforcer (GDI, Steel Talons, ZOCOM): jump a long distance. Thruster fire and the fire-and-smoke
   trail stay on the soldiers the whole flight and stop when they land; no disc under the Lancer.
2. Zone Trooper, Defender, Raider: same longer trail, nothing else different.

---

# Jump Jets on the Zone Lancer and Zone Enforcer, and jump-jet fumes (KW 0.1.5)

Build `compile-noon-007`. Source edits: `tools/author_c38.py` (records in `reports/c38-authoring.json`,
`reports/command-queue-overrides-c38.json`). **PENDING LIVE TEST** (the owner's no-live-testing order of 2026-11-19).

## Why the ability could not be found in 0.1.4

KW's Zone Trooper jump is two commands. `Command_ZoneTrooperSquadGetToJumpJetRange` is the button the player clicks
(KW's button template `ButtonJumpJets`); its special ability walks the squad into range and then fires the *chained*
command `Command_ZoneTrooperSquadFireJumpJets`, which does the jump. Stock KW's `GDIZoneTrooperSquadCommandSet` holds both:

`[CallForTransport, GetToJumpJetRange, FireJumpJets, AttackMove, Stop]` (decoded from the stock KW command-set stream,
`_Build/inputs/kw-stock-commandsets`).

An earlier change copied the right modules onto both squads but added only the chained `FireJumpJets` command to their command sets.
KW has **no button template** for that command (`_Build/source/kw-generated/ButtonTemplates.xml` has one only for
`GetToJumpJetRange`), so nothing was drawn on the command bar. TW's an earlier change added both commands, which is why TW worked.

Decoded from the compiled 0.1.4 stream (`compile-noon-006`):

| Command set | 0.1.4 | 0.1.5 |
|---|---|---|
| `FSC_GDIZoneLancerSquadCommandSet` | CallForTransport, Stop, AttackMove, FireJumpJets | CallForTransport, **GetToJumpJetRange**, FireJumpJets, Stop, AttackMove |
| `FSC_C37_GDIZoneEnforcerSquadCommandSet` | CallForTransport, Stop, AttackMove, FireJumpJets | CallForTransport, **GetToJumpJetRange**, FireJumpJets, Stop, AttackMove |

The order is TW's (both jump buttons right after CallForTransport).

## Every unit that should have a jump, checked

Button -> special power -> module chain, from the compiled command sets and the compiled objects' sources:

| Unit (squad) | Command set | Jump command(s) | Special power found on the object |
|---|---|---|---|
| Zone Trooper `GDIZoneTrooperSquad` (+ `_Veteran`) | stock `GDIZoneTrooperSquadCommandSet` | GetToJumpJetRange, FireJumpJets | yes, both |
| Zone Defender `GDIZoneDefenderSquad` | same stock set | same | yes, both |
| Zone Raider `GDIZoneRaiderSquad` (+ `_Veteran`) | same stock set | same | yes, both |
| Zone Lancer `FSC_GDIZoneLancerSquad` | `FSC_GDIZoneLancerSquadCommandSet` | **fixed** | yes, both |
| Zone Enforcer `FSC_GDIZoneEnforcerSquad` | `FSC_C37_GDIZoneEnforcerSquadCommandSet` | **fixed** | yes, both |
| Zone Commando `GDICommando` | `GDIZoneCommandoCommandSet` | ZoneCommandoFireJumpJets | yes |
| Commando `GDICommando_EA` | `GDICommandoCommandSet` | CommandoFireJumpJets | yes |
| Wolverine `GDIWolverine` | `GDIWolverineCommandSet` | WolverineFireJumpJets | yes |

Subfactions (Steel Talons, ZOCOM) build these same main-family objects (`docs/SUBFACTION_RESTORE.md`; the generated
subfaction aliases are structures and MCVs only), so they get the fix with no alias work. There is no separate
"Falcon Commando" object in this data.

## The fumes

Neither the Lancer nor the Enforcer had any jump draw state in KW (TW added them; an earlier change did not), so they jumped
with no jump pose and no exhaust. Both member draws now get the Zone Trooper's jump states, appended after their last
`AnimationState` (no existing state moves), using each model's own airborne animation and the **stock Zone Trooper
particle systems** (no new art):

| State | Condition | Animation | Particle systems |
|---|---|---|---|
| `State_JumpJetInitiate` | SPECIAL_WEAPON_ONE UNPACKING | FLYA, once | `GDIZTJumpStartDist`, `GDIZTJumpStartFire` on the jet bone |
| `State_JumpJetJumping` | SPECIAL_WEAPON_ONE PACKING | FLYA, loop | `GDIZTFireDust`, `GDIZTFireDist`, `GDIZTFireFire` on the jet bone; **trail** `GDIZTJumpTrailFire` + `GDIZTJumpTrailSmoke` on `B_SPINE2` |
| (flight) | THROWN_PROJECTILE | FLYA, loop | trail `GDIZTJumpTrailFire` + `GDIZTJumpTrailSmoke` on `B_SPINE2` |
| `State_AboutToLand` (Enforcer) | ABOUT_TO_HIT | JMP3, once | none |

Jet bone: Lancer `T_BACKPACK`, Enforcer `FXJUMPJET01` (both read from the compiled skeletons `FSC_GUS_INFANTRYT_SKL`
and `FSC_GUS_INFANTRYS_SKL`; the Zone Trooper's own bones `Main_Thrstr_L/R` and `ZT_SPINE2` do not exist on these
models). The Zone Trooper, Defender and Raider already have the trail (they use the stock Zone Trooper draws).

## Where the editions differ

- Same commands, same particle systems and the same bones as TW.
- KW also keeps the trail on the in-flight `THROWN_PROJECTILE` state, as the stock Zone Trooper draw does; TW's earlier work
  draws have no `THROWN_PROJECTILE` state. If the trail looks cut short mid-jump in TW, that state is the difference.

## Live test (PENDING)

1. Build a Zone Lancer and a Zone Enforcer squad (GDI, Steel Talons, ZOCOM): the Jump Jets button is on the command bar
   next to Call for Transport, with the targeting cursor.
2. Jump both: fire and smoke trail behind each trooper for the whole jump, jet flare at launch, then landing.
3. Zone Trooper, Defender, Raider, Commando, Wolverine: unchanged.
