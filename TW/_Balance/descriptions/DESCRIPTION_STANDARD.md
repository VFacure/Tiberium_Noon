# Description standard (proposal for the owner's review)

Derived from the GDI Disruptor, which the owner named as the gold standard. Everything marked **proposal** is my design choice where the owner's examples do not decide; the owner's examples win on any disagreement.

## 1. The four reference texts, exactly as the game shows them

`~` below stands for a no-break space (byte `0xA0` in TW's cp1252 `mod.str`, U+00A0 in KW's CSF). `\n` is the two characters backslash and `n` inside the single-line STR value (a real line break on screen).

**GDI Disruptor (gold)**
```
Type:GDIDisruptorTank   "Heavy Tank. Damage Type: GRENADE\nStrong vs. Infantry, Structures, Tiberium-Based Lifeforms."
Desc:GDIDisruptorTank   "Abilities:\n~~~~~» Can clear garrisoned Structures\n~~~~~» Immune to Tiberium slow-down effects\nUpgrades:\n~~~~~» Nano-Repair Systems (Tank Armory)\n~~~~~» Adaptive Armor (Advanced Battle Lab)"
```
(Format is the standard; the content is stale: the data now says BLAST.)

**GDI Rifleman Squad (has abilities and upgrades)**
```
Type:  "Basic MG Infantry. Damage Type: GUN\nStrong vs. Infantry."
Desc:  "Abilities:\n~~~~~» Dig In\n~~~~~» Call for Transport (Airfield)\nUpgrades:\n~~~~~» Tiberium Field Suits (Command Post)\n~~~~~» HE Ammo (Tank Armory)"
```

**GDI Defensive Crawler (almost: lacks abilities and upgrades)**
```
Type:FSC_GDIDefensiveCrawler  "Construction Vehicle. Strong vs Infantry, Vehicles, Aircraft.\nWeak vs. Cannon, Rocket, Laser."
Desc:FSC_GDIDefensiveCrawler  "Mobile production platform.\nTrains infantry and produces specialized vehicles.\nResearches Orbital Command Uplink (Defensive)."
```

**GDI Zone Lancer (very non-compliant)**
```
Type:FSC_GDIZoneLancer  "Advanced Heavy Infantry. Strong vs. Vehicles, Structures.\nWeak vs. Sniper, Gun, Grenade, Blast, Laser."
Desc:FSC_GDIZoneLancer  "Detects Stealth (100m)\nDamage Type: Laser\nAbilities: \n ~~~~~» Call for Transport (Airfield) \n Upgrades:\n  ~~~~~» Infantry Endurance Kit (Command Post)"
```
(Damage type sits in the wrong block and in the wrong case; trailing and leading spaces; "Weak vs" is not a standard topic; free text first.)

## 2. The byte-exact conventions (from the Disruptor)

| Element | Bytes (TW cp1252 / KW Unicode) |
|---|---|
| Line break between topics and between bullets | exactly one `\n` (backslash, `n`). **No blank line, no `\r`, no space before or after.** |
| Bullet prefix | `0xA0 0xA0 0xA0 0xA0 0xA0 0xBB 0x20` = five no-break spaces, `»`, one ordinary space |
| Topic label | `Abilities:` / `Upgrades:` followed immediately by `\n`; no trailing space |
| End of text | no trailing `\n`, no trailing space |
| Quote and END lines | `"…"` on one physical line, then `END`, CRLF, as `build_strings.py` already asserts |

The audit checks these. "One line break between each topic" is read as one `\n`, matching the Disruptor; if the owner wants a visible blank line between topics, the change is a single constant (`NL` in `gen_descriptions.py`).

## 3. Units (infantry, vehicles, aircraft, ships, walkers)

Two labels, five topics, fixed order:

```
Type:   <Type>. Damage Type: <DAMAGE>[, <DAMAGE>]\nStrong vs. <Armor>[, <Armor>].
Desc:   Abilities:\n<bullet><Ability> (<Where>)\n…\nUpgrades:\n<bullet><Upgrade> (<Where>)\n…
```

* **Type** — one entry from the closed list in section 5. Capitalised words, no full stop inside.
* **Damage Type** — the weapon damage types in capitals as the game and the owner name them, separated by `, `, most damage first, at most three. `Damage Type: None` for an unarmed unit. Source: the weapons' damage nuggets (warheads included). Veteran weapon copies are ignored; upgrade-gated weapons are included.
* **Strong vs.** — armor classes the player knows, in this order: `Infantry, Vehicles, Aircraft, Structures`. A class is listed when the weapon's mean armor percentage on that class is at least 75% of the best class and at least 50% (proposal, computed from the real `ArmorTemplate` rows after the 2026 overhaul). `Aircraft` only for weapons that can hit air; ground classes are dropped for anti-air-only weapons. `Strong vs. None.` is allowed. The old extras ("Tiberium-Based Lifeforms", "Weak vs.") are not part of the standard (owner's list is type, damage type, strong vs, abilities, upgrades).
* **Abilities** — one bullet per ability, in this order: abilities from the unit's own command buttons, then passive abilities the data does not expose (carried over from the current text and flagged for curation), then abilities granted by outside buildings. Each ends with `(<Where>)` **only** when it is obtained somewhere: the research building for an upgrade-gated ability, the building that provides it ("Call for Transport (Airfield)"), the uplink, or the veterancy level ("Elite"). Innate abilities have no parenthesis.
* **Upgrades** — one bullet per object or player upgrade that changes this unit, `<Upgrade display name> (<building that researches it>)`, ordered by research-building name, then upgrade name. Cost is not listed (the Disruptor does not list it).
* **None cases** — a topic is never omitted: `Abilities:\n<bullet>None` and `Upgrades:\n<bullet>None`.
* **Length** (proposal; the tooltip box size was not measured, to be confirmed in game): at most 16 lines in Type + Desc together, at most 52 characters per bullet; longer lists end with a bullet `and N more`.

## 4. Structures

Structures need the owner's extra fields. Same two labels; **proposal** for the field set and order:

```
Type:   <Type>. Damage Type: <DAMAGE|None>\nStrong vs. <Armor|None>.
Desc:   Built at: <Constructor, Constructor|None>
        Power: <+N|-N|None>
        Requires: <Building, Building|None>
        Produces:\n<bullet>…        (units and structures it trains or builds)
        Researches:\n<bullet>…      (upgrades it sells)
        Unlocks:\n<bullet>…         (buildings and units that require it)
        Abilities:\n<bullet>…
        Upgrades:\n<bullet>… (<Where>)   (upgrades that change this building)
```
(each shown on its own line above; in the string every line break is a single `\n`.) One-value topics (`Built at`, `Power`, `Requires`) stay on the label line; list topics use bullets. Lists longer than eight entries end `and N more`. Power is the object's `EnergyProduction`: negative means it uses power. Armed structures (turrets) fill Damage Type and Strong vs.; unarmed ones show `None`.

## 5. Closed list of Types (from the existing strings; variants normalised)

Infantry: Basic, Advanced, Heavy, Elite, Elite Cyborg, Advanced Cyborg, Basic Cyborg, Airborne, Suicide, Support, Utility, Special (each + ` Infantry`); Commando; Feral Unit.
Vehicles: Light Vehicle, Transport Vehicle, Utility Vehicle, Bunker Vehicle, Construction Vehicle, Light/Medium/Heavy/Superheavy Tank, Medium Artillery, Heavy Artillery Tank, Stealth Artillery, Hit and Run Tank, Hovercraft, Medium Hovercraft.
Walkers: Light/Medium/Armored/Heavy/Superheavy Walker, Heavy Artillery Walker, Heavy Utility Walker, Utility Platform, Heavy Utility Platform.
Aircraft: Light/Basic/Medium/Heavy Aircraft, Assault Aircraft, Transport Aircraft, Construction Aircraft, Stealth Bomber, Superheavy Airship, Heavy Anti-Air, Hit and Run Drone.
Ships: Armored Ship, Heavy/Superheavy Capital Ship, Heavy Artillery Cruiser.
Structures: Base Defense, Advanced Base Defense, Elite Base Defense, Advanced Artillery Base Defense, Armed Production Structure, Production Structure, Advanced Production Structure, Support Structure, Advanced Tech Structure, Strategic Structure, Resource Structure, Advanced Resource Structure, Power Structure.

Normalisations: "Basic MG/Rocket Infantry" → Basic Infantry; "Base Defence" → "Base Defense"; "Infantry Officers" → Support Infantry; "Mutant/Cybernetic Commando" → Commando; "Tamed Feral Unit" → Feral Unit. The Zone Lancer's "Advanced Heavy Infantry" is not in the list and needs a decision (Heavy Infantry or Advanced Infantry). The list is the live copy in `tools/gen_descriptions.py` (`TYPE_LIST`).

## 6. Damage-type vocabulary

CANNON, ROCKET, GRENADE, GUN, SNIPER, FLAME, LASER, BLAST, plus the special labels the data actually uses (PIERCE, FORCE, REFLECTED only on imported content). Flame weapons are BLAST in the data since round 6; the label **FLAME** is therefore not emitted unless the data says so. Plain-language explanations: `_Balance/damage-types-explained.md`.

## 7. Worked examples under the standard

**Disruptor (format identical; content regenerated from data)**
```
Heavy Tank. Damage Type: BLAST
Strong vs. Infantry, Structures.
Abilities:
     » Can clear garrisoned Structures
     » Immune to Tiberium slow-down effects
Upgrades:
     » Nano-Repair Systems (Tank Armory)
     » Adaptive Armor (Advanced Battle Lab)
```
**Defensive Crawler (completed; abilities and upgrades need curation because the crawler's behaviour is script-driven)**
```
Construction Vehicle. Damage Type: None
Strong vs. None.
Abilities:
     » Deploys to produce infantry and defenses
     » Researches Orbital Command Uplink (Defensive)
Upgrades:
     » Weaponized Crawlers (Defensive) (Deployed crawler)
     » Nano-Repair Systems (Tank Armory)
```
**Zone Lancer (rewritten)**
```
Advanced Infantry. Damage Type: CANNON
Strong vs. Vehicles, Aircraft, Structures.
Abilities:
     » Detects Stealth (100m)
     » Call for Transport (Airfield)
Upgrades:
     » Composite Packs (Command Post)
```
(The data names Composite Packs, not Infantry Endurance Kit, and the data's strong-vs includes Aircraft if the cannon can hit air; both to be confirmed. The Zone Lancer's legacy "Damage Type: Laser" disagrees with its weapon data, which says CANNON.)

## 8. Template

```
Type:  <Type>. Damage Type: <DAMAGE>[, <DAMAGE>]\nStrong vs. <Armor>[, <Armor>].
Desc:  Abilities:\n~~~~~» <Ability>[ (<Where>)]\n…\nUpgrades:\n~~~~~» <Upgrade> (<Where>)\n…
```
