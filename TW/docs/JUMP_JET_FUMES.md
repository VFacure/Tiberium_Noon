# Jump Jet fumes for the whole flight (TW 0.1.8)

Read this section first; the older the earlier section below it explains where the effects are attached.

## The cause

The owner's live test of 0.1.6/0.1.7: the jump works, but the fumes only play at take-off and the trail lasts about 6x too
short. The draw states were right. The stock particle systems themselves are short: they are bone-attached emitters whose own
`SystemLifetime` (frames, 30 per second) runs out while the unit is still in the air.

| Template (stock) | Role | `SystemLifetime` shipped | BurstDelay shipped |
|---|---|---|---|
| `GDIZTJumpTrailFire`, `GDIZTJumpTrailSmoke` | trail behind the unit | 45 (1.5 s) | 0 (one burst per frame, 1 and 2 particles) |
| `GDIZTFireDust`, `GDIZTFireDist`, `GDIZTFireFire` | thruster fire while airborne | **1** (one burst, then nothing) | 0 |
| `GDIZTJumpStartDist`, `GDIZTJumpStartFire` | take-off burst (`State_JumpJetInitiate`) | 0 (burst once) | 0 |

## The fix (data build `compile-112-071`)

The five airborne templates are overridden **by their own ids**, with the same art, shaders, sizes, colours, physics and
per-particle lifetimes, and only the emission length changed. Because the ids are the stock ones, every unit that uses them gets
the fix without touching any GameObject: Zone Trooper, Zone Defender, Zone Lancer, Zone Enforcer and the Commando. The AI, the
draw states, the bones and every GameObject are unchanged.

| Template | `SystemLifetime` | `BurstDelay` |
|---|---|---|
| `GDIZTJumpTrailFire`, `GDIZTJumpTrailSmoke` | 45 -> **270** (x6, 9 s) | unchanged (0) |
| `GDIZTFireDust`, `GDIZTFireDist`, `GDIZTFireFire` | 1 -> **270** | 0 -> **8** frames (the one burst repeats about every 0.27 s) |

The take-off systems `GDIZTJumpStart*` are unchanged. The 270 is a ceiling, not a fixed trail time: the systems are bound to the
bone in `State_JumpJetJumping` (`FollowBone="True"`) and end with the state when the unit lands. Owner test: if a trail ever outlives the
landing, lower `TRAIL_LIFE` and `THRUST_LIFE` in `author_b10_071.py`; if the thruster fire looks thin, lower `THRUST_BURST_DELAY`.

## For the KW edition

The same five template ids exist in KW (stock Zone Trooper jump FX). Do the same override: `SystemLifetime` 270 on all five and
`BurstDelay` 8 on the three thruster ones, nothing else. `_Build/tools/author_b10_071.py` shows the exact edit: it decompiles the
shipped templates, edits two attributes and recompiles. One catch worth knowing: a decompiled template recompiles with the last
bit of a few floats rounded differently (`6.283185` against `6.2831855`); `build_b10_071.py` restores the shipped bytes at those
positions so the only changed bytes are the edit.

## Build and proof

- `_Build/tools/author_b10_071.py` (report `_Build/reports/author-b10-071.json`): writes the five unedited templates to
  `_Build/source/assets/FXParticleSystemTemplate_*.xml`, runs a control compile (`compile-112-071-control`), applies the edit,
  compiles the new build (`compile-112-071`), adds the five Include lines to `source/mod.xml`.
- `_Build/tools/build_b10_071.py` (`_Build/reports/build-b10-071.json`): merges exactly the five assets into the shipped 070 stream
  (26,287 other assets byte-identical); in the archive only `data/mod.bin`, `data/mod.manifest` and `data/mod_l.manifest` change.
- `_Build/tools/verify_b10_071.py` (`_Build/reports/verify-b10-071.json`): decompile-and-diff of each template, shipped 070
  against 071, shows only `SystemLifetime` (and `BurstDelay` on the thrusters) changed; no GameObject, weapon, string or AI asset
  differs; nothing named `NODDisruption*` differs.

## Live test

OWNER TEST (`docs/TESTING.md`, item 16): order a Zone Trooper, a Zone Lancer and a Zone Enforcer squad to jump a long distance;
the thruster fire and the fire-and-smoke trail should stay on the soldiers for the whole flight and stop when they land.

---

# Jump Jet fumes (TW 0.1.6)

## What changed

An earlier change gave the Zone Lancer and the Zone Enforcer the Zone Trooper's jump jets. The owner's live test found that the jump works
and looks right, but the jumping unit has no trailing fumes. In 0.1.6 both units show the Zone Trooper's own jump effects:
the thruster burst on take-off, thruster fire while airborne, and the fire-and-smoke trail behind the unit.

No new art and no new effects were made. The effects are the stock particle systems the shipped `GDIZoneTrooper` draw uses,
placed in the same two draw states with the same attributes (`PersistID="0"`, `FollowBone="True"`).

| Draw state | Particle systems (stock Zone Trooper) | Zone Trooper bone | Zone Lancer bone | Zone Enforcer bone |
|---|---|---|---|---|
| `State_JumpJetInitiate` (take-off) | `GDIZTJumpStartDist`, `GDIZTJumpStartFire` | `Main_Thrstr_R`, `Main_Thrstr_L` | `T_BACKPACK` | `FXJUMPJET01` |
| `State_JumpJetJumping` (airborne): thrusters | `GDIZTFireDust`, `GDIZTFireDist`, `GDIZTFireFire` | `Main_Thrstr_R`, `Main_Thrstr_L` | `T_BACKPACK` | `FXJUMPJET01` |
| `State_JumpJetJumping` (airborne): **trail** | `GDIZTJumpTrailFire`, `GDIZTJumpTrailSmoke` | `ZT_SPINE2` | `B_SPINE2` | `B_SPINE2` |

**The trailing fumes are `GDIZTJumpTrailFire` and `GDIZTJumpTrailSmoke`.** These two names are what the KW edition should use
for the same change.

## Why these bones

The Lancer's model (`FSC_GUS_INFANTRYT_SKN`, skeleton `FSC_GUS_INFANTRYT_SKL`) and the Enforcer's (`FSC_GUS_INFANTRYS_SKN`,
skeleton `FSC_GUS_INFANTRYS_SKL`) have no `Main_Thrstr` or `ZT_SPINE2` bones. Both skeletons have `B_SPINE2`, the spine bone
that matches the Zone Trooper's `ZT_SPINE2`, so the trail sits where it sits on the Zone Trooper. For the thruster effects the
Lancer has its jet pack bone `T_BACKPACK`, and the Enforcer's skeleton has a bone made for this, `FXJUMPJET01`. Each model has
one thruster bone instead of two, so the thruster effects are attached once rather than once per side.

The Zone Defender has the Zone Trooper's own draw states, so it already showed the fumes and needed nothing.

## Build and proof

- Source edit: `_Build/tools/author_b09_069.py` (log `_Build/reports/author-b09-069.txt`): 7 `ParticleSysBone` lines added to
  each of `_Build/source/assets/GameObject_GDIZoneLancer.xml` and `GameObject_GDIZoneEnforcer.xml`.
- Compile: `_Build/compile-112-069` (new) and `_Build/compile-112-069-control` (the unedited source). The control compile is
  equal, asset by asset, to `compile-112-068`; the new compile differs from it in exactly `FSC_GDIZoneLancer` and
  `FSC_GDIZoneEnforcer`.
- Stream and archive: `_Build/tools/build_b09_069.py` (`_Build/reports/build-b09-069.json`): the two assets replace their shipped
  copies in the 068 stream; 26,290 other assets byte-identical; in the archive only `data/mod.{manifest,bin,imp,relo}` and
  `data/mod_l.manifest` change. Strings and scripts are unchanged.
- Proof: `_Build/tools/verify_b09_069.py` (`_Build/reports/verify-b09-069.json`), decompile-and-diff of both units, shipped 068
  against 069: the only difference is the inserted `ParticleSysBone` elements, each effect is one the Zone Trooper uses in the
  same state, the bones exist in each skeleton, and nothing named `NODDisruption*` changed.

## Disruption Tower

Untouched, by the owner's order (2026-11-20): no data, text or `DECISIONS.md` change for the tower in this build.

## Live test

PENDING LIVE TEST (`docs/TESTING.md`, item 15): order a Zone Lancer squad and a Zone Enforcer squad to jump; each soldier should
show a burst at take-off, fire at the back while airborne, and a fire-and-smoke trail behind it, like a Zone Trooper's jump.
