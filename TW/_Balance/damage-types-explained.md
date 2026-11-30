# Damage types, explained in plain words

This guide answers two things you said you did not understand:

1. what each damage resistance is, and why BLAST and GRENADE are not the same thing;
2. what Question 13 was really asking.

Nothing here changes the mod. Every number is read from the game data (the unit workbook `_Balance\Unit_Stats.xlsx`
and the armor tables in `_Balance\matrix.md`). Where the data does not say, I write **unknown**. Facts and my
suggestions are kept apart: suggestions are only in the sections marked **My suggestion**.

---

## Part 0. The three ideas you need first

**1. A damage type is only a label.** Every shot a weapon fires carries one label: CANNON, ROCKET, GRENADE, GUN and
so on. The label does nothing by itself. It only matters when the shot lands.

**2. The target's armor has a list of percentages, one per label.** When a shot lands, the game looks up the shot's
label in the target's armor list. The percentage it finds is how much of the damage the target takes.
- 100% means it takes all of it.
- 25% means it takes a quarter (the armor "resists" 75%).
- 15% means it takes about one seventh.

**3. If the armor has no line for that label, it takes 100%.** This is the heart of your question. Firestorm's
original armors have lines for CANNON, ROCKET, GRENADE, GUN and SNIPER only. Resonance added more labels (LASER,
BLAST, and others). Firestorm's armors have no line for them, so a Resonance shot hits a Firestorm unit at 100%,
whatever the unit is. That is why "restoring the rows" matters: it gives Firestorm's armors a line for those labels.

**A side detail that also counts.** Many weapons also carry a bonus or penalty for the *kind* of target (for example
"half damage against vehicles", "150% against aircraft"). That multiplies on top of the armor percentage. I mention it
where it changes an example.

**The five labels Firestorm itself uses** are CANNON, ROCKET, GRENADE, GUN and SNIPER, plus a few special ones. By
the data, **no native Firestorm weapon uses LASER, BLAST, PIERCE, FORCE or REFLECTED. Those five exist only in the
imported (Resonance) content.**

---

## Part 1. One section per damage type

For each type: what it stands for in play, who fires it, who resists it, and who is hurt most. "Stands for" is my
reading of the pattern in the armor numbers; the game files do not describe it in words.

### CANNON: the anti-armor shell
- **What it stands for:** a heavy tank shell or railgun slug. It is the label that tanks do *not* resist.
- **Who resists it:** almost nobody that is armored. Vehicles take **100%**, hover vehicles take **150%**, buildings
  75%, light aircraft 100%. Infantry resist it heavily: 15% (rifle infantry), 5% (heavy troopers), 60% (Nod cyborgs).
  Epic vehicles take 30% to 40%, epic aircraft 50%.
- **Who is hurt most:** hover vehicles (150%), then ordinary tanks (100%). Infantry are nearly immune.
- **Who fires it (native):** Predator, 400 per shell; Mammoth, 525; Kodiak, 400; Specter artillery, 1,200; even the
  Nod Avatar's main "laser" is labelled CANNON at 1,000 (the label is not tied to the name).
- **Who fires it (imported):** Centurion 1,150; Mammoth Tank EP1 600; Arbiter 2,500; Juggernaut EP1 super-heavy
  launcher 1,250; Bulldog 180.

### ROCKET: missiles and plasma
- **What it stands for:** missiles, rocket pods and some plasma weapons. A middle label: armored vehicles resist it a
  little, aircraft and light structures not at all.
- **Who resists it:** vehicles 75%, light vehicles 75%, hover 100%, aircraft 100%, buildings 50%, infantry 20%,
  heavy troopers 10%, Nod cyborgs 80%, GDI epic vehicles 30%, Nod epics 22%.
- **Who is hurt most:** aircraft and hover vehicles (100%), then ordinary tanks (75%).
- **Who fires it (native):** Banshee plasma, 700; Orca rockets 400; Mantis 400; Mammoth rocket pods 300; Predator
  missiles 200.
- **Who fires it (imported):** Orca EP1 625; Trebuchet 400; Hammerhead EP1 rockets 300; Stealth Tank MK.II 250;
  Arcus missiles 150 each.

### GRENADE: fire, bombs and artillery (the "soft target" label)
- **What it stands for:** area weapons that are good against soldiers and buildings and weak against armor. In the
  data this label is where almost all native flames, bombs and mortars sit.
- **Who resists it:** vehicles 25%, light vehicles 50%, GDI epic vehicles 10%, Nod epics 7%, rifle infantry and heavy
  troopers 75%, **buildings 100%**, **aircraft 100%**, Nod cyborgs 150% to 200% (they are *weak* to it).
- **Who is hurt most:** buildings, aircraft and Nod cyborgs. Tanks barely feel it.
- **Who fires it (native):** Vertigo bomb, 2,800 (hits ground only); Juggernaut artillery 750; Leviathan 600;
  Mutant Pitbull mortar 250; the Flame Tank's fire, 45 per tick; the Avatar's flamer.
- **Who fires it (imported):** almost nothing: only 2 imported weapon pieces. The Zone Enforcer's grenade (80) is one.

### GUN: bullets
- **What it stands for:** machine guns, minigun, autocannon rounds.
- **Who resists it:** vehicles 25%, light vehicles 50%, hover 25%, buildings 25%, GDI epics 5%, Nod epics 4%.
  Rifle infantry take 100%, heavy troopers 100%, **Nod cyborgs 150% to 200%**, aircraft 100%.
- **Who is hurt most:** infantry, aircraft, cyborgs.
- **Who fires it (native):** Venom minigun 32; Wolverine machine gun 20; Hammerhead chaingun 10 per round.
- **Who fires it (imported):** Arcus anti-air machine gun 85 per round; Hammerhead EP1 gatling 50; Mastodon rotary 15;
  Zone Enforcer minigun 10.

### SNIPER: rifle shot at a person
- **What it stands for:** an anti-personnel round. Everything that is not a person takes **1%**.
- **Who resists it:** vehicles, aircraft, buildings: 1%. Infantry 100%, heavy troopers 75%, cyborgs 200%.
- **Who fires it:** the Commando's rail carbine, 150 (225 with HE Ammo). Also two dummy weapons on the Juggernaut EP1
  that deal 1 (placeholders, not real damage).

### FLAME
- **Real status:** there is a FLAME label, but **no armor lists a line for it**, so it is taken at 100% everywhere.
  In the data it appears on the Flame Tank's *death* explosion (4 native weapons) and on the imported Nod Offensive
  Crawler's flame (500 damage, radius 60 to 80). The Flame Tank's *living* flame is labelled GRENADE, not FLAME.
  This is the source of Question 7.

### LASER: imported only
- **What it stands for:** beam weapons. 110 imported weapon pieces, **zero native**.
- **Who resists it today:** Firestorm armors: nobody (no line, so 100%). Imported armors do have a line:
  vehicles 80% to 110%, Arcus 50%, Mammoth MKIV 42%, Montauk and Redeemer 30%, heavy aircraft 75%, imported structures
  75% / 60%.
- **Who is hurt most:** every native unit, equally, at 100%.
- **Who fires it:** Obelisk of Revelation 3,200; Underminer 1,500; Paladin 1,000; Basilisk 900 (two beams); Montauk,
  six 550 beams plus a 900 anti-air beam. (Arcus lasers and Mammoth EP1 laser painter: damage **unknown**, the
  workbook could not resolve them.)

### BLAST: imported only (see the dedicated section below)
- **What it stands for:** an explosion or shock wave. 41 imported weapon pieces, **zero native**.
- **Who fires it:** Rhino deployed artillery 2,400; Flame Column 2,000; Indra lasso 1,800; Avalanche 1,500;
  Arbiter 1,000 (plus 2,500 CANNON in the same shot); Juggernaut EP1 sonic artillery 1,000; Mastodon shell 400;
  Flame Tank MK.II flame, 80 per tick.

### PIERCE: imported only, almost unused
- **Who fires it:** the Zone Enforcer minigun (5 per round, 10 with API ammo, alongside its GUN damage) and the retired
  Titan EP1 laser emitter (350, 1,275 with Inductor Amplifiers).
- **Who resists it:** **no armor in Firestorm lists it, and Resonance had none either.** So it always lands at 100%,
  vehicles included. That is why the Zone Enforcer hurts tanks.
- **Your decision:** leave it as is (you said the Enforcer is not anti-infantry).

### FORCE: imported only, a one-off
- **Who fires it:** the Crusher deployment pods (`GenericCrusherWeapon_DeploymentPods_Small` 2,500, radius 65, and
  `_Big` 7,500, radius 115). The data does not name which units use them beyond that: **unknown**.
- **Who resists it:** only the imported anti-reflector structure armors list it (50%). Everything else: 100%.

### REFLECTED: imported only, railguns with Inductor Amplifiers
- **Who fires it:** Mammoth EP1 260; Colossus 220; Paladin Tank 210; Mammoth MKIV 200; Sheppard 120; Titan EP1 340,
  all in their pilot (`RIDER_IS_PILOT`) "Inductor Amplifiers" variants (8 weapon pieces).
- **Who resists it:** mirror-plated imported armors take **50%** (that is what "mirror plating" means in the data);
  native armors have no line, so 100%.

### TIBERIUM: radiation
- **Who fires it:** Scrin radiation weapons and Tiberium fields (for example 3 damage per tick, radius 60 on the Corrupter,
  Eradicator and Contaminator radiation), 5 native weapon pieces.
- **Who resists it:** Tiberium-infused infantry and cyborgs take **0%**; everything else has no line, so 100%.
  That is the whole point of "Tiberium-infused".

### MINE: death bombs and Veins
- **Who fires it:** the Fanatic's and Viceroid's death bombs, the Razor Drone mines, the Veins cluster (5 native
  weapons; the Nod Bunker Truck variants resist it at 1%, the Dozer Blade vehicles at 25%).

### HEALING
- **Real status:** it is a label used by the Toxin Tank, the Devil's Tongue and the Mutant MLRS (9 to 11 damage, or 180
  to 220 on the MLRS). **Whether the game heals or hurts with it: unknown** from the data. The name suggests it
  heals Tiberium creatures. Armors list no line for it.

### UNRESISTABLE
- **What it stands for:** "armor does nothing". 14 native nuggets, all of them death weapons and field-kill weapons:
  the Tiberium death weapons, the Terror Drone killer weapons, the Cloaking Field infantry kill. No armor has a line
  for it, so it is taken at 100%.
- **Detail:** one native armor, `GenericArmoredSoldierArmor` (and its Tiberium variant), has a Default of **50%**.
  So on armored soldiers, every label with no line, including LASER and BLAST today, lands at **50%, not 100%**. The
  "100 for everything" statement in the decision table is wrong for that armor. I flag it for the table.

---

## Part 1b. BLAST versus GRENADE (and versus CANNON and ROCKET)

### What each one is
- **GRENADE** is Firestorm's own "explosive" label. The armors know it. Tanks resist it to 25%, buildings and aircraft
  take 100%, soldiers 75%. It is the label of Firestorm's flame tanks, bombs, mortars and the Juggernaut.
- **BLAST** is a label that only Resonance units use. Firestorm's armors have no line for it. **Today it behaves like
  a damage type with zero armor on every native unit.** It is the label of Resonance's sonic and shock-wave artillery
  and also of the Mastodon and Flame Tank MK.II.
- The two are meant to describe nearly the same kind of weapon (artillery and area blasts). The difference is purely
  **whose armor list knows the label**. A GRENADE shell on a native tank is cut to 25%. A BLAST shell on the same
  tank is not cut at all.

### The cleanest real example: the two Juggernauts
| | Native Juggernaut | Juggernaut EP1 (imported) |
|---|---|---|
| Artillery label | GRENADE | BLAST |
| Damage per shell | 750 | 1,000 |
| Splash radius | 25 | 60 |
| Range | 600 | 800 |

The two guns do the same job. Against a native Predator (3,400 health):
- native Juggernaut: 750 x 25% = **187** damage per shell (5.5% of its health);
- imported Juggernaut EP1: 1,000 x 100% = **1,000** damage per shell (29% of its health). That is **5.3 times** the
  native result, from only 1.33 times the base damage. The rest is the missing armor line.

If BLAST gets the line the decision table suggests for tanks (35%), the imported shell drops to **350**, about 1.9 times
the native one. That is the gap the "restore the rows" decision closes.

### A worked example: the same 1,000-damage shot, each label, five targets
Percent of the target's health lost by one 1,000-damage shot (BLAST shown twice: today, and with the suggested row from
the decision table).

| Target | CANNON | ROCKET | GRENADE | GUN | BLAST today | BLAST with suggested row |
|---|---|---|---|---|---|---|
| **Predator tank**, 3,400 HP, takes 100 / 75 / 25 / 25 | 29.4% (1,000) | 22.1% (750) | 7.4% (250) | 7.4% (250) | 29.4% (1,000) | 10.3% (350) |
| **Nod Commando** (heavy trooper armor), 500 HP, takes 5 / 10 / 75 / 100 | 10% (50) | 20% (100) | dies (750) | dies (1,000) | dies (1,000) | dies (900, row 90) |
| **Orca**, 2,200 HP, takes 100 everywhere | 45.5% (1,000) | 45.5% | 45.5% | 45.5% | 45.5% | 45.5% (row 100) |
| **Hammerhead EP1**, 7,500 HP, imported heavy aircraft takes 65 | 8.7% (650) | 8.7% | 8.7% | 8.7% | 8.7% (row already 65) | 8.7% |
| **Kodiak** (native epic aircraft), 13,500 HP, takes 50 | 3.7% (500) | 3.7% | 3.7% | 3.7% | **7.4% (1,000, no row yet)** | with Resonance's row (55): 4.1% |

Reading it:
- **Against a tank, CANNON is the strongest native label, GRENADE and GUN are the weakest, ROCKET sits between.**
  BLAST today is as strong as CANNON because it has no armor line.
- **Against soldiers, GUN and BLAST kill and CANNON barely scratches.** That is why a CANNON-labelled 1,000 shot is a
  poor infantry killer by design.
- **Against light aircraft nothing is resisted**, so the label does not matter.
- **Against the imported 65% aircraft**, every label is cut equally. Aircraft armor does not distinguish between
  labels at all (see Question 13).

### BLAST versus CANNON
CANNON means "a shell for armor", and Firestorm tanks are built not to resist it (100%). BLAST also hits tanks at 100%
today, but for a different reason: nobody wrote a line for it. Once the line is written (35% for tanks) BLAST becomes a
*weaker* weapon against tanks than CANNON, closer to GRENADE. Against buildings the suggested BLAST line is 90%, so it
stays strong there, like GRENADE (100%). The Arbiter fires both at once (2,500 CANNON plus 1,000 BLAST in one shot):
only the CANNON half is unaffected by the restored rows.

### BLAST versus ROCKET
ROCKET is resisted by tanks at 75%; BLAST would be 35% (suggested) and, today, 100%. So today a BLAST shell hurts a
tank *more* than an equal ROCKET shell, and after the fix *less*. Against aircraft both are 100% on native aircraft.

---

## Part 1c. Every damage type against each main native armor
Percent of damage **taken**. The two columns in brackets show BLAST and LASER **as the decision table suggests them**
(a proposal, not a decision). Epic values here are Resonance's own, because you chose "Resonance values" for epics.

| Label | Vehicle | Light vehicle | Hover vehicle | Aircraft | Aircraft, ceramic upgrade | Epic aircraft | GDI epic | Nod epic | Building | Rifle infantry | Heavy trooper | Nod cyborg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CANNON | 100 | 100 | 150 | 100 | 85 | 50 | 40 | 30 | 75 | 15 | 5 | 60 |
| ROCKET | 75 | 75 | 100 | 100 | 85 | 50 | 30 | 22 | 50 | 20 | 10 | 80 |
| GRENADE | 25 | 50 | 50 | 100 | 85 | 50 | 10 | 7 | 100 | 75 | 75 | 200 |
| GUN | 25 | 50 | 25 | 100 | 85 | 50 | 5 | 4 | 25 | 100 | 100 | 200 |
| SNIPER | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 100 | 75 | 200 |
| BLAST today | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| (BLAST suggested) | 35 | 65 | 65 | 100 | 85 | 55 | 10 | 7 | 90 | 100 | 90 | 100 |
| LASER today | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| (LASER suggested) | 100 | 100 | 110 | 100 | 95 | 70 | 42 | 30 | 75 | 100 | 90 | 90 |
| FLAME, MINE, PIERCE, FORCE, REFLECTED, HEALING, UNRESISTABLE | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| TIBERIUM | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 (0 if Tiberium-infused) | 100 (0 if infused) | 0 |

Footnotes: MINE is 25% on the Dozer-Blade vehicle armor; **`GenericArmoredSoldierArmor` has a default of 50%**, so on
that armor every unlisted label (BLAST, LASER, PIERCE and so on) is taken at 50% today. Imported armors already carry
BLAST and LASER lines (see the decision file).

---

## Part 2. Question 13, again

### What the question was really asking
Forget the words "structural fixes". The situation is this:

- You already decided one big change: **give Firestorm's armors a BLAST line and a LASER line** (the "resistance
  rows"). That lowers what imported weapons do to native units.
- Imported units are *also* strong in two other ways that the rows do **not** touch: their **armor percentages on
  aircraft**, and a **cheap upgrade that powers up their guns**. Question 13 asked, "Do you also want to fix those two,
  and in what order?"

### Option 1: aircraft armor
**What it is today.** Native aircraft have armor like paper: they take **100%** of every label (85% with GDI's ceramic
upgrade, 50% for the epic Kodiak). Imported aircraft chose different armor levels:

| Aircraft | Where it comes from | Health | Armor takes | Effective health* |
|---|---|---|---|---|
| Native Orca / Hammerhead / Banshee | Firestorm | 2,200 / 2,500 / 4,200 | 100% | the same |
| Orca EP1, Hurricane, Paladin, Harpy, Siren, Viper, Cobra | imported, native armor | 2,000 to 3,750 | 100% | the same |
| **Hammerhead EP1** | imported heavy aircraft armor | 7,500 | **65%** | **11,538** |
| **Basilisk, Salamander** | same | 8,000 / 7,500 | **65%** | 12,308 / 11,538 |
| **Arcus** | imported, special | 19,500 | **35%** | **55,714** |
| Native Kodiak (epic) | Firestorm | 13,500 | 50% | 27,000 |

*Effective health = health divided by the percent taken. A 7,500-health aircraft that takes 65% needs 11,538 damage
of raw shots to die.

**What changing it would do.** Raising the imported heavies from 65% toward 100% makes them easier to shoot down
without touching their base health (which matches your stated rule: nerf the percent, not the HP). For example,
Hammerhead EP1 at 85% would have 8,824 effective health; at 100%, 7,500. Units touched: **Hammerhead EP1, Basilisk,
Salamander** (the shared 65% armor), plus the Arcus if you ever reopen it (you said keep it).

**The "ladder" wording.** I meant the sequence of armor levels an aircraft can have: 100%, then the ceramic 85%, then
the epic 50%. A strange fact: the Hammerhead EP1's **Adaptive Armor upgrade ($3,500) makes its armor *worse*** (65%
becomes 80%) while adding 1,000 HP. Net, it is only about 2% more effective health for $3,500. Whoever designed the
upgrade ladder did not keep the percent and the HP in sync.

### Option 2: the cheap HE Ammo upgrade
**What it is.** `Upgrade_GDIHEAmmo`, built at the Medical Bay ($1,200 building), costs **$2,000** and takes 60 seconds.
It makes some guns hit harder. It was priced for Firestorm's small guns, but imported guns inherited it.

**What it changes (from the data):** Wolf minigun 25 to 45; Mastodon rotary 15 to 30; the Zone Enforcer; and, among imported
aircraft, only **Hammerhead EP1 and Hurricane** (the Arcus is not affected; my first audit said it was, which was
wrong). The Hurricane's gun roughly **doubles** (1,500 to 3,000 damage per second, an upper bound that depends on how fast the
gun ticks: **unknown**).

**Why it is a "structural" fix.** One price change moves five units at once.

### What each option changes in play
| Option | Makes weaker | Units touched | How big |
|---|---|---|---|
| Resistance rows (already decided) | imported lasers and blasts against native units | Mastodon, Flame Tank MK.II, Arbiter, Avalanche, Juggernaut EP1, Montauk, Obelisk of Revelation, Basilisk, Paladin, ... (almost every imported attacker) | very large |
| Aircraft armor | imported heavy aircraft against every weapon | Hammerhead EP1, Basilisk, Salamander (Arcus kept) | medium, 3 units |
| HE Ammo | the upgraded imported guns | Wolf, Mastodon rotary, Zone Enforcer, Hammerhead EP1, Hurricane | small to medium, 5 units |

### My suggestion (kept apart from the facts)
1. **Resistance rows first.** It is already your decision and it moves almost every imported unit.
2. **Aircraft armor second.** It is a change to three armor tables (three numbers), it does not touch HP, and it fits
   your instruction to nerf percentages and not health. It also lines up with your hunch that imported aircraft are too
   tough; the proper numbers need the review you have not authorised yet.
3. **HE Ammo last, or not at all.** It reaches only five units and one of them (Hurricane) depends on a gun tick
   speed we do not know.

### Still unknown
- The tick speed of the Hurricane, Hammerhead EP1 and Viper guns.
- Which Resonance armor lines to copy for infantry and the Scrin walkers (the decision table has a suggestion; the
  data is silent).
- What FORCE and HEALING do in the game.
