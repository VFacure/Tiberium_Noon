# Crawler queue coverage — Tiberium Noon 1.12

**Follow-up decision, 24 October 2026:** the owner explicitly chose to keep the five Secret Shrine infantry out of the Nod Defensive Crawler to limit queue size. They are intentional exclusions, not outstanding defects. Revision 6 addresses the Bulldog alone; the findings below preserve the pre-fix audit snapshot.

Audit date: 24 October 2026. Investigated the current canonical and deployed release, `compile-112-004`, runtime revision 5. No gameplay, build or deployment changes were made for this audit.

## Findings

Six production entries are missing under the established roster policy: ordinary Firestorm production options plus the imported units assigned to each crawler class.

| Missing unit | Crawler that should offer it | Where it is currently available | Finding |
| --- | --- | --- | --- |
| Bulldog | GDI Offensive | War Factory, Reclamator Hub, GDI Support in vehicle mode | Definite mismatch: the Offensive crawler researches the unit's required uplink but cannot produce it. |
| Cyborg Gunners | Nod Defensive | Secret Shrine | Native Firestorm infantry omitted because the native infantry import only scanned Hand of Nod. |
| Tiberium Troopers | Nod Defensive | Secret Shrine | Same omitted native producer. |
| Cyborg Pummelers | Nod Defensive | Secret Shrine | Same omitted native producer. |
| Cyborg Reaper | Nod Defensive | Secret Shrine | Same omitted native producer. |
| Cyborg Commando | Nod Defensive | Secret Shrine | Same omitted native producer. This is Firestorm's unit, not the intentionally retired Resonance GR7 variant. |

The Bulldog is the only imported uplink unit absent from the crawler that researches its uplink. All other current imported class unlocks have corresponding production entries on the appropriate class.

The Nod omissions matter because the redundant Resonance cyborg/infantry ports were deliberately removed in favor of Firestorm's Secret Shrine counterparts, but those counterparts were not copied into the Defensive crawler's queue.

## Why this happened

The original `extend_host_roster.py` authoring migration selected `GDIBarracksCommandSet` and `NODHandOfNODCommandSet` as its native infantry sources. It did not examine `NODSecretShrineCommandSet`. As a result, its checks could pass against that incomplete baseline while omitting the Shrine's entire infantry roster.

The Bulldog is a separate classification problem. It remained in the original Support ground roster, while its unlock was assigned to the Offensive vehicle uplink. The existing role-validation checks verify the units deliberately moved to Defensive and the Support aircraft order, but do not assert that every Offensive-uplink unit is buildable by the Offensive crawler.

## Complete queue comparison

Counts below are production options, excluding research, pack/unpack and ordinary control commands. Silos are listed separately.

| Crawler / mode | Current unit options | Result |
| --- | ---: | --- |
| GDI Defensive | 11 infantry + 10 vehicles | No omissions against Barracks, Dropship Bay and Defensive assignments. |
| GDI Offensive | 20 vehicles | Missing Bulldog. |
| GDI Support — vehicle | 21 vehicles | Complete against the ordinary/advanced vehicle factories and Offensive vehicle roster. |
| GDI Support — aircraft | 8 aircraft | Complete against the GDI airfield and imported Support aircraft roster. |
| Nod Defensive | 8 infantry + 10 vehicles | Missing the five Secret Shrine infantry options. |
| Nod Offensive | 21 vehicles | Complete against the ordinary/advanced vehicle factories and Offensive vehicle roster. |
| Nod Support — vehicle | 21 vehicles | Complete against the same vehicle reference roster. |
| Nod Support — aircraft | 9 aircraft | Complete against the Nod hangar and imported Support aircraft roster. |

All eight deployed forms also retain their faction's Tiberium Silo option. MCVs are present in both Defensive queues and both factions' Offensive and Support vehicle queues. The MARV, Mammoth Walker Mk.II, Redeemer and Dark Twilight are present in the applicable ground queues. The imported Mastodon and Widow also remain present in both applicable ground crawler queues.

## Intentional exclusions retained

- Rhino and Thunderhead remain GDI Defensive/Dropship Bay units. Their absence from Offensive/Support ground production is deliberate.
- Indra and Underminer remain Nod Defensive/Dropship Bay units for the same reason.
- Native Dropship Bay exclusives belong to Defensive crawlers; they were not counted as missing Offensive/Support units.
- Ordinary defensive structures were deliberately removed from crawlers. The silo-only building tab is correct.
- The imported Resonance Titan has been deliberately retired; the native Titan Walker remains a Defensive/Dropship Bay option.
- The removed Slingshot, redundant Nod imported infantry and the explicitly excluded duplicate ports were not treated as omissions.
- Call-in-only reinforcements were not treated as missing factory build options. This audit covers production queues, not whether every support power is available.

## Requirements when correcting the omissions

The Bulldog should retain its existing Offensive uplink requirement and its current Support/factory production entries.

The five Shrine units are ordinary Firestorm units, so their native progression should be preserved rather than tying them to an imported-unit uplink. Their present explicit unit dependencies are:

- Cyborg Gunners: none at the unit level; access currently comes from the Secret Shrine producer itself.
- Tiberium Troopers: `NODOperationsCenter`.
- Cyborg Pummelers: `NODTechAssemblyPlant`.
- Cyborg Reaper and Cyborg Commando: `NODTiberiumLiquidationFacility`.

A correction should account for the Shrine's implicit producer access as well as those explicit dependencies, rather than accidentally making its whole advanced roster immediately available through a free crawler.

## Verification

- Decoded actual compiled LogicCommandSet entries from `release-candidate/data/mod.manifest` and its BIN/reference data.
- Compared all eight deployed menus with the authored source; their command sequences agree.
- Enumerated the GDI/Nod native structure producers and compared normal/advanced factories, infantry producers, airfields and Dropship Bays.
- Checked every current imported uplink's unit list against its researching crawler.
- Checked all 43 effective campaign streams: none defines a private override of these crawler menus. These omissions therefore originate in the shared global queues, rather than one mission's crawler menu override.
- Read the global manifest out of both the canonical BIG and the deployed Documents BIG. Both match the audited stream.

Machine-readable details and exact command/object IDs are in `crawler-queue-coverage-112.json`. The read-only audit helper is `tools/audit_crawler_queue_coverage_112.py`.
