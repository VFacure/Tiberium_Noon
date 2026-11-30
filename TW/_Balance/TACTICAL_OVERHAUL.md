# Tactical Overhaul: making imported units play by Firestorm's hard counters

Record written 2026-11-12 from the owner's conversation with the coordinator. It states the goal, the evidence, the design the owner
approved, the decisions that changed, and what the next round must do. Nothing in the mod has been changed. The owner decides every number.

## 1. The goal (owner's words, condensed)

"I'm trying to order this for absolutely all imported units, that they engage in the system of hard counters that Firestorm excels in."
Firestorm's whole balance is mixed arms and hard counters: each armor class resists some damage types and is weak to others. Imported
(Resonance) units broke that system because Resonance has its own damage types and armor numbers. The overhaul brings every imported unit
(GDI, Nod and Scrin) into the counter system, without changing base HP (except the HP trims the owner already decided: Mastodon and imported air).

## 2. How Firestorm's counters work (percent of damage taken)

| Armor | CANNON | ROCKET | GRENADE | GUN |
|---|---|---|---|---|
| Infantry (GenericInfantryArmor) | 15 | 20 | 75 | 100 |
| Heavy trooper (GenericHeavyTrooperArmor) | 5 | 10 | 75 | 100 |
| Light vehicle (GenericLightVehicleArmor) | 100 | 75 | 50 | 50 |
| Tank (GenericVehicleArmor) | 100 | 75 | 25 | 25 |
| Hover vehicle (GenericHoverVehicleArmor) | 150 | 100 | 50 | 25 |
| Structure (GenericBuildingArmor) | 75 | 50 | 100 | 25 |

Infantry guns kill infantry and bounce off tanks; cannons and rockets kill tanks and bounce off infantry; grenades and flame hurt infantry and
structures. A type an armor does not list is taken at 100% (its `Default`). LASER, BLAST, PIERCE, FORCE and REFLECTED exist only in imported content,
so no native armor lists them.

## 3. The evidence the owner asked for (numbers from `Unit_Stats.xlsx` and `Armor_Pairings.xlsx`)

1. **Bulldog (imported) vs Falcon (Firestorm).** Both cost 800. Bulldog: light armor, 2,200 HP, takes CANNON 100, ROCKET 75, GRENADE 50, GUN 50, LASER 100, BLAST 100.
   Falcon: hover armor, 2,500 HP, takes 150, 100, 50, GUN 25, LASER 100, BLAST 100. A GUN-firing infantry squad can kill a Bulldog; light vehicles should
   hard-counter infantry guns. The Bulldog sits on a **native** armor, so this is Firestorm's own design for light vehicles, and the owner wants it revisited for imported units.
2. **Sheppard Tank (imported) vs Predator (Firestorm).** Identical armor (GenericVehicleArmor, 100/75/25/25, LASER and BLAST 100, side/rear 110/150). Sheppard: 3,900 HP, 1,300;
   Predator: 3,400 HP, 1,200. In the data, 58 imported rows already use native armors and 46 use `FSC_` armors (walkers, hover tech, heavy aircraft, defenses, crawlers,
   epics, Zone Enforcer, Underminer, Montauk, Mastodon, Mammoth EP1 and others). The work is concentrated on those 46, plus the new LASER/BLAST rows everywhere.
3. **Zone Enforcer (imported) vs Zone Trooper (Firestorm).** Enforcer: FSC heavy infantry armor; takes LASER 90, BLAST 90 (Trooper takes 100 by default), ROCKET 15 vs 10, GUN 90 vs 100,
   SNIPER 85 vs 75; CANNON 5, GRENADE 75, TIBERIUM 0 equal. HP 425 per model in squads of 2, against 240 in squads of 4. A slightly tougher infantry muddies who counters whom.
4. **Juggernaut EP1 (imported) vs Juggernaut (native).** Native: GRENADE 750; against a Predator it does 187. Imported: BLAST 1,000; against a Predator it does 1,000. Artillery must not
   one-shot or ignore armor classes.
5. **Imported anti-tank weapons vs infantry.** Montauk lasers and Mastodon BLAST shells hit Firestorm infantry at 100%, where a Firestorm cannon hits at 15%. Imported tanks delete infantry
   that a Predator barely scratches.
6. **Native Armored Soldier armor** has a hidden Default of 50%, so LASER and BLAST land at 50% on it today (not 100%).

## 4. The design the owner approved (this conversation)

1. **No retyping in general.** Imported weapons keep their damage type, LASER or BLAST. **Only Firestorm armors gain LASER and BLAST rows**, designed so hard counters work.
   (A hybrid of per-weapon and per-type was considered; the owner chose per-type rows, with the few exceptions in section 5.)
2. **Imported armors move to the Firestorm armor class that matches the unit's role.** HP is unchanged. Example: the Zone Enforcer takes the heavy-trooper armor, the Bulldog
   and light vehicles get the light-vehicle counters, and so on. Effective health therefore falls on many imported units (Mammoth EP1, Mastodon on Superheavy 80% CANNON and
   others). **That is the intent**; the round must measure the result so nothing becomes too fragile.
3. **BLAST is the artillery catch-all:** moderate rows against everything (roughly 40 to 75% depending on armor), no armor is a hard counter and none is a free hit.
   Artillery named by the owner: Specter, Juggernaut, Avalanche (and the other BLAST artillery: Arbiter, Juggernaut EP1).
4. **LASER is anti-vehicle** (a tank-killer type): high against vehicles, low against infantry, so anti-tank lasers no longer delete infantry.
5. **Mirror plating and anti-reflector armors** keep resisting and reflecting LASER (90% plus reflection); the owner wants that interaction preserved.
6. **Scrin is in scope**: the Scrin armors get the same LASER and BLAST rows, and imported Scrin units (Shard Walker, Phantasm, Dominator Ravager, Demeter Tank) are overhauled like the rest.
7. **Never change a range unless the owner asks.** The owner approves every number.

## 5. Weapon decisions taken in this conversation

| Weapon / unit | Decision |
|---|---|
| Templar laser (30 to 40 per hit, range 275) | Retype **LASER to GUN** (anti-infantry). Reflection no longer applies to it, which the owner wants. |
| Viper laser | **Stays LASER**; the Viper "should become anti-vehicle". |
| Basilisk lasers (900 to 1,000 per shot) | Retype to **BLAST** ("it would instantly make it no longer underpowered"). Needs a check that it still works as intended. |
| Specter (native Nod artillery, 1,200 CANNON, range 700, 2,400 HP, 1,500) | Retype **CANNON to BLAST** ("it should be blast"). First change to a native weapon. |
| Widow, Cyborg Commando, Paladin, Raider, Scorpion, Montauk, Obelisk of Revelation, Arbalest, Eiffel, Titan EP1, Thunderhead, Purifier, Underminer, MetaUnit | Stay LASER (anti-vehicle). |
| Arbiter, Avalanche, Juggernaut EP1, Mastodon, Offensive Crawler, Rhino Deployed (and Elite/Heroic), Zone Shatterer, Centurion, Devil's Tongue, Flame Column, Flame Tank EP1, High Confessor, Ignitor, Indra | Stay BLAST. |

Weapons that cause or reference damage types must be re-checked by the round, including upgrades (Millennium Lasers, mirror-plating upgrades) and any bonus-versus-class rule.

## 6. Earlier decisions: what stands, what must be redone

| Earlier decision | Status after this conversation |
|---|---|
| Q1: balance imported units to Firestorm's scale; add similar BLAST/LASER rows; nerf imported resistances to Firestorm levels without changing HP | **Refined**: imported armors move to the matching Firestorm class (section 4.2); the rows are designed for counters, not copied from Resonance. |
| Question 0: epics keep Resonance values (BLAST 7 to 10, LASER 30 to 42) | **REDO**. A 7 to 10% BLAST row makes epics immune to artillery, which contradicts the catch-all (section 4.3). Needs a decision (D1). |
| DECISIONS.md resistance table (R/rule values: BLAST = GRENADE + 10 on vehicles, infantry 100/100 and so on) | **Superseded**. Infantry LASER 100 is wrong under the new design (anti-tank lasers would delete infantry); vehicle BLAST 35 contradicts the catch-all. The round redesigns every row. |
| Q5 Mammoth EP1: resistance rows plus price 4,200 | **Stands, to be re-checked**: its armor class will change too, so the round reports the combined effect before the price is applied. |
| Q6 Mastodon: more CANNON resistance, proportional HP cut | **Stands in intent; method redone**: Superheavy walker has CANNON 80, native vehicle armor is 100, so it needs a class with real CANNON resistance. |
| Q7 Flame Tanks nerfed vs vehicles; Q8 Montauk "a little resistance" | **Stand.** Both get measured again under the new BLAST/LASER rows. |
| Q9 defenses, Q10 Stealth Tank MK.II (Option B), Q11 Bulldog not compared with Predator, N1, N2, N3, N4, PIERCE, retired units, veterancy, Q2, Q3, Q4 | **Stand.** (N3 Underminer LASER becomes one line of the new rows; PIERCE stays; the Zone Enforcer PIERCE weapon is untouched.) |
| Bulldog "light vs GUN" question | **Subsumed** by the overhaul: the round proposes light-vehicle GUN counters for all imported units. |
| Q13 (aircraft armor ladder, HE ammo) | **Still open**, folded into the round. |
| Mammoth EP1 price 4,200, Mastodon HP trim, imported air HP trim | Stand as decided, subject to the round's measurements. |

## 7. Risks the round must check

1. **Effective health:** list every imported unit's EHP before and after, and flag any that falls too far.
2. **Upgrades:** every upgrade that mentions LASER, BLAST, armor classes or damage types still works (Millennium Lasers, mirror plating, Adaptive Armor, HE Ammo, Nod armor upgrade).
3. **Structures:** imported lasers and blasts hit native structures at 100% today; give them rows consistent with the new design.
4. **Armored Soldier armor** default 50%: decide what its LASER and BLAST rows should be.
5. **Retyped weapons:** Templar (GUN), Basilisk (BLAST), Specter (BLAST) change who counters whom; measure each against infantry, tanks, aircraft and structures.
6. **Aircraft:** Firestorm aircraft take 100% of everything; define counters for imported heavy aircraft against native anti-air.
7. **Armor with no Firestorm class** (walkers, crawlers, defenses, epics): decide in D5 whether new armor classes may be created.
8. **Scrin:** apply everything above and reconcile the four Scrin units the Unit Stats workbook missed.

## 8. The next round (after the owner answers the decisions)

Deliverable on the owner's Desktop: **one line per unit** (Excel, with columns Unit, Origin, Current armor and weapon types, Proposed armor class, Proposed LASER/BLAST/other
row changes, Weapon retype, Other change, EHP before and after, Approve Y/N), plus the full list of Firestorm armor rows. The owner approves line by line; only approved lines
are implemented in the addon and then ported to the KW edition, and the owner live-tests.

## 9. Owner decisions D1 to D6 (answered 2026-11-12, from `Decisions Needed.md`; the owner's words kept)

| | Decision |
|---|---|
| D1 | **Option A**: epics take the catch-all BLAST like everything else and keep Resonance LASER. "We should check what units have too high Blast resistance and lower that if it doesn't justify itself" (the round audits BLAST resistance on every unit). |
| D2 | **Yes**: the native Juggernaut (GRENADE 750) also becomes BLAST, as the Specter does. The round lists any other native artillery for approval. |
| D3 | **Approved**: LASER low against infantry (about 15 to 20%), BLAST moderate (about 50 to 75%). "Exactly my idea." |
| D4 | **Approved**: Basilisk lasers and the Specter's cannon become BLAST. New: "switch all the flame weapons to GRENADE to counteract this and make sure Blast isn't the meta." The round lists every flame weapon (the imported Flame Tank MK.II is BLAST today; native flame weapons are already GRENADE). |
| D5 | **New armor classes allowed, sparingly.** "We don't have to deviate a lot from the balance Firestorm came up with, specially since the imported units justify their costs with their overall higher HP." |
| D6 | **Mammoth EP1 goes back to its original price** (the 4,200 plan is cancelled; verify the original from the data, believed 3,000). Revisit after the round's measurement. |

## 10. Round plan

Stage 1 (parallel): the earlier fix `Unit_Stats.xlsx` (infantry squads must list their soldiers' real weapons, for example the Black Hand flamethrower; add Scrin);
The earlier design every armor's LASER and BLAST rows and audit BLAST resistance; the earlier weapon-type audit (flame to GRENADE, native artillery, retypes, upgrade checks).
Stage 2: each worker writes one line per unit for their faction; the reviewer merges into `C:\Users\Vinicius Facure\Desktop\Unit Overhaul Proposal.xlsx`.
The owner approves line by line. Nothing is implemented before that.

## 11. Owner decisions after the proposal (2026-11-12)

- **Sonic weapons GRENADE to BLAST** (all of them: Sonic Tank, Disruptor, Zone Shatterer and variants, sonic weapons on the Mammoth, Predator and others): mid-term catch-all, makes an all-sonic GDI playstyle possible. Line-by-line list still to be written.
- **Juggernaut as BLAST: intended**, including the rise from 148 to 296 damage per second against tanks. No trim.
- **D4 flame-to-GRENADE REVERSED**: flame weapons stay BLAST ("an armor-focused meta right now"). Cancels the Nod flame retypes in the proposal.
- **All flame is BLAST, native included**: Flame Tank Mk I, Black Hand flamethrower, the Avatar's flame upgrade and every other native flame weapon move from GRENADE to BLAST. Line-by-line list still to be written.
- **Final pass before approval: BLAST resistance +10 points across the board** (50 becomes 40 damage taken) via the default armor classes, because so many units now deal BLAST. Pass not yet run; table in the proposal addendum.
- The BLAST +10 pass **stacks on top of** the proposed changes (Centurion BLAST 25 to the Vehicle class row, then the class gets +10 resistance). One final BLAST figure per unit line.

## 12. Approval and implementation order (2026-11-12)

The owner approved ALL changes in `Unit Overhaul Proposal.md`, including the addendum, and ordered implementation, one agent per faction, then deployment to Documents; the owner then live-tests.
Added by the owner with the approval: **the Black Hand gets a 50% scalar against VEHICLE and keeps BLAST** (flame stays BLAST); the native Flame Tank's 75% vehicle scalar stands (about 346 to 260 damage per second against vehicles).
Implementation notes and before/after logs: `_Balance\r6-impl-*.md`.
