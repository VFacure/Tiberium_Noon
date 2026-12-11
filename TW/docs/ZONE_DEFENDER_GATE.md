# Zone Defender requirement (1.0.2)

The owner's call (2026-12-11): the Zone Defenders need the same thing as the Zone Lancers and Zone Enforcers, the
Orbital Command Uplink (Defensive), and not the Space Command Uplink structure.

| | Before (0.1.10 to 1.0.1) | 1.0.2 |
|---|---|---|
| `GDIZoneDefenderSquad` `GameDependency` | `RequiredObject` `GDISpaceCommandUplink` | `NeededUpgrade` `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` |
| `FSC_GDIZoneLancerSquad`, `FSC_GDIZoneEnforcerSquad` | `NeededUpgrade` `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` | unchanged |

`Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` is the GDI Defensive Crawler's research, shown in game as Orbital Command
Uplink (Defensive). This reverses section 4 of `BALANCE_0.1.10.md`, which had moved the unit to the Space Command Uplink so its
GDI Barracks button would work without a crawler. The unit stays in every queue it was in (Defensive Crawler, Barracks and its
PVE copy, the GDI and Neutral Dropship Bays, the AI crawler); in the Barracks it now waits for the Defensive uplink like the rest.
Nothing else in the unit changed. The Kane's Wrath edition already gated it this way (its 1.0 build checked by
`KW/tools/validate_zone_defender_gate.py`).

## Data build compile-112-079

- `_Build/tools/author_zd_079.py`: decompiles the shipped 078 unit, compiles a control (equal to the shipped bytes), edits only the
  `GameDependency` and compiles the new unit.
- `_Build/tools/build_zd_079.py`: merges it into the shipped 078 stream; the other 26,610 assets are byte-identical; no reference
  gained or lost (the uplink is a name hash); the archive differs only in `data/mod.*` and `data/mod_l.manifest`.
- `_Build/tools/verify_zd_079.py`: the 079 unit decompiles to exactly the edited 078 unit, and its gate equals the Zone Lancer's
  and Zone Enforcer's (4/4).
- `_Build/tools/verify_gameplay.py` now asserts the same equality on the source.
