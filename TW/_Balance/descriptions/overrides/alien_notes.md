# Scrin (ALIEN) curation notes (STEP 2)

66 override entries covering 95 objects; validation: 0 non-compliant, 0 partial (`VALIDATION.md`). Texts follow `DESCRIPTION_STANDARD.md`; each entry's `ports` says whether TW, KW or both get it.

## Judgement calls

- Types come from the standard's closed list; damage types and strong-vs are regenerated from weapon/armor data, not carried from the old string.
- Where the data rule disagreed with the old text, the data won; 3 entries record this in their `contradicted` field.
- Sonic weapons are BLAST (2026 overhaul). Bullets over the 52-character limit were shortened (e.g. upgrade source names abbreviated).
- Stock/native objects with no XML (0 entries) were curated by hand from their existing string.
- Generator note categories: type (32), damage type and strong vs. read from the spawned units (15), shared label (11), ability "Stealthed in Ichor Fields" is not backed by the object data (kept from the old text, check live) (2), ability "Detects Stealth" is not backed by the object data (kept from the old text, check live) (1), squad (1), damage type LASER set by hand from the weapon name (gravity laser emitter) and the old text; laser nugget damage not readable (1).

## Could not verify (passive/scripted, carried forward from the current text)

50 entries carry at least one unverified ability (field `unverified`). Most frequent:

- Heals in Ion Storms (11 objects)
- Teleport (10 objects)
- Ichor Radiation: damages enemy Infantry nearby (9 objects)
- Ichor Radiation: heals nearby Tiberium-Based allies (9 objects)
- Toggle Amphibious Mode (9 objects)
- Toggle Ground Mode (9 objects)
- Subterranean Move (5 objects)
- Ichor Agitation (4 objects)
- Weapon can spawn Visceroids (4 objects)
- Weapon heals Tiberium-Based allies (4 objects)
- Weapon slows enemy Treaded Vehicles, Walkers (4 objects)
- Mind Control: takes control of an enemy unit (4 objects)
- Unpacks into a Drone Platform (4 objects)
- Summons an Ion Storm (4 objects)
- Conversion Beam (3 objects)
