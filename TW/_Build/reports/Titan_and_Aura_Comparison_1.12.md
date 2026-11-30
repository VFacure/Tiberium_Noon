# Titan comparison and aura audit — Tiberium Noon 1.12

Historical comparison of runtime revision 4, before the Titan/Purifier revision. Current settings are recorded in `titan-purifier-112-validation.json`.

Inspected 22 October 2026. This is an investigation of the existing release, not a balance patch. No runtime package, gameplay source or Documents deployment was changed. New files are this report, its inspection JSON and the audit helper under `tools/`.

## Which Titans are these?

| Property | Firestorm Titan Walker | Imported Resonance Titan |
| --- | --- | --- |
| Internal object | `GDITitan` | `FSC_GDITitan_EP1` |
| Price | $1,300 | $2,400 |
| Build time | 13 seconds | 24 seconds |
| Base health | 3,900 | 9,000 |
| Movement speed, engine units | 50 | 36 |
| Base cannon | `GDITitanCannon` | The same `GDITitanCannon` |
| Base cannon damage / range | 450 cannon damage / 325 | 450 cannon damage / 325 |
| Railguns research | Selects native rail weapon: 625 cannon damage, range 325 | Selects imported beam: 1,700 laser + 110 blast damage, range 375 |
| Air targeting | Main weapons are ground-only | Upgraded beam can target ground and air |
| Loadout controls | Railgun / Sonic Cannon selectors | No loadout selectors; research changes the weapon |
| Nano-Repair Systems | Personal repair: 25 health per second; configured delay 2 seconds | Personal repair: 30 health per second; configured delay 3 seconds |
| Adaptive Armor | Approximately 20% less incoming damage | 15% less incoming damage and +1,000 maximum/current health |
| Laser Range-Finder | +10% range, vision and shroud clearing | No corresponding range-finder module |
| Uplink requirement | Orbital Command Uplink (Defensive) | Orbital Command Uplink (Offensive) |
| Main production options | Dropship Bay, GDI Defensive Crawler | War Factory, Reclamator Hub, Offensive Crawler and Support Crawler's vehicle form |

These are two different roles, despite the shared base cannon. The imported Titan costs about 85% more, has about 2.31 times the starting health and moves 28% slower. Its walker armor also takes only 35% of BLAST damage; the native Titan's GenericVehicleArmor does not define that additional blast resistance. Armor multipliers for cannon, rockets, grenades, guns and sniper damage otherwise match between their initial armor templates.

Both currently use `Portrait_GDITitan`, which can make the two entries look like duplicates. Their main model references differ: `GUTITAN_SKN` for the native Walker and `GUVEHICLEF_SKN` for the imported Titan.

Weapon figures above are raw configured damage before target armor, veterancy and other modifiers. They are not DPS. The imported beam also has a separate garrison-specific damage component and suppression. Its standard beam uses an infantry damage scalar of 75% and an aircraft scalar of 150%.

### Rail Accelerators do different things

The native Titan's accelerated rail weapon reduces its reload from 2.3–2.5 seconds to 1.8–2.0 seconds, retaining 625 damage.

The imported Titan maps this Firestorm research to Resonance's former Inductor Amplifiers beam. Both its beam variants retain the same configured timing: 1.25-second pre-attack, 0.75-second firing duration and 1.9-second reload. The upgraded variant instead adds a 340 REFLECTED-damage life-drain component, increases its garrison-specific damage and removes the ordinary beam's 75% infantry scalar. Consequently, the shared research name does not describe the same mechanical improvement on both units.

## Sheppard and Zone Enforcer: detectors, not repair-aura carriers

The current port and the recovered original Resonance declarations agree on this distinction. Neither unit has `AttributeModifierAuraUpdate` or an AutoHealBehavior with a positive radius. Their regeneration modules have `Radius="0"` and `AffectsWholePlayer="False"`.

| Unit | Always-available area function | Personal healing |
| --- | --- | --- |
| Sheppard Tank | Detects stealth within 300 engine units; scans every 0.4 seconds | Nano-Repair Systems enables 30 health per second with a configured 3-second start delay. Heroic veterancy separately enables 100 health every 0.5 seconds. |
| Zone Enforcer squad | Squad detector range 200; individual soldiers also have detector range 100; scans every 0.4 seconds | Composite Packs enables each soldier to recover 10 health every 3 seconds, with a 5-second delay and explicit out-of-combat / not-under-attack conditions. Heroic soldiers separately recover 10 health every 0.5 seconds. |

The squad contains two soldiers. Its personal healing does not extend to nearby squads, vehicles or structures and does not respawn missing members. The original Resonance triggers were Automated Field Repairs and Infantry Endurance Kit; these were mapped to Firestorm's Nano-Repair Systems and Composite Packs.

Both units retain spotlight/scanner draw modules. Those visual modules do not implement healing. A visible light, disc or scan should not be read as a repair bonus by itself.

## Actual allied auras

### Arbalest: selectable protection field

- Requires its own Armor Up selection: `FSC_Upgrade_SelectUpgrade_ArmorUpUpgrade`.
- Radius: 250 engine units; refreshed every 0.3 seconds.
- Affects allied infantry, vehicles and aircraft, including allied players' qualifying units.
- The modifier is ARMOR 50%: affected units receive half their otherwise calculated damage.
- Does not affect the Arbalest itself or grant repair. Buildings are outside the specified target kinds.
- Modifier duration is 0.5 seconds, so the effect falls off quickly after leaving the field. Its stacking limit is one.
- Its current unit description only says it detects stealth, omitting the protection field.

### Purifier: a real port mismatch

The Purifier broadcasts `Confessor_Militant_AttributeModifier` to allied infantry within 150 units, refreshing every second. That name exists in both games, but its contents differ:

| Effect | Original Resonance definition | Tiberium Wars 1.9 definition used by this port |
| --- | --- | --- |
| Rate of fire | 150%: 50% faster | 100%: unchanged |
| Incoming damage | ARMOR 75%: 25% less | No armor modifier |
| Suppression stat | SUPPRESSABILITY 150% | SUPPRESSABILITY 150% |
| Duration | 1.5 seconds | 6 seconds |
| Buff visual | `FX_NOD_BlkHndLeadershipBuff` | None |

The addon does not define a local override for this AttributeModifier. The stock TW manifest confirms its inherited identity (`c5e07887:849d9aab`). I also read the installed game's `Core/1.9/patch9.big`, decompressed `data/static_common_9.bin` and inspected the actual 96-byte modifier at offset 33796: its modifier list is RATE_OF_FIRE = 1.0 and SUPPRESSABILITY = 1.5, with no ARMOR entry. This is not merely a discrepancy in an SDK example or tooltip.

Therefore, the current Purifier aura does not deliver Resonance's firing-speed and armor bonuses. The suppression setting is reported as its actual stored stat; its engine interpretation was not live-tested here. A future correction should import a private namespaced copy of Resonance's modifier and point only the ported Purifier to it, preserving unrelated stock units' behavior.

### High Confessor: present in data, not in the current build roster

Its private aura provides 25% faster firing and 10% less incoming damage to allied infantry within 350 units, excluding itself. It refreshes every 2 seconds and lasts 3 seconds. Its construction command is not in any current production object's command set. It is not the currently buildable Templar; these should not be conflated.

## Area attacks and internal helpers

- **Deployed Rhino:** fires its Ground Shaker automatically every 1.866 seconds after a 1-second initial delay. It inflicts 3,000 raw BLAST damage within radius 250 and slows affected enemies to 50% speed for 3 seconds. The filter excludes aircraft; the weapon affects enemies and neutrals. This is a damaging pulse, not an allied repair/buff aura.
- **Thunderhead gravity weapon:** applies a debuff around impact, radius 80: half movement speed and 10% more incoming damage. Duration is 6 seconds for the mobile weapon, 4 seconds for the deployed variant. This is an attack effect, not a permanent friendly aura.
- **Arbalest gravity weapon:** applies a radius-80 debuff lasting 10 seconds: half movement speed and 5% more incoming damage. Its heat-ray alternative halves the target's automatic healing while its 1-second debuff is refreshed.
- **Bulldog, Hunter and Widow:** retain zero-range phase-propagation modules. They are not positive-radius friendly support auras. Their presence in XML does not establish a broad field around the unit.
- **Zone Raider drop pod:** its zero-range self-affecting aura grants initial drop-pod protection; it is an arrival helper, not a combat support ability.
- **RepairUpdate on imported structures / deployed crawlers:** this is repair-command support on the object, not a field that repairs surrounding allies.

## Why the current tooltips are unclear

The current generated Sheppard description lists stealth detection and upgrades. The Zone Enforcer description lists only Composite Packs and HE Ammo. The Arbalest description lists only stealth detection, and the Purifier description only its combat role. They omit ranges, recipients, activation conditions and the distinction between personal healing and shared support. The underlying data needs to be interpreted independently of those short descriptions.

## Evidence and limits

- Current authored declarations under `source/assets/`, restricted to includes actually present in `source/mod.xml`.
- Native Firestorm 1.12 declarations in `inputs/firestorm-112-source.pkl`.
- Current effective stream `release-candidate/data/mod.manifest`, including the presence of private aura modifiers and the absence of a local Confessor modifier override.
- Original Resonance KW source: `data/Vehicles/EP1/GDISheppard_EP1.xml`, `data/Infantry/EP1/GDIZoneEnforcer.xml`, `data/Vehicles/EP1/GDITitan_EP1.xml` and `data/GlobalData/AttributeModifier.xml`.
- Stock TW 1.9 manifest and installed patch binary for the Confessor comparison.
- `titans-auras-112-inspection.json` records the detailed inspected unit declarations and aura modules.
- `titans-auras-112-compiled-checks.json` checks the source/compiled update-module counts for both Titans, the Sheppard and the Enforcer soldier/squad. Creation-time GrantUpgradeCreate modules are stored separately from that update-module table. It also confirms the Purifier's compiled reference to the inherited stock modifier.

This was a source/binary audit, not a new live gameplay test. No fixes have been compiled or deployed as part of this investigation.
