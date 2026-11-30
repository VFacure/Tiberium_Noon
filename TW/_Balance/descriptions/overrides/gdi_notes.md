# GDI curation notes (STEP 2)

132 override entries covering the objects listed in `VALIDATION_gdi_neutral.md`; validation: 0 non-compliant, 0 partial. Texts follow `DESCRIPTION_STANDARD.md`; each entry's `ports` says whether TW, KW or both get it (KW twins share the text).

## Judgement calls

- Types are from the standard's closed list; damage types and strong-vs are regenerated from weapon/armor data, not carried from the old string.
- Where the data rule gave a different strong-vs than the old text, the data wins; each such change is recorded in the entry's `contradicted` field.
- Disruptor regenerated as BLAST; Defensive Crawler gained abilities and upgrades; Rifleman Squad (stock, no XML) formatted per the standard keeping verified content; Zone Lancer rewritten fully.
- Stock/native objects without XML (`notes`: "no XML for this object") were curated by hand from their existing string; 2 entries.

## Could not verify (passive/scripted, carried forward from the current text)

106 entries carry at least one unverified ability (field `unverified`). Most frequent:

- Call for Transport (Airfield) (33 objects)
- Detects Stealth (24 objects)
- Garrison Infantry (13 objects)
- Can heal garrisoned Infantry (13 objects)
- Immune to Tiberium Radiation (12 objects)
- Select Loadout (11 objects)
- Only one may be built at a time (8 objects)
- Immune to Suppression (7 objects)
- Heals in Tiberium (7 objects)
- Stealthed in Tiberium Fields (6 objects)
- Spots targets for Behemoth, Specter, Devastator (5 objects)
- Immune to Tiberium slow-down effects (5 objects)
- Repairs nearby Vehicles (5 objects)
- Can pack up into a Crawler (4 objects)
- Jump Jets (4 objects)
- Can clear garrisoned Structures (4 objects)
- Immune to Mind Control (3 objects)
- Repairs nearby Vehicles and Structures (3 objects)
- Detects Stealth (100m) (2 objects)
- Garrison Vehicle (2 objects)
- Repairs nearby Aircraft (2 objects)
- Replenishes Infantry Squads (2 objects)
- Enables Radar (2 objects)
- Only one may be trained at a time (2 objects)
- Repair Bridge (2 objects)

The full per-object list is in the `unverified` field of `gdi.json`. Tooltip length is to be checked live.
