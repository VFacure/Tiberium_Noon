# Neutral curation notes (STEP 2)

46 override entries covering the objects listed in `VALIDATION_gdi_neutral.md`; validation: 0 non-compliant, 0 partial. Texts follow `DESCRIPTION_STANDARD.md`; each entry's `ports` says whether TW, KW or both get it (KW twins share the text).

## Judgement calls

- Types are from the standard's closed list; damage types and strong-vs are regenerated from weapon/armor data, not carried from the old string.
- No old-text strong-vs contradictions were found for neutral objects.
- Neutral objects (tech buildings, crates, civilians) use the structure/unit field sets; crate effects are stated as the old string described them.
- Stock/native objects without XML (`notes`: "no XML for this object") were curated by hand from their existing string; 8 entries.

## Could not verify (passive/scripted, carried forward from the current text)

37 entries carry at least one unverified ability (field `unverified`). Most frequent:

- Harvest to generate resources (3 objects)
- Trains reinforcements for the capturing faction (2 objects)
- Grants extra armor to the unit that grabs it (1 objects)
- Grants extra vision and range to the unit (1 objects)
- Can be recaptured to recover the Dropship Bay (1 objects)
- Grants stealth to the unit that grabs it (1 objects)
- Can be recaptured to recover the EMP Control Center (1 objects)
- Gives resources to the player (1 objects)
- Gives $1,000 to the player (1 objects)
- Grants extra firepower to the unit (1 objects)
- Heals all units and Structures of the player (1 objects)
- Strengthens nearby allied mutant Infantry (1 objects)
- Replenishes Mutant Infantry Squads (1 objects)
- Can be recaptured to recover the Mutant Hovel (1 objects)
- Capturing it provides ground control nearby (1 objects)
- Ground control allows structure placement (1 objects)
- Can be recaptured to recover the Outpost (1 objects)
- Capturing it provides vision and stealth detection (1 objects)
- Can be recaptured to recover the Observation Post (1 objects)
- Grants extra rate of fire to the unit (1 objects)
- Can be recaptured to recover the Reinforcement Bay (1 objects)
- Capturing it provides global upgrades (1 objects)
- Only 2 upgrades at a time, lost if destroyed (1 objects)
- Can be recaptured to recover the Research Facility (1 objects)
- Reveals the whole map for a while, to allies too (1 objects)

The full per-object list is in the `unverified` field of `neutral.json`. Tooltip length is to be checked live.
