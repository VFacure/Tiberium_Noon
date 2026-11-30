# Balance report: imported (`FSC_`) units inside Firestorm

Owner's report for earlier work (full merge of all three lanes). Part 1 is the survey, Part 2 holds every
suggestion, Part 3 holds the questions only the owner can answer. **The owner decides every number; nothing is
applied or assumed accepted. Nothing was edited, built, deployed or tested in game.**

Lane files (read-only inputs): [`lane-aircraft.md`](lane-aircraft.md) (11 aircraft),
[`lane-gdi.md`](lane-gdi.md) (GDI vehicles and defenses, 11 units), [`lane-nod.md`](lane-nod.md)
(Nod vehicles, defenses, infantry; 13 live units and 4 retired), [`matrix.md`](matrix.md) (armor x damage tables).
Coverage: 34 live imported units plus 5 retired ones (Titan EP1 and four Nod infantry).

## Reconciliation notes (read first)

Where the lanes disagreed I settled it from the data and say so here. Two settlements change verdicts.

1. **Native Predator and Mammoth DPS were counted differently, and it moved two verdicts.** The KW maintainer's native
   baselines are *cannon only* (Predator 174 / 261, Mammoth 375 / 625). The TW maintainer's sum every weapon slot
   (Predator 236 / 379, Mammoth 533 / 900). I opened `decompiled\base112.zip` to check: the native `GDIPredator`
   also carries `GDIPredatorMissileLauncher` (and the thermobaric variant), and the native `GDIMammoth` also
   carries `GDIMammothTankRocketPods` (and thermobaric). The native Mammoth cannon is 525 x clip 2, firing 0.3 s,
   reload 2.2 s, which is 375 with the KW maintainer's cycle formula (clip x firing + reload) and 420 with the TW maintainer's
   ((clip-1) x firing + reload); the pods make up the rest of 533. The KW maintainer included the rocket pods for the
   imported Mammoth EP1 (462 + 72 = 534) but not for the native Mammoth, so that comparison was not like for
   like. **I use the all-slots figures for natives.** Effect, recomputed with the KW maintainer's own Power index
   (DPS x EHP vs CANNON / price squared), shown as approximate because I did not re-run his extractor:

   | Native reference | the KW maintainer Power base / researched | All-slots Power base / researched |
   |---|---|---|
   | Predator | 0.41 / 0.62 | about 0.56 / 0.90 |
   | Mammoth | 0.59 / 0.99 | about 0.84 / 1.42 |

   Consequences: the **Sheppard hunch is supported** (section 1.4), the **Mammoth Tank EP1** gap shrinks from
   about 1.9x to about 1.4x base and 1.1x researched, the **Bulldog** gap shrinks from about 2.0x to about 1.5x,
   and every the KW maintainer duel result against the Predator or Mammoth (the R numbers) is overstated for the imported
   unit by roughly 20 to 40%. Native Titan and Juggernaut were not re-checked for extra slots; the KW maintainer's Titan
   figures are kept as published.
2. **Native Obelisk DPS: 583 against 700.** Same 3,500 damage; the timers differ (5 s or 6 s
   per shot). The weapon file lists timers of 1 s, 2 s and 3 s without saying which are the cycle. **Not settled.**
   It changes no verdict (Obelisk of Revelation is FINE either way; the KW maintainer's Arbiter comparison does not use it).
3. **Arbiter "DPS per $ equals the Ripple Battery" holds at base only.** The KW maintainer's 263 DPS per $1000 for the Ripple
   is the base weapon. The TW maintainer's researched Ripple reaches 1,650 vs a vehicle (472 per $1000). Against the
   researched Ripple the Arbiter (267 per $1000) is about 0.57x. Its health (3x) and splash stand; the "equal
   DPS per dollar" statement does not.
4. **Different yardsticks per lane.** The reviewer ranks aircraft by CV (EHP x DPS / price squared, aircraft scale),
   The KW maintainer by Power (same form, ground scale), the TW maintainer by DPS and EHP ratios against a named native peer. These
   are not on one scale, so the ranking in 1.1 is by *multiple of the native peer on the headline metric* with
   the metric named in each row. Treat it as an ordering, not a score.
5. **Agreements worth stating.** All three lanes found that the port preserved Resonance numbers exactly (the KW maintainer
   checked all 11 of his against `KWBuild`), so the imbalance is a scale mismatch between two games, not a
   transcription error. All three found the same structural hole: no native armor lists LASER, BLAST, PIERCE,
   FORCE or REFLECTED. All three use the same veterancy (shared native modifiers, 3x / 6x / 9x price in XP), so it
   separates nothing.

## Part 1 - Survey

### 1.1 Ranked: most out-of-line units, all lanes together

Ordered by how far the unit sits above its native peer on the metric shown. "Native peer" is the nearest native
unit by tier and role. Verdicts are the lanes' own, adjusted where section 1.4 or the reconciliation notes say.

| Rank | Unit (lane) | Price | HP | Headline metric against the native peer | Verdict |
|---|---|---|---|---|---|
| 1 | GDI Hammerhead_EP1 (air) | 3,000 | 7,500 | CV 2.49 vs native Hammerhead about 0.55: 2x price, 4.6x EHP, 3.2x DPS, plus anti-air | OVERPOWERED |
| 2 | Nod Flame Tank MK.II (Nod) | 1,600 | 4,000 | 1,000 to 1,875 DPS vs vehicles against the native flamer's 216 to 320 (4.6 to 5.9x); kills a Predator in 2 to 3.5 s at range 150 | ROLE CLASH (OVERPOWERED vs vehicles) |
| 3 | GDI Hurricane (air) | 1,500 | 2,800 | CV 1.87; same price as native Hammerhead, 2.5x its DPS (3.3x with HE ammo), plus anti-air | OVERPOWERED |
| 4 | GDI Arcus (air) | 5,000 | 19,500 | CV 3.82 vs the epic Kodiak 2.09 (1.8x); EHP 55,714 vs 27,000; three AA guns; 5,000 BLAST special unresisted by native armor | OVERPOWERED, ROLE CLASH |
| 5 | Nod Eiffel (Nod) | 3,000 | 14,000 | 1,247 to 1,602 DPS vs 533 to 900 for the native Mammoth (about 2.3x base / 1.8x best), 1.2x HP, 1.4x speed, fires on the move, for 1.11x price | OVERPOWERED |
| 6 | Nod Montauk (Nod) | 5,500 | 19,500 | DPS equals the $5,000 Mammoth MK.II; EHP vs laser 4.8x and vs blast 20x the Redeemer's, because it is the only epic that resists LASER and BLAST; plus an 857 DPS AA laser | OVERPOWERED |
| 7 | Nod Stealth Tank MK.II (Nod) | 2,000 | 3,000 | 2.2 to 2.7x the native Stealth Tank's DPS vs vehicles, 1.5x HP, speed 140 vs 120, for 1.25x price | OVERPOWERED |
| 8 | GDI Zone Enforcer Squad (Nod lane) | 900 | 850 | vs the Grenadier squad at the same price: 1.3 to 2.6x anti-infantry DPS, 3.6 to 7.6x vs vehicles (PIERCE skips vehicle armor), shoots aircraft; 65% of its health | ROLE CLASH |
| 9 | GDI Arbalest (GDI) | 4,000 | 17,500 | 3.5x the Ripple Battery's cannon EHP (3.9x rocket) at 1.14x price; 50% damage-reduction aura on allies within 250 | ROLE CLASH; survivability and aura OVERPOWERED |
| 10 | GDI Arbiter (GDI) | 3,500 | 15,000 | 3x the Ripple's EHP vs cannon and rocket; 3,500 per shell, radius 80, slow; DPS per $ equals the Ripple at base, 0.57x at researched | OVERPOWERED |
| 11 | Nod Ignitor (Nod) | 3,500 | 15,000 | Same single-target DPS as the Ripple, blast radius 100 vs 8, ground and air, no minimum range; cap 2 | OVERPOWERED (medium) |
| 12 | GDI Avalanche (GDI) | 3,000 | 12,500 | Range 1,000, 300 beyond the Ripple and every native defense; 1,500 BLAST radius 175 | OVERPOWERED (medium) |
| 13 | GDI Bulldog (GDI) | 800 | 2,200 | About 1.5x the Predator on Power and DPS per $ (reconciled; the KW maintainer had 2.0x), fastest GDI vehicle, 360 DPS vs aircraft | OVERPOWERED |
| 14 | GDI Mammoth Tank EP1 (GDI) | 3,000 | 15,500 | About 1.4x base / 1.1x researched the native Mammoth on Power (reconciled; the KW maintainer had 1.94x / 1.67x); 1.35x HP, 1.33x speed, +50 range, no Armory | OVERPOWERED (moderate) |
| 15 | Nod Salamander (air) | 3,000 | 7,500 | CV 0.72; 2.7x Banshee's EHP | OVERPOWERED (mild) |
| 16 | Nod Viper (air) | 1,300 | 2,200 | CV 0.65; 3x Venom's DPS for 1.6x price (laser tick unverified) | OVERPOWERED (mild) |
| 17 | GDI Orca_EP1 (air) | 1,300 | 2,400 | CV 0.63; 2.3x native Orca ROF | OVERPOWERED (mild) |
| 18 | GDI Mastodon (GDI) | 3,500 | 15,000 | Loses duels at equal spend (section 1.4); strong only through BLAST, range 425, splash and Epic-armor targets | ROLE CLASH, OVERPOWERED under conditions |
| 19 | GDI Shockwave (GDI) | 1,800 | 3,800 | Not derivable: sweep tick rate is not in the data (15x spread) | ROLE CLASH with Sonic Tank, low confidence |

Not out of line (FINE): Nod Cobra, Siren, Harpy; GDI Paladin; GDI Hunter Tank and Wolf; Nod Centurion, Scorpion
Tank MK.II, Flame Column, Obelisk of Revelation, Trebuchet Battery, Templar Squad, Zone Lancer Squad.
Underpowered: **GDI Sheppard Tank** (mild, section 1.4) and **Nod Basilisk** (damage only; also a role clash with Banshee, 68 DPS
per $1,000 against 107 to 400 native). Retired, no balance action: GDI Titan EP1 (not in any menu; native Titan took its role),
Nod Cyborg Commando EP1, Reaper Squad, Enlightened Squad, High Confessor (no producers).

### 1.2 The native counter web, and where each imported unit sits

Native Firestorm is a hard-counter game. Armor percentages by damage family (`matrix.md`):

```
                    damage type
 target armor     CANNON   ROCKET   GRENADE   GUN    LASER / BLAST / PIERCE (imported only)
 aircraft          100      100       100      100        100 (unlisted = Default)
 vehicle           100       75        25       25        100 (unlisted = Default)
 epic vehicle     30-40    22-32     7-12     4-8        100 (unlisted = Default)
 infantry         10-20    15-25      75     90-100       50-100 (varies)
 structures        75       50       100       25        100 (unlisted = Default)
```

Native roles: GUN counters infantry and aircraft and is weak against vehicles (25%). ROCKET counters vehicles and
aircraft. CANNON counters vehicles and structures and is weak against epics and infantry. GRENADE (flamers, bombs)
counters structures and infantry groups and is weak against vehicles (25%). LASER and BLAST are how natives are
*meant* to beat epic armor (100%), and only a few native units use them. Heavy tech is gated by buildings
(Armory for Mammoth, Juggernaut and MARV; Advanced Lab for Mammoth MK2; Space Command Uplink for Ripple and Kodiak).

How the imported units interact with that web:

| Native rule | Imported units that keep it | Imported units that break it |
|---|---|---|
| Armor counters flamers and guns (vehicles take GRENADE and GUN at 25%, walkers 15%, epics 4 to 10%) | Walkers and defenses resist them (Centurion, Eiffel, Mastodon, Mammoth EP1 at 15%; Montauk 5%) | **Flame Tank MK.II** deals BLAST, not GRENADE, so native vehicle armor does not apply (4.6 to 5.9x damage). **Zone Enforcer** PIERCE also skips the 25% row |
| Epics are weak to LASER and BLAST (100%) | none | **Montauk** is the only epic that resists both (laser 30%, blast 7%). **Arcus** carries a 5,000 BLAST special. Imported walkers resist BLAST at 25% where natives take 100% |
| Natives cannot reach a defense without matching its range (Obelisk 375, Golem 350, Ripple 700) | Obelisk of Revelation (450), Flame Column (675, min 300), Trebuchet (375) | **Avalanche** 1,000; Arbiter 600 with 3x the Ripple's EHP; Ignitor 600 with blast radius 100 |
| Aircraft are specialists, countered by AA | Paladin, Cobra, Harpy, Siren, Orca_EP1 (normal aircraft, native armor) | Imported aircraft are multirole with AA built in (Hammerhead_EP1, Hurricane, Arcus). Bulldog (150% vs air), Stealth MK.II, Eiffel, Montauk, Ignitor, Zone Enforcer, Wolf, Mammoth EP1 rocket pods and the Trebuchet also hit air |
| Heavies cost a tech building | Defenses behind the Space Command Uplink (Arbalest, Arbiter, Avalanche) or the Tiberium Liquidation Facility (Nod) match the native Ripple and Incinerator | Every imported vehicle, up to the $5,500 Montauk, sits behind one $2,000 uplink (GDI Vehicle, Nod Vehicle, Aircraft Uplink $2,000, infantry uplinks) with no tech building. Nod Offensive Crawler, Support Crawler and Drop Zone also bypass the Tech Assembly Plant the Warmech Facility needs |

Counter chains inside the imported set (data only, not tested): native cannons and rockets do 25% and 15% to
Arbalest and Arbiter, so almost nothing native hurts them; native vehicles take Flame Tank MK.II and Mastodon hits
at 100% but imported walkers take both at 25%, so a Mastodon does 88 DPS against a Mammoth EP1 and 316 against a native
Mammoth; the Mammoth EP1 wins that exchange (R 0.14 to 0.23 for the Mastodon). The Montauk's six lasers hit imported walkers
(Eiffel, Centurion) at 80 to 90% but native epics at 100%, while its own armor takes 30% laser and 7% blast, so the
natural counter to it is cannon or rocket in bulk (its weakest families are still 28% and 20%), and nothing native
does that cost-efficiently.

### 1.3 Cross-cutting patterns

1. **The LASER / BLAST / PIERCE hole is the single biggest cause.** It touches 5 aircraft, 6 of the KW maintainer's units,
   and 6 of the TW maintainer's. Restoring Resonance's rows on native armors would change only imported weapons (natives
   deal none of these), and would drop the Mastodon, Arbiter and Avalanche verdicts, so those three depend on it.
   Original Resonance listed BLAST 35% on `GenericVehicleArmor` and 65% on `GenericLightVehicleArmor`; the Firestorm
   native armors lost the rows, while the imported `FSC_` armors kept theirs. Result: asymmetry that favors imported
   attackers against natives (Mastodon 316 DPS vs a native Mammoth, 88 vs a Mammoth EP1).
2. **The Resonance health scale survived the port.** Arcus 19,500; Montauk 19,500; Mammoth EP1 15,500; Mastodon
   15,000; heavy aircraft 7,500 to 8,000; native non-epic aircraft top at 4,200; native Mammoth 11,500. Imported
   armor ladders are also steeper (aircraft 100 / 65 / 35 against 100 / 85 / 50).
3. **Flat tech gating.** One $2,000 uplink unlocks every imported vehicle or aircraft; native heavies sit behind buildings.
4. **Defense armor.** `FSC_GenericAdvancedDefenseStructureArmor` (cannon 50 / rocket 25 / gun 10) and the
   AntiReflector variant (25 / 15 / 10) give 1.5 to 3.9x the EHP per point of health of native `GenericBuildingArmor`
   (75 / 50 / 25), before the larger health pools.
5. **Per-shot damage and price.** Imported guns do 2 to 5x native damage per shot at the same cadence (Hammerhead_EP1 50 vs
   10); DPS per $1,000 on aircraft is 68 to 1,000 against 107 to 400 native; Flame Tank MK.II reaches 1,172 against the
   native flamer's 1,067 (which is anti-infantry) while the native Predator is 342.
6. **Multirole everywhere.** Native units are specialists (Predator hits ground only; Raider ground only). Many imported units
   hit ground and air at once. The multirole premium is not priced.
7. **Shared mechanics the DPS numbers miss.** Splash (Mastodon, Arbiter, Avalanche, Ignitor, Flame Column), slow
   effects, Arbalest's aura, the Obelisk refraction and veterancy are not in single-target DPS, so the area units are
   understated and the Shockwave, Viper and Siren cannot be judged until sweep and laser tick rates are measured.
8. **Cheap fast option.** Bulldog (speed 125) and Stealth MK.II (140) are the fastest of their classes and also overpowered
   by value, so they are hard to counter by kiting.

### 1.4 Verdict on the owner's two hunches

**Sheppard Tank, "too little damage": supported, after reconciliation (medium confidence).**
- Lane the KW maintainer's headline ("best DPS per $1,000 of the heavy cannon tanks, hunch not supported at base") used a
  cannon-only Predator. Like for like, with the Predator's missile launcher counted, the numbers are:

  | Tank | Price | HP | DPS base / researched | DPS per $1,000 base | Power base / researched |
  |---|---|---|---|---|---|
  | Predator (all slots) | 1,200 | 3,400 | 236 / 379 | 197 | about 0.56 / 0.90 |
  | **Sheppard** | **1,300** | **3,900** | **196 / 267** | **151** | **0.45 / 0.66** |
  | Titan 1.12 (cannon only; slots not re-checked) | 1,600 | 6,000 | 225 / 421 | 141 | 0.53 / 0.99 |
  | Mammoth (all slots) | 2,700 | 11,500 | 533 / 900 | 197 | about 0.84 / 1.42 |

  The Sheppard costs 8% more and has 15% more HP than the Predator but deals 17% less damage at base and 30% less
  researched. It is 20% below the Predator on Power at base and 27% below researched. Against the Mammoth it costs
  48% as much and has 54% of the base Power but 46% of the researched Power. The Sheppard's own railgun research gives +36%
  DPS where the native Titan gets +87% and the Predator +61%. Its Nano-Repair and stealth detection are real utility but
  not in the index. **So the damage is low relative to price; the hunch is right.**
- Hunter Tank (200 / 279 DPS, same cost) is in the same position (about 0.73x the Predator on Power) but has +50% speed and +25 range, so it stays FINE.

**Mastodon, "too strong": not confirmed one on one; confirmed as a mechanics problem (medium confidence).**
- The KW maintainer's duel table against the Mammoth used a cannon-only opponent. Counting the native Mammoth's rocket pods
  (about 437 DPS against the Mastodon's 80% / 65% armor, not 300) puts the Mastodon at roughly R 0.55 to 0.6, and
  against the Predator (about 193 DPS to it, not 139) at roughly R 0.85. These are my rough reconciliations, not re-runs.
  At equal spend it loses to the Mammoth, the Titan and the Predator. DPS per $1,000 is 90 against 139 to 197.
- It still looks too strong, and is: (a) range 425 beats every native direct-fire unit (Predator, Mammoth 300; Titan,
  Obelisk 375); (b) 400 to 500 BLAST per shell with radius 60 to 75 hits whole groups at 100% of native armor (12% of a
  Predator's health per shell), cut to 25% only by imported armor; (c) it beats Epic armor (MARV R 1.2 to 1.8), because native
  Epic armor lists no BLAST; (d) it needs only the $2,000 uplink; (e) 15,000 HP with 80% cannon armor.
- Verdict: **too strong as a siege and anti-blob unit, not as a duellist.** The clearest ground problems are
  elsewhere: Flame Tank MK.II, Eiffel, Montauk, Stealth MK.II and the three defense fortresses; of the GDI units, Bulldog and Mammoth EP1.

### 1.5 Port artifacts and data issues

Not balance choices; they should be fixed or confirmed whatever the owner decides.

- **Flame Tank MK.II** deals BLAST where the native flame is GRENADE (25% vs vehicles); likely a Resonance armor
  assumption carried across (the TW maintainer: the data does not say).
- **`FSC_NODReaperSquad`** payload is two native `NODReaper` (6,000 HP each, $2,200 each): $1,500 for $4,400 of units. No producer.
- **Centurion** RIDER2 and RIDER3 both fire on one upgrade, so the 1,800 beam tier is dead data.
- **Zone Enforcer** PIERCE is absent from every native armor (100%); `...DummyTurret` carries a 0.1 damage placeholder.
- **Obelisk of Revelation** refraction warhead rides `NODBlackHandFlamerProjectile` with AttackRange 50,000; the file name spells "Revalation".
- **Mastodon** carries the native id `GDIWatchTowerGun` (22 GUN, clip 10) where Resonance's was 15 GUN, clip 8; its `PLAYER_UPGRADE` armor was a missing asset in Resonance and the port reuses the base armor (intentional).
- **Titan EP1** is retired but its object and assets remain (cleanup candidate).
- **Aircraft:** Paladin's weapon sits in slot 5 with 1 to 4 empty; Arcus AA machine gun is a 6 round clip with no reload and no fire interval; Harpy experience templates use a different id pattern; imported guns inherit the cheap native `Upgrade_GDIHEAmmo`.
- **Shot-spacing gaps:** several clip weapons carry `ClipSize > 1` with 0.01 s reload and no firing duration (native Wolverine, Armadillo, Mammoth MK2 gun, `GDIWatchTowerGun`; imported Hurricane and AA Scout). Their DPS is not derivable and is excluded, so absolute DPS of guns and sweep lasers is an upper bound.

## Part 2 - Suggestions (not decisions)

Directions sized to the native scale. Each lane computed its numbers with its own model; the KW maintainer's targets were
re-based where the native baseline reconciliation (note 1) changes them. Nothing here is applied.

### 2.1 Structural options (decide these first; they decide most of the unit rows)

- **A. LASER / BLAST / PIERCE rows on native armors.** Restore Resonance's BLAST 35% (vehicles) and 65% (light
  vehicles) and add LASER rows, or map imported weapons to native families. Safe for native-vs-native fights (natives deal none). It weakens the Mastodon, Arbiter, Avalanche, Flame Tank MK.II and Zone Enforcer without touching their stats, but it would not fix the Montauk (which resists those families) or the epics (which should stay weak to them).
- **B. One aircraft armor ladder** (100 / 85 / 50) in place of 100 / 65 / 35.
- **C. Native tech gates** (Armory, Advanced Lab, Tech Assembly Plant, Space Command Uplink) on the strongest imported units (Mammoth EP1, Mastodon, Eiffel, Montauk, Ignitor, Arcus and the stronger aircraft), so the cheap uplink does not skip native tech. This is the lowest-risk way to cool Mammoth EP1 without changing any number.
- **D. Re-price or exclude imported guns from `Upgrade_GDIHEAmmo`.**
- **E. One health scale** for imported against native units, or an explicit "Resonance tier".
- **F. Port fixes** independent of balance (section 1.5).

### 2.2 Unit suggestions

| Unit | Direction | Target numbers to consider | Result (lane's model) |
|---|---|---|---|
| Arcus | cut toward Kodiak, tame AA and laser | HP 17,500, armor 50% (EHP 35,000); AA MG 85 to 25; sweep laser 100 to 80; price 5,000; limit 1 | CV about 2.0 |
| Hammerhead_EP1 | premium multirole | HP 4,500 at native 100% (65% only after armor upgrade); gatling 50 to 20; price 2,500 | CV about 0.75 |
| Hurricane | native gun scale | per-slot damage 25 to 10 | CV about 0.75 |
| Orca_EP1 | lower ROF | rocket 625 to 450 (or 600 with reload 14 s); range 300 | CV about 0.45 |
| Salamander | Hammerhead MKII convention | HP 6,000, armor 80% | CV about 0.46 |
| Viper | halve the laser if it ticks every frame | 15 to 8 | CV about 0.38 |
| Basilisk | raise damage | laser 900 to 1,500, or reload 7 to 4 s | CV about 0.45 |
| Paladin | optional small buff | reload 2.75 to 2.0 s | CV 0.3 to 0.4 |
| Cobra, Harpy, Siren | no change | | |
| Bulldog | to Predator parity, re-based | Option B (damage only): pellet 180 to 130 (DPS 173 base), researched 240 to 175, at $800. The KW maintainer's Option A ($1,000, pellet 150 / 200) now lands below parity on the reconciled Predator. Optional: AIRCRAFT scalar 150% to 100% (360 to 240 DPS vs air) | Power about 0.59 base against the reconciled Predator 0.56 |
| Hunter Tank | no change | speed 90 to 75 only for strict Predator parity | |
| Sheppard | lift base and researched weapon to Predator parity | base cannon 450 to 560; railgun 600 to 780 (my arithmetic with the KW maintainer's model; the KW maintainer's own options A to C give 0.75 / 0.77 / 0.81 researched, still below the reconciled Predator's 0.90) | Power about 0.56 / 0.86 |
| Wolf | no change | | |
| Shockwave | no number until the sweep tick is measured; decide the niche against Sonic Tank ($1,500 vs $1,800) | | |
| Mammoth Tank EP1 | milder than the KW maintainer's Option A, re-based to the reconciled native Mammoth | price $3,000 to $3,300 alone (Power about 0.95 / 1.36 against native 0.84 / 1.42), or HP 15,500 to 13,500, or gate behind the Armory (2.1 C) and leave numbers | about 1.1x native |
| Mastodon | depends on structural option A | if native armors gain BLAST rows it falls to R 0.33 to 0.47 base and cannot be fixed by a BLAST bump (needs about 1,400 per shell for parity), so re-type BLAST to CANNON or GRENADE; if they do not, shrink splash radius 60 to 45 and/or range 425 to 375 | |
| Titan EP1 | no balance action; remove object and assets or keep dormant | | |
| Arbalest | let native families hurt it, shrink the aura | armor cannon 25 to 50, rocket 15 to 35, gun 10 to 25 (EHP 35,000 / 50,000, still 1.75x the Ripple); aura ARMOR 50% to 75% or radius 250 to 175; Armor-Up self-modifier 25% to 60% | |
| Arbiter | same armor change as Arbalest; shell 2,500 CANNON + 1,000 BLAST to 1,800 + 700 (a Predator survives one hit) | DPS 933 to 667, 190 per $1,000; against the researched Ripple (472) this is still low per $ | |
| Avalanche | range 1,000 to 800, BLAST 1,500 to 1,100, radius 175 to 140, armor cannon 50 to 60, rocket 25 to 40 | | |
| Ignitor | blast radius 100 to 40, keep cap 2; or split single-target DPS to about 900 to 1,000 | | |
| Flame Tank MK.II | move the flamer back to GRENADE or add a 50% vehicle `DamageScalarDetails`; optional price $1,400 | vehicle DPS 320 to 450, infantry and structure 1,300 to 1,900 | |
| Eiffel | blaster reload 2.5 to 4.0 s, or plasma 650 to 450, and/or price $3,500; keep HP 14,000 | vehicle DPS about 700 to 900 | |
| Montauk | laser 90 to 100%, blast 80 to 100%; keep cannon and rocket resists; AA laser 900 to 500 | EHP vs laser 20,000 to 25,000, vs blast 20,000 to 30,000 | |
| Stealth Tank MK.II | HP 3,000 to 2,200 to 2,400 with rocket damage -25%, or price $2,200; keep speed 140 | | |
| Zone Enforcer | PIERCE removed or mapped to GUN; squad vs vehicles at 250 or less; HP per Enforcer 425 to 520 | | |
| Defense armor (Flame Column, Ignitor, Obelisk of Revelation) | move toward native `GenericBuildingArmor` (cannon 65 to 75, rocket 40 to 50, gun 20 to 25) or reduce HP 10 to 15% | | |
| Obelisk of Revelation | damage 3,200 to 3,900 (DPS 533 to about 650) only if parity with the native Obelisk is wanted | | |
| Trebuchet Battery | price $1,500 to $1,200, or HP 6,000 to 7,500 | | |
| Scorpion Tank MK.II | laser 570 to 640 (about 230 base DPS), or speed 60 to 75 | | |
| Centurion, Flame Column, Templar, Zone Lancer | leave until structural option A is decided | | |

Suggested order of work if the owner approves: structural options first (they change the verdicts of about 12 units),
then the "break the web" units (Hammerhead_EP1, Flame Tank MK.II, Hurricane, Arcus, Eiffel, Montauk, Stealth MK.II),
then the defenses, then the moderate cases (Bulldog, Mammoth EP1, Mastodon, Sheppard). Re-run each lane's model on the
reconciled native baselines before applying any number.

### 2.3 Follow-ups for the agents (not owner decisions)

- The KW maintainer re-runs his native baselines with all weapon slots (Predator, Mammoth, Titan, Juggernaut) and re-issues the R tables for Bulldog, Hunter, Sheppard, Wolf, Mammoth EP1 and Mastodon.
- Settle the native Obelisk and Ripple timers once (reconciliation notes 2 and 3).
- Add a live test for sweep and laser tick rates (Shockwave, Viper, Siren, Arcus guns).

## Part 3 - Questions only the owner can answer

1. **Scale target.** Balance imported units to Firestorm's native numbers (the assumption in every lane), or keep Resonance's absolute numbers as a deliberate "Resonance tier"? This decides whether the Bulldog, Mammoth EP1 and Montauk gaps are bugs.
2. **LASER, BLAST, PIERCE.** Keep them unresisted by native armor (current), restore Resonance's rows on native armors, or retype imported weapons to CANNON / ROCKET / GRENADE / GUN? Mastodon, Arbiter, Avalanche, Flame Tank MK.II and Zone Enforcer depend on this.
3. **Is Arcus an epic limited unit (replacing the Kodiak) or a normal purchase?**
4. **Multirole.** Keep imported units that hit ground and air at once, or make them specialists like natives?
5. **Heavy tier gating.** Is it acceptable that every imported vehicle, up to the $5,500 Montauk, needs only a $2,000 uplink while native Mammoth and MARV need the Armory and Mammoth MK2 the Advanced Lab?
6. **Native Mammoth.** With the Mammoth EP1 at about 1.4x its value for 11% more, is the native Mammoth meant to be obsolete, or should the EP1 change?
7. **Mastodon intent.** Siege and anti-blob (current) or heavy duellist?
8. **Flame Tank MK.II.** Anti-infantry flamer (native role) or all-round anti-tank?
9. **Montauk.** Keep armor with "no weak family" or take native epic weaknesses (LASER and BLAST 100%)?
10. **Defenses.** Should the Arbalest, Arbiter and Avalanche be effectively invulnerable to native units (endgame fortresses behind the Space Command Uplink), and is the Arbalest's 50% damage-reduction aura intended at $4,000? Is the Ignitor's blast radius 100 (Ripple 8) intended, and its cap of 2?
11. **Stealth Tank MK.II.** Is 50% more HP than the native intentional?
12. **Bulldog anti-air.** Is a 360 DPS AA gun at $800 deliberate?
13. **Prices.** Are the imported prices yours or inherited from Resonance?
14. **Priority** between the structural fixes (aircraft armor ladder, LASER / BLAST rows, tech gates).
15. **Retired units.** Confirm Titan EP1 stays retired, and say whether the retired Nod infantry (still with art and strings) should be deleted from source.
16. **Live test.** Should sweep, laser and gun tick rates be measured in game before any number changes? Offline analysis cannot settle them.
17. **Upgrades and veterancy.** Do you want upgrade gating and veterancy bonuses audited in a follow-up?
