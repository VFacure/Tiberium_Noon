# Nod curation notes (STEP 2)

114 override entries covering 161 objects; validation: 0 non-compliant, 0 partial (`VALIDATION.md`). Texts follow `DESCRIPTION_STANDARD.md`; each entry's `ports` says whether TW, KW or both get it.

## Judgement calls

- Types come from the standard's closed list; damage types and strong-vs are regenerated from weapon/armor data, not carried from the old string.
- Where the data rule disagreed with the old text, the data won; 5 entries record this in their `contradicted` field.
- Sonic weapons are BLAST (2026 overhaul). Bullets over the 52-character limit were shortened (e.g. upgrade source names abbreviated).
- Stock/native objects with no XML (0 entries) were curated by hand from their existing string.
- Generator note categories: type (38), shared label (13), squad (4), ability "Detects Stealth" is not backed by the object data (kept from the old text, check live) (2), damage types set by hand from the weapon names (BLaser, flame weapon); laser nugget damage not readable (2), ability "Stealthed" is not backed by the object data (kept from the old text, check live) (2), ability "Detects Stealth (100m)" is not backed by the object data (kept from the old text, check live) (1), damage type BLAST set by hand (1), damage type and strong vs. read from the spawned units (1), ability "Stealthed while standing still" is not backed by the object data (kept from the old text, check live) (1).

## Could not verify (passive/scripted, carried forward from the current text)

69 entries carry at least one unverified ability (field `unverified`). Most frequent:

- Call for Transport (Air Tower) (44 objects)
- Can clear garrisoned Structures (12 objects)
- Immune to Suppression (12 objects)
- Immune to Tiberium Radiation (12 objects)
- Heals and empowers nearby allied Infantry (11 objects)
- Deploys to produce units and Tiberium Silos (5 objects)
- Can heal garrisoned Infantry (5 objects)
- Garrison Infantry (5 objects)
- Garrison Vehicle (4 objects)
- Deploy Artillery Beacon (4 objects)
- EMP Blast (4 objects)
- Repairs nearby Vehicles (4 objects)
- Immune to Tiberium slow-down effects (3 objects)
- Immune to Mind Control (3 objects)
- Explosive Charge (3 objects)
