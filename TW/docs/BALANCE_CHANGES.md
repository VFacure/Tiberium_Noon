# Balance changes (TW)

## Tiberium Silos and the Scrin Growth Accelerator (0.1.3, data build `compile-112-066`)

Owner's design (2026-11-19): the GDI and Nod Tiberium Silos become expensive, sturdy and rare, and pay double; the Scrin
Growth Accelerator pays what a silo paid before. Scrin keeps double the income potential (4 accelerators against 2 silos) but
has to hold four Tiberium fields to plant them, because the accelerator is still placed on a Tiberium field.

### Before and after (read from the shipped data, not from stock)

| Object (in game) | Field | Before | After |
|---|---|---|---|
| `GDITiberiumSilo` (GDI Tiberium Silo) | `BuildCost` | 500 | **1000** |
| | `BuildTime` | 5 | **10** |
| | `ActiveBody MaxHealth` | 3000 | **6000** |
| | `AutoDepositUpdate DepositAmount` (per 1 s) | 40 | **80** |
| | `MaxSimultaneousOfType` (build cap) | 8 | **2** |
| `NODTiberiumSilo` (Nod Tiberium Silo) | `BuildCost` | 500 | **1000** |
| | `BuildTime` | 5 | **10** |
| | `ActiveBody MaxHealth` | 3000 | **6000** |
| | `AutoDepositUpdate DepositAmount` (per 1 s) | 40 | **80** |
| | `MaxSimultaneousOfType` (build cap) | 8 | **2** |
| `AlienSporePod` (Scrin; text name "Terraforming Nexus", the Growth Accelerator: `TiberiumGrowthModBehavior`, placed in the middle of an Ichor/Tiberium field) | `AutoDepositUpdate DepositAmount` (per 1 s) | 80 | **40** |
| | `MaxSimultaneousOfType` (build cap) | 4 | 4 (already 4, unchanged) |
| | `BuildCost` / `BuildTime` / `MaxHealth` / placement | 1500 / 15 / 3000 / on a field | unchanged |

Unchanged on purpose: armour and resistances; the silos' stored-Tiberium `DistributedMoney Capacity` (6000); everything else of the
Growth Accelerator, including its placement rule. The neutral, capturable `TiberiumSilo` (+$20, +$50 in PVE) is another object and
is untouched.

Strings (`data/mod.str`), the only text that quoted the income: `Desc:FSC_GDITiberiumSiloIncome` and `Desc:FSC_NODTiberiumSiloIncome`
now read "Generates $80 per second"; `Desc:FSC_AlienSporePodIncome` now reads "Generates $40 per second ($80 with Blessing)". Cost,
build time and the build cap are shown by the game's own tooltip from the object, so they read true without a text change.

### Notes the owner should know

- **Core upgrade.** Silos have no upgrade-income mechanic in our data (`AutoDepositUpdate Upgrade=""`, `UpgradeBonusScalar=1`), so there is
  nothing to mirror for them. The Scrin building already doubles its income with an upgrade of its own, `Upgrade_OverlordsBlessing`
  (Signal Transmitter; `UpgradeBonusScalar=2`). That field was left as it is, so the accelerator pays **$40, and $80 with the
  Overlord's Blessing** (4 accelerators: +160, +320 upgraded), which is the design as stated. If the owner wants a flat $40 with no upgrade
  doubling, set `UpgradeBonusScalar` to 1 (one value, plus "($80 with Blessing)" in the string).
- **Mirrors.** The TW build has no subfactions and no object that inherits from or copies these three, so nothing else needed the values.
  The command sets only reference the buy commands; the AI builds through the same objects and is bound by the new cap.
- **The Growth Accelerator's id.** In our data the Scrin building is `AlienSporePod`, shown in game as "Terraforming Nexus" (its
  description: accelerates Tiberium growth, placed in the middle of an Ichor Field, cap 4). There is no object with "Growth" in its
  id.

### How it was done and proven

The authored source XML in `_Build/source/assets` (`GameObject_GDITiberiumSilo.xml`, `GameObject_NODTiberiumSilo.xml`,
`GameObject_AlienSporePod.xml`) carries the new values, and the three strings in `_Build/source/progression-strings-037.json` too.
A recompile of that source cannot be merged into the stream: the shipped versions of these three objects are deliberately the earlier
stream's (`reports/merge-balance-r6-053.json`, `left_as_052`), laid out differently from the crawler compile's copies. So
`_Build/tools/build_balance_066.py` patches the three shipped assets in place: each value at a fixed offset, with the old value asserted
there first. The compiled object holds its `ActiveBody` twice (one reached from the object root, one from the module list), and
both `MaxHealth` copies are set. Imp, relo, references and ids of the three assets are untouched; the other 26,290 assets are
byte-identical. The low-detail alias `data/mod_l.*` is regenerated.

`_Build/tools/verify_balance_066.py` (report `_Build/reports/verify-balance-066.json`) decompiles the shipped 065 and the new 066
objects with the project's SageRecover and diffs the XML: exactly the attributes in the table changed, nothing else; it also checks
the stream, the three string entries and that only `data/mod.*` and `data/mod_l.*` differ in the archive. `tools/verify_merge.py`
runs it (26 checks).

Live: the installed 0.1.3 boots to the stock main menu with the new stream (`reports/live-0.1.3/`). **Not yet checked in a game:** the
HUD cost and cap, the income per second and the build time in a skirmish (owner's live test, `docs/TESTING.md`).
