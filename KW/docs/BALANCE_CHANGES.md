# Balance changes (KW)

## Tiberium Silos and the Scrin Growth Accelerator (0.1.2, build `compile-noon-004`)

The same change as the TW edition's earlier work (TW 0.1.3, see `../TW/docs/BALANCE_CHANGES.md`), with the same values. Owner's
design (2026-11-19): the GDI and Nod Tiberium Silos become expensive, sturdy and rare, and pay double; the Scrin Growth
Accelerator pays what a silo paid before. Scrin keeps double the income potential (4 accelerators against 2 silos) but has
to hold four Tiberium fields to plant them, because the accelerator is still placed on a Tiberium field.

### Before and after (read from KW's own compile inputs first)

KW's values before the change were the same as TW's in every field below, so the KW port matches TW exactly. No
difference to report.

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
| `AlienSporePod` (Scrin Growth Accelerator, shown as "Terraforming Nexus"; placed on a Tiberium field) | `AutoDepositUpdate DepositAmount` (per 1 s) | 80 | **40** (80 with Overlord's Blessing) |
| | `MaxSimultaneousOfType` (build cap) | 4 | 4 (already 4, unchanged) |
| | `BuildCost` / `BuildTime` / `MaxHealth` / placement | 1500 / 15 / 3000 / on a field | unchanged |

Unchanged on purpose: armour and resistances; the silos' stored-Tiberium capacity; everything else of the Growth
Accelerator, including its placement rule and its Overlord's Blessing doubling (`UpgradeBonusScalar` 2, so $40, and $80
upgraded). The neutral capturable `TiberiumSilo` is another object and is untouched.

### Subfactions

The six subfactions build these objects through their own aliases, which `tools/author_campaign_structure_aliases.py`
regenerates from the main objects on every build. They carry the new values (checked in the source and in the compiled
stream):

| Main object | Subfaction aliases |
|---|---|
| `GDITiberiumSilo` | `SteelTalonsTiberiumSilo`, `ZOCOMTiberiumSilo` |
| `NODTiberiumSilo` | `BlackHandTiberiumSilo`, `MarkedOfKaneTiberiumSilo` |
| `AlienSporePod` | `Reaper17GrowthStimulator`, `Traveler59SporePod` |

The build cap counts each object type, so a subfaction player can build two of its own silo.

### Strings

The three income descriptions are the only text that quotes these numbers. `balance-strings.json` replaces one asserted
substring in each, and `tools/build_kw_localization.py` applies it: `Desc:FSC_GDITiberiumSiloIncome` and
`Desc:FSC_NODTiberiumSiloIncome` read "Generates $80 per second", `Desc:FSC_AlienSporePodIncome` reads "Generates $40 per
second ($80 with Blessing)". The game's own tooltip shows cost, build time and the cap from the object.

### How it was done and proven

- `tools/author_balance_c35.py --write` edits the three mapped compile inputs
  (`_Build/source/kw-converted/render_GameObject_{GDITiberiumSilo,NODTiberiumSilo,AlienSporePod}.xml`), asserting each
  old value first, and writes `reports/balance-c35-approved-fields.json` (11 fields). The frozen accepted source
  (`_Build/source/assets`) is not touched.
- `tools/validate_gameplay_source_parity.py` accepts exactly those 11 reviewed fields and nothing else new
  (5572 assets, 0 unexplained changes).
- `tools/validate_balance_c35.py <compile-noon-003.big> <compile-noon-004.big>` (report `reports/balance-c35-validation.json`)
  proves, against the previous build: the changed stream assets are exactly the three objects and their six aliases;
  every other stream asset is byte-identical; imports and relocations are unchanged; inside each changed asset every
  differing byte is one of this change's field encodings (old value before, new value after); the CSF carries the new
  text; and the BIG entries that differ are only the stream, the CSF and mission files that hold an alias copy.
- `tools/compare_builds.py` report: `reports/noon-004-vs-noon-003.json`.

### Results

- Build `compile-noon-004` (0.1.2), sha256 `e6eb7c02...0aec6`; every pipeline validator passed.
- `validate_balance_c35.py`: all six checks passed. 45,422 stream assets byte-identical, 9 changed (the three objects
  and their six aliases), 7 bytes changed in each silo and 1 in each accelerator, all inside this change's fields. KW
  compiles a single `ActiveBody` per object (TW held two), and no 3000 health value is left in any silo.
- The mission maps in the BIG are re-emitted on every build with identical asset payloads (asset order and a few
  recorded hashes differ, the same as between noon-002 and noon-003); the validator checks that the payloads match.

### Live check (real KW 1.2, deployed noon-004, Steel Talons skirmish; `reports/live-c35/`)

- The skirmish Side list shows all nine factions (`03-side-list.jpg`).
- Tiberium Silo tooltip: $1000, 0:10, "Generates $80 per second" (`10-silo-tooltip-steeltalons.jpg`).
- Two silos built, each showing +80 income ticks (`11-two-silos-income-80.jpg`); then the silo button is disabled and a
  click queues nothing (`12-silo-capped-at-2.jpg`, `13-third-silo-refused.jpg`).
- **Not yet checked in a game:** the Growth Accelerator's $40/$80 and the silos' 6000 health under fire (owner's test).
